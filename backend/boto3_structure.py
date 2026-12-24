"""Boto3 adapter structure for the CC0406 smart-campus backend.

This module uses the default boto3 credential chain (for example, an EC2
instance profile). It does not create AWS resources. Provision the tables,
indexes, IAM permissions, and SNS topic separately as described in
``AWS_DYNAMODB_DESIGN.md`` and ``AWS_SETUP_GUIDE.md``.

Install the optional runtime dependency with ``python -m pip install boto3``.
Importing this module does not import boto3 or contact AWS; clients are created
only when ``CampusAwsStore`` is instantiated without injected clients.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Mapping


def _utc_iso(value: datetime) -> str:
    """Return an ISO-8601 UTC timestamp suitable for DynamoDB sort keys."""
    if value.tzinfo is None:
        raise ValueError("Timestamp must include a timezone")
    return value.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _number(value: int | float | Decimal) -> Decimal:
    """Convert finite numeric telemetry to a boto3-compatible Decimal."""
    if isinstance(value, bool):
        raise ValueError("Telemetry value must be numeric")
    number = Decimal(str(value))
    if not number.is_finite() or not math.isfinite(float(number)):
        raise ValueError("Telemetry value must be finite")
    return number


@dataclass(frozen=True)
class CampusAwsConfig:
    """Names and region for already-provisioned AWS resources."""

    region: str
    buildings_table: str = "CampusBuildings"
    rooms_table: str = "CampusRooms"
    sensors_table: str = "CampusSensors"
    readings_table: str = "TelemetryReadings"
    alerts_table: str = "CampusAlerts"
    audit_table: str = "ApplicationAuditLogs"
    sns_topic_arn: str | None = None

    @classmethod
    def from_environment(cls) -> "CampusAwsConfig":
        """Read resource names from the server environment, never browser vars."""
        return cls(
            region=os.getenv("AWS_REGION", "ap-south-1"),
            buildings_table=os.getenv("DDB_BUILDINGS_TABLE", "CampusBuildings"),
            rooms_table=os.getenv("DDB_ROOMS_TABLE", "CampusRooms"),
            sensors_table=os.getenv("DDB_SENSORS_TABLE", "CampusSensors"),
            readings_table=os.getenv("DDB_READINGS_TABLE", "TelemetryReadings"),
            alerts_table=os.getenv("DDB_ALERTS_TABLE", "CampusAlerts"),
            audit_table=os.getenv("DDB_AUDIT_TABLE", "ApplicationAuditLogs"),
            sns_topic_arn=os.getenv("SNS_ALERTS_TOPIC_ARN") or None,
        )


class CampusAwsStore:
    """Small persistence/notification adapter for the documented table keys.

    Pass boto3-compatible resource/client objects in tests. For application use,
    omit them and let boto3 use its standard credential and region resolution.
    """

    def __init__(
        self,
        config: CampusAwsConfig | None = None,
        *,
        dynamodb: Any | None = None,
        sns: Any | None = None,
    ) -> None:
        self.config = config or CampusAwsConfig.from_environment()
        if dynamodb is None or sns is None:
            try:
                import boto3
            except ImportError as exc:  # pragma: no cover - depends on deployment extras
                raise RuntimeError("Install boto3 to use the AWS adapter") from exc
            dynamodb = dynamodb or boto3.resource("dynamodb", region_name=self.config.region)
            sns = sns or boto3.client("sns", region_name=self.config.region)

        self.buildings = dynamodb.Table(self.config.buildings_table)
        self.rooms = dynamodb.Table(self.config.rooms_table)
        self.sensors = dynamodb.Table(self.config.sensors_table)
        self.readings = dynamodb.Table(self.config.readings_table)
        self.alerts = dynamodb.Table(self.config.alerts_table)
        self.audit = dynamodb.Table(self.config.audit_table)
        self.sns = sns

    def record_telemetry(self, event: Mapping[str, Any]) -> dict[str, Any]:
        """Conditionally store one reading; duplicate event keys are rejected.

        Expected table key: ``sensorId`` + ``timestampEventId``. The timestamp
        prefix supports the time-range query implemented below.
        """
        sensor_id = str(event.get("sensorId", "")).strip()
        event_id = str(event.get("eventId", "")).strip()
        building_id = str(event.get("buildingId", "")).strip()
        if not sensor_id or not event_id or not building_id:
            raise ValueError("sensorId, eventId, and buildingId are required")
        recorded_at = event.get("recordedAt")
        if isinstance(recorded_at, str):
            recorded_at = datetime.fromisoformat(recorded_at.replace("Z", "+00:00"))
        if not isinstance(recorded_at, datetime):
            raise ValueError("recordedAt must be a timezone-aware datetime or ISO-8601 string")
        timestamp = _utc_iso(recorded_at)
        item = {
            "sensorId": sensor_id,
            "timestampEventId": f"{timestamp}#{event_id}",
            "eventId": event_id,
            "buildingId": building_id,
            "roomId": str(event.get("roomId", "")),
            "type": str(event.get("type", "")),
            "value": _number(event.get("value")),
            "unit": str(event.get("unit", "")),
            "timestamp": timestamp,
            "sourceType": str(event.get("sourceType", "AUTOMATED")),
            "verificationStatus": str(event.get("verificationStatus", "NOT_REQUIRED")),
        }
        if event.get("reason"):
            item["reason"] = str(event["reason"])
        self.readings.put_item(
            Item=item,
            ConditionExpression="attribute_not_exists(sensorId) AND attribute_not_exists(timestampEventId)",
        )
        return item

    def query_sensor_readings(
        self,
        sensor_id: str,
        start: datetime,
        end: datetime,
        *,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        """Fetch a bounded sensor time range; never scans the telemetry table."""
        if not sensor_id.strip():
            raise ValueError("sensor_id is required")
        if start >= end:
            raise ValueError("start must be earlier than end")
        if not 1 <= limit <= 5000:
            raise ValueError("limit must be between 1 and 5000")
        from boto3.dynamodb.conditions import Key

        response = self.readings.query(
            KeyConditionExpression=Key("sensorId").eq(sensor_id)
            & Key("timestampEventId").between(f"{_utc_iso(start)}#", f"{_utc_iso(end)}#\uffff"),
            ScanIndexForward=True,
            Limit=limit,
        )
        return list(response.get("Items", []))

    def update_sensor_heartbeat(
        self,
        building_id: str,
        sensor_id: str,
        *,
        observed_at: datetime | None = None,
    ) -> dict[str, Any]:
        """Update lastSeen on an existing CampusSensors item."""
        if not building_id.strip() or not sensor_id.strip():
            raise ValueError("building_id and sensor_id are required")
        timestamp = _utc_iso(observed_at or datetime.now(timezone.utc))
        response = self.sensors.update_item(
            Key={"buildingId": building_id, "sensorId": sensor_id},
            UpdateExpression="SET lastSeen = :seen",
            ConditionExpression="attribute_exists(sensorId)",
            ExpressionAttributeValues={":seen": timestamp},
            ReturnValues="ALL_NEW",
        )
        return dict(response.get("Attributes", {}))

    def put_alert(self, alert: Mapping[str, Any]) -> dict[str, Any]:
        """Persist a campus alert using the documented campus/time sort key."""
        campus_id = str(alert.get("campusId", "")).strip()
        alert_id = str(alert.get("alertId", "")).strip()
        detected_at = alert.get("detectedAt")
        if isinstance(detected_at, str):
            detected_at = datetime.fromisoformat(detected_at.replace("Z", "+00:00"))
        if not campus_id or not alert_id or not isinstance(detected_at, datetime):
            raise ValueError("campusId, alertId, and timezone-aware detectedAt are required")
        timestamp = _utc_iso(detected_at)
        item = {**dict(alert), "campusId": campus_id, "detectedAtAlertId": f"{timestamp}#{alert_id}", "detectedAt": timestamp}
        self.alerts.put_item(Item=item)
        return item

    def publish_alert(self, alert: Mapping[str, Any]) -> str:
        """Publish a minimal alert notification to the configured SNS topic."""
        if not self.config.sns_topic_arn:
            raise RuntimeError("SNS_ALERTS_TOPIC_ARN is not configured")
        payload = {
            key: alert.get(key)
            for key in ("alertId", "severity", "category", "buildingId", "roomId", "recommendation")
            if alert.get(key) is not None
        }
        response = self.sns.publish(
            TopicArn=self.config.sns_topic_arn,
            Subject=f"Smart campus alert: {payload.get('severity', 'info')}",
            Message=json.dumps(payload, separators=(",", ":")),
        )
        return str(response["MessageId"])
