from __future__ import annotations
import json
import math
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Union, Any


class LocalJsonStore:
    """Persistent local JSON implementation of the campus storage interface."""

    def __init__(self, file_path: Union[str, Path] = "backend/data/local_store.json"):
        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()

        if not self.file_path.exists():
            self._write({
                "buildings": [],
                "rooms": [],
                "sensors": [],
                "readings": [],
                "alerts": [],
                "scorecards": [],
                "audit_logs": [],
            })

    @staticmethod
    def _utc(value: datetime) -> str:
        if value.tzinfo is None:
            raise ValueError("Timestamp must include a timezone")
        return value.astimezone(timezone.utc).isoformat(
            timespec="milliseconds"
        ).replace("+00:00", "Z")

    @staticmethod
    def _parse_timestamp(value: str) -> datetime:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    def _read(self) -> dict[str, Any]:
        with self._lock:
            with self.file_path.open("r", encoding="utf-8") as file:
                return json.load(file)

    def _write(self, data: dict[str, Any]) -> None:
        with self._lock:
            temporary = self.file_path.with_suffix(".tmp")
            with temporary.open("w", encoding="utf-8") as file:
                json.dump(data, file, indent=2, ensure_ascii=False)
            temporary.replace(self.file_path)

    def _update(self, collection: str, items: list[dict[str, Any]]) -> None:
        data = self._read()
        data[collection] = items
        self._write(data)

    def list_buildings(self, campus_id: str) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["buildings"]
            if item.get("campusId") == campus_id
        ]

    def get_building(
        self, campus_id: str, building_id: str
    ) -> dict[str, Any] | None:
        return next(
            (
                item for item in self.list_buildings(campus_id)
                if item.get("buildingId") == building_id
            ),
            None,
        )

    def list_rooms(
        self, building_id: str, floor_id: str | None = None
    ) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["rooms"]
            if item.get("buildingId") == building_id
            and (floor_id is None or item.get("floorId") == floor_id)
        ]

    def list_sensors(
        self, building_id: str, room_id: str | None = None
    ) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["sensors"]
            if item.get("buildingId") == building_id
            and (room_id is None or item.get("roomId") == room_id)
        ]

    def update_sensor_heartbeat(
        self, building_id: str, sensor_id: str, observed_at: datetime
    ) -> dict[str, Any]:
        timestamp = self._utc(observed_at)
        data = self._read()

        for sensor in data["sensors"]:
            if (
                sensor.get("buildingId") == building_id
                and sensor.get("sensorId") == sensor_id
            ):
                sensor["lastSeen"] = timestamp
                self._write(data)
                return sensor

        raise KeyError(f"Sensor not found: {sensor_id}")

    def record_telemetry(self, event: dict[str, Any]) -> dict[str, Any]:
        sensor_id = str(event.get("sensorId", "")).strip()
        event_id = str(event.get("eventId", "")).strip()
        building_id = str(event.get("buildingId", "")).strip()

        if not sensor_id or not event_id or not building_id:
            raise ValueError("sensorId, eventId and buildingId are required")

        recorded_at = event.get("recordedAt")
        if isinstance(recorded_at, str):
            recorded_at = self._parse_timestamp(recorded_at)
        if not isinstance(recorded_at, datetime):
            raise ValueError("recordedAt must be an ISO-8601 timestamp")
        timestamp = self._utc(recorded_at)

        value = event.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Telemetry value must be numeric")
        if not math.isfinite(value):
            raise ValueError("Telemetry value must be finite")

        data = self._read()
        if any(item.get("eventId") == event_id for item in data["readings"]):
            raise ValueError(f"Duplicate telemetry event: {event_id}")

        item = {
            **event,
            "sensorId": sensor_id,
            "buildingId": building_id,
            "eventId": event_id,
            "timestamp": timestamp,
            "timestampEventId": f"{timestamp}#{event_id}",
            "value": value,
            "sourceType": event.get("sourceType", "AUTOMATED"),
            "verificationStatus": event.get(
                "verificationStatus", "NOT_REQUIRED"
            ),
        }
        item.pop("recordedAt", None)
        data["readings"].append(item)
        self._write(data)
        return item

    def query_sensor_readings(
        self,
        sensor_id: str,
        start: datetime,
        end: datetime,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        if start.tzinfo is None or end.tzinfo is None:
            raise ValueError("Start and end must include timezones")
        if start >= end:
            raise ValueError("start must be earlier than end")
        if not 1 <= limit <= 5000:
            raise ValueError("limit must be between 1 and 5000")

        start_utc = start.astimezone(timezone.utc)
        end_utc = end.astimezone(timezone.utc)

        results = []
        for item in self._read()["readings"]:
            if item.get("sensorId") != sensor_id:
                continue
            timestamp = self._parse_timestamp(item["timestamp"])
            if start_utc <= timestamp <= end_utc:
                results.append(item)

        results.sort(key=lambda item: item["timestampEventId"])
        return results[:limit]

    def list_alerts(
        self, campus_id: str, status: str | None = None
    ) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["alerts"]
            if item.get("campusId") == campus_id
            and (status is None or item.get("status") == status)
        ]

    def put_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        campus_id = str(alert.get("campusId", "")).strip()
        alert_id = str(alert.get("alertId", "")).strip()
        detected_at = alert.get("detectedAt")

        if isinstance(detected_at, str):
            detected_at = self._parse_timestamp(detected_at)
        if not campus_id or not alert_id or not isinstance(detected_at, datetime):
            raise ValueError("campusId, alertId and detectedAt are required")

        timestamp = self._utc(detected_at)
        item = {
            **alert,
            "campusId": campus_id,
            "detectedAt": timestamp,
            "detectedAtAlertId": f"{timestamp}#{alert_id}",
        }

        data = self._read()
        if any(
            existing.get("campusId") == campus_id
            and existing.get("alertId") == alert_id
            for existing in data["alerts"]
        ):
            raise ValueError(f"Duplicate alert: {alert_id}")

        data["alerts"].append(item)
        self._write(data)
        return item

    def update_alert_status(
        self, campus_id: str, alert_id: str, status: str
    ) -> dict[str, Any]:
        data = self._read()

        for alert in data["alerts"]:
            if (
                alert.get("campusId") == campus_id
                and alert.get("alertId") == alert_id
            ):
                alert["status"] = status
                self._write(data)
                return alert

        raise KeyError(f"Alert not found: {alert_id}")

    def query_scorecards(self, building_id: str) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["scorecards"]
            if item.get("buildingId") == building_id
        ]

    def record_audit_log(self, entry: dict[str, Any]) -> dict[str, Any]:
        actor_id = str(entry.get("actorId", "")).strip()
        event_id = str(entry.get("eventId", "")).strip()
        timestamp_value = entry.get("timestamp")

        if isinstance(timestamp_value, str):
            timestamp_value = self._parse_timestamp(timestamp_value)
        if not actor_id or not event_id or not isinstance(
            timestamp_value, datetime
        ):
            raise ValueError("actorId, eventId and timestamp are required")

        timestamp = self._utc(timestamp_value)
        item = {
            **entry,
            "actorId": actor_id,
            "timestamp": timestamp,
            "timestampEventId": f"{timestamp}#{event_id}",
        }

        data = self._read()
        data["audit_logs"].append(item)
        self._write(data)
        return item

    def list_audit_logs(
        self, actor_id: str
    ) -> list[dict[str, Any]]:
        return [
            item for item in self._read()["audit_logs"]
            if item.get("actorId") == actor_id
        ]
