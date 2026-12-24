from __future__ import annotations
from datetime import datetime, timezone
from typing import Any

from backend.app.aws.auth import create_aws_auth
from backend.app.aws.dynamodb import DynamoDBClient
from backend.app.config import settings


class DynamoDBStore:
    """DynamoDB storage provider using signed HTTP requests."""

    def __init__(self):
        self.region = settings.AWS_REGION

        self.tables = {
            "buildings": settings.CAMPUS_BUILDINGS_TABLE,
            "rooms": settings.CAMPUS_ROOMS_TABLE,
            "sensors": settings.CAMPUS_SENSORS_TABLE,
            "readings": settings.TELEMETRY_READINGS_TABLE,
            "alerts": settings.CAMPUS_ALERTS_TABLE,
            "scorecards": settings.FACILITY_SCORECARDS_TABLE,
            "audit": settings.APPLICATION_AUDIT_LOGS_TABLE,
        }

        self.client = None

    def _get_client(self, service: str = "dynamodb") -> DynamoDBClient:
        auth = create_aws_auth(self.region, service)
        return DynamoDBClient(self.region, auth)

    @staticmethod
    def _serialize_item(item: dict[str, Any]) -> dict[str, Any]:
        """Convert Python values to DynamoDB AttributeValue format."""
        result = {}

        for key, value in item.items():
            if value is None:
                continue
            elif isinstance(value, bool):
                result[key] = {"BOOL": value}
            elif isinstance(value, (int, float)):
                result[key] = {"N": str(value)}
            elif isinstance(value, str):
                result[key] = {"S": value}
            elif isinstance(value, list):
                result[key] = {
                    "L": [
                        DynamoDBStore._serialize_value(v)
                        for v in value
                    ]
                }
            elif isinstance(value, dict):
                result[key] = {
                    "M": DynamoDBStore._serialize_item(value)
                }
            else:
                raise TypeError(
                    f"Unsupported DynamoDB value for '{key}': "
                    f"{type(value).__name__}"
                )

        return result

    @staticmethod
    def _serialize_value(value: Any) -> dict[str, Any]:
        if isinstance(value, bool):
            return {"BOOL": value}
        if isinstance(value, (int, float)):
            return {"N": str(value)}
        if isinstance(value, str):
            return {"S": value}
        if isinstance(value, dict):
            return {"M": DynamoDBStore._serialize_item(value)}
        if isinstance(value, list):
            return {
                "L": [
                    DynamoDBStore._serialize_value(v)
                    for v in value
                ]
            }
        if value is None:
            return {"NULL": True}

        raise TypeError(
            f"Unsupported DynamoDB value: {type(value).__name__}"
        )

    @staticmethod
    def _deserialize_item(item: dict[str, Any]) -> dict[str, Any]:
        result = {}

        for key, attribute in item.items():
            if "S" in attribute:
                result[key] = attribute["S"]
            elif "N" in attribute:
                number = float(attribute["N"])
                result[key] = int(number) if number.is_integer() else number
            elif "BOOL" in attribute:
                result[key] = attribute["BOOL"]
            elif "NULL" in attribute:
                result[key] = None
            elif "M" in attribute:
                result[key] = DynamoDBStore._deserialize_item(
                    attribute["M"]
                )
            elif "L" in attribute:
                result[key] = [
                    DynamoDBStore._deserialize_value(v)
                    for v in attribute["L"]
                ]

        return result

    @staticmethod
    def _deserialize_value(attribute: dict[str, Any]) -> Any:
        if "S" in attribute:
            return attribute["S"]
        if "N" in attribute:
            number = float(attribute["N"])
            return int(number) if number.is_integer() else number
        if "BOOL" in attribute:
            return attribute["BOOL"]
        if "NULL" in attribute:
            return None
        if "M" in attribute:
            return DynamoDBStore._deserialize_item(attribute["M"])
        if "L" in attribute:
            return [
                DynamoDBStore._deserialize_value(v)
                for v in attribute["L"]
            ]
        return None

    def _put_item(
        self,
        table: str,
        item: dict[str, Any],
        condition: str | None = None,
    ) -> dict[str, Any]:
        payload = {
            "TableName": table,
            "Item": self._serialize_item(item),
        }

        if condition:
            payload["ConditionExpression"] = condition

        return self._get_client().request("PutItem", payload)

    def _query(
        self,
        table: str,
        key_condition: str,
        values: dict[str, Any],
        index_name: str | None = None,
        limit: int | None = None,
        scan_forward: bool = True,
        expression_attribute_names: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        base_payload = {
            "TableName": table,
            "KeyConditionExpression": key_condition,
            "ExpressionAttributeValues": {
                key: self._serialize_value(value)
                for key, value in values.items()
            },
            "ScanIndexForward": scan_forward,
        }

        if expression_attribute_names:
            base_payload["ExpressionAttributeNames"] = expression_attribute_names

        if index_name:
            base_payload["IndexName"] = index_name

        items = []
        client = self._get_client()
        start_key = None

        while True:
            payload = base_payload.copy()

            if limit is not None:
                remaining = limit - len(items)
                if remaining <= 0:
                    break
                payload["Limit"] = remaining

            if start_key:
                payload["ExclusiveStartKey"] = start_key

            response = client.request("Query", payload)

            items.extend(
                self._deserialize_item(item)
                for item in response.get("Items", [])
            )

            start_key = response.get("LastEvaluatedKey")
            if not start_key:
                break

        return items

    def list_buildings(self, campus_id: str) -> list[dict[str, Any]]:
        return self._query(
            table=self.tables["buildings"],
            key_condition="campusId = :campus_id",
            values={":campus_id": campus_id},
        )

    def get_building(
        self, campus_id: str, building_id: str
    ) -> dict[str, Any] | None:
        response = self._get_client().request(
            "GetItem",
            {
                "TableName": self.tables["buildings"],
                "Key": {
                    "campusId": {"S": campus_id},
                    "buildingId": {"S": building_id},
                },
            },
        )

        item = response.get("Item")
        return self._deserialize_item(item) if item else None

    # Rooms
    def list_rooms(
        self, building_id: str, floor_id: str | None = None
    ) -> list[dict[str, Any]]:
        if floor_id:
            items = self._query(
                table=self.tables["rooms"],
                index_name="FloorRoomsIndex",
                key_condition="floorId = :floor_id",
                values={":floor_id": floor_id},
            )
            return [
                item for item in items
                if item.get("buildingId") == building_id
            ]

        return self._query(
            table=self.tables["rooms"],
            key_condition="buildingId = :building_id",
            values={":building_id": building_id},
        )

    # Sensors
    def list_sensors(
        self, building_id: str, room_id: str | None = None
    ) -> list[dict[str, Any]]:
        if room_id:
            items = self._query(
                table=self.tables["sensors"],
                index_name="RoomSensorsIndex",
                key_condition="roomId = :room_id",
                values={":room_id": room_id},
            )
            return [
                item for item in items
                if item.get("buildingId") == building_id
            ]

        return self._query(
            table=self.tables["sensors"],
            key_condition="buildingId = :building_id",
            values={":building_id": building_id},
        )

    def update_sensor_heartbeat(
        self, building_id: str, sensor_id: str, observed_at: datetime
    ) -> dict[str, Any]:
        response = self._get_client().request(
            "UpdateItem",
            {
                "TableName": self.tables["sensors"],
                "Key": {
                    "buildingId": {"S": building_id},
                    "sensorId": {"S": sensor_id},
                },
                "UpdateExpression": "SET lastSeen = :last_seen",
                "ExpressionAttributeValues": {
                    ":last_seen": {
                        "S": (
                            observed_at.replace(tzinfo=timezone.utc)
                            if observed_at.tzinfo is None
                            else observed_at.astimezone(timezone.utc)
                        ).isoformat(timespec="microseconds").replace(
                            "+00:00", "Z"
                        )
                    },
                },
                "ConditionExpression": (
                    "attribute_exists(sensorId) AND "
                    "(attribute_not_exists(lastSeen) OR lastSeen < :last_seen)"
                ),
                "ReturnValues": "ALL_NEW",
            },
        )

        item = response.get("Attributes", {})
        return self._deserialize_item(item)

    # Telemetry
    def record_telemetry(self, event: dict[str, Any]) -> dict[str, Any]:
        timestamp = event["recordedAt"]
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            )

        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        else:
            timestamp = timestamp.astimezone(timezone.utc)

        timestamp = timestamp.isoformat(timespec="microseconds").replace(
            "+00:00", "Z"
        )

        timestamp_event_id = f"{timestamp}#{event['eventId']}"

        item = {
            "sensorId": event["sensorId"],
            "timestampEventId": timestamp_event_id,
            "buildingId": event["buildingId"],
            "roomId": event.get("roomId", ""),
            "type": event["type"],
            "value": event["value"],
            "unit": event["unit"],
            "eventId": event["eventId"],
            "sourceType": event.get("sourceType", "AUTOMATED"),
        }

        self._put_item(
            table=self.tables["readings"],
            item=item,
            condition="attribute_not_exists(sensorId) AND attribute_not_exists(timestampEventId)",
        )

        return item

    def query_sensor_readings(
        self,
        sensor_id: str,
        start: datetime,
        end: datetime,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        if start.tzinfo is None:
            start = start.replace(tzinfo=timezone.utc)
        else:
            start = start.astimezone(timezone.utc)

        if end.tzinfo is None:
            end = end.replace(tzinfo=timezone.utc)
        else:
            end = end.astimezone(timezone.utc)

        start_key = start.isoformat(timespec="microseconds").replace(
            "+00:00", "Z"
        )
        end_key = end.isoformat(timespec="microseconds").replace(
            "+00:00", "Z"
        )

        return self._query(
            table=self.tables["readings"],
            key_condition=(
                "sensorId = :sensor_id AND "
                "timestampEventId BETWEEN :start AND :end"
            ),
            values={
                ":sensor_id": sensor_id,
                ":start": start_key,
                ":end": end_key + "~",
            },
            limit=limit,
            scan_forward=True,
        )

    # Alerts
    def list_alerts(
        self, campus_id: str, status: str | None = None
    ) -> list[dict[str, Any]]:
        if status:
            items = self._query(
                table=self.tables["alerts"],
                index_name="AlertStatusIndex",
                key_condition="#status = :status",
                values={":status": status},
                expression_attribute_names={"#status": "status"},
            )
            return [
                item for item in items
                if item.get("campusId") == campus_id
            ]

        return self._query(
            table=self.tables["alerts"],
            key_condition="campusId = :campus_id",
            values={":campus_id": campus_id},
        )

    def put_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        item = dict(alert)

        detected_at = item.get("detectedAt")
        if isinstance(detected_at, datetime):
            detected_at = detected_at.isoformat()

        item["detectedAtAlertId"] = (
            f"{detected_at}#{item['alertId']}"
        )

        self._put_item(
            table=self.tables["alerts"],
            item=item,
            condition=(
                "attribute_not_exists(campusId) "
                "AND attribute_not_exists(detectedAtAlertId)"
            ),
        )

        return item

    def update_alert_status(
        self, campus_id: str, alert_id: str, status: str
    ) -> dict[str, Any]:
        existing_alerts = self.list_alerts(campus_id)

        alert = next(
            (
                item for item in existing_alerts
                if item.get("alertId") == alert_id
            ),
            None,
        )

        if not alert:
            raise ValueError(f"Alert not found: {alert_id}")

        response = self._get_client().request(
            "UpdateItem",
            {
                "TableName": self.tables["alerts"],
                "Key": {
                    "campusId": {"S": campus_id},
                    "detectedAtAlertId": {
                        "S": alert["detectedAtAlertId"]
                    },
                },
                "UpdateExpression": "SET #status = :status",
                "ExpressionAttributeNames": {
                    "#status": "status"
                },
                "ExpressionAttributeValues": {
                    ":status": {"S": status},
                },
                "ConditionExpression": "attribute_exists(campusId)",
                "ReturnValues": "ALL_NEW",
            },
        )

        return self._deserialize_item(response.get("Attributes", {}))

    # Facility Scorecards
    def query_scorecards(
        self, building_id: str
    ) -> list[dict[str, Any]]:
        return self._query(
            table=self.tables["scorecards"],
            key_condition="buildingId = :building_id",
            values={":building_id": building_id},
            scan_forward=False,
        )

    # Application Audit Logs
    def record_audit_log(self, entry: dict[str, Any]) -> dict[str, Any]:
        item = dict(entry)

        timestamp = item["timestamp"]
        if isinstance(timestamp, datetime):
            timestamp = timestamp.isoformat()

        item["timestampEventId"] = (
            f"{timestamp}#{item['eventId']}"
        )

        self._put_item(
            table=self.tables["audit"],
            item=item,
            condition=(
                "attribute_not_exists(actorId) "
                "AND attribute_not_exists(timestampEventId)"
            ),
        )

        return item

    def list_audit_logs(
        self, actor_id: str
    ) -> list[dict[str, Any]]:
        return self._query(
            table=self.tables["audit"],
            key_condition="actorId = :actor_id",
            values={":actor_id": actor_id},
            scan_forward=False,
        )
