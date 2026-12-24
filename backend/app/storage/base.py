from __future__ import annotations
from datetime import datetime
from typing import Any, Protocol


class StorageProvider(Protocol):
    """Common interface for local and AWS storage providers."""

    # Buildings
    def list_buildings(self, campus_id: str) -> list[dict[str, Any]]:
        ...

    def get_building(
        self, campus_id: str, building_id: str
    ) -> dict[str, Any] | None:
        ...

    # Rooms
    def list_rooms(
        self, building_id: str, floor_id: str | None = None
    ) -> list[dict[str, Any]]:
        ...

    # Sensors
    def list_sensors(
        self, building_id: str, room_id: str | None = None
    ) -> list[dict[str, Any]]:
        ...

    def update_sensor_heartbeat(
        self, building_id: str, sensor_id: str, observed_at: datetime
    ) -> dict[str, Any]:
        ...

    # Telemetry
    def record_telemetry(self, event: dict[str, Any]) -> dict[str, Any]:
        ...

    def query_sensor_readings(
        self,
        sensor_id: str,
        start: datetime,
        end: datetime,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        ...

    # Alerts
    def list_alerts(
        self, campus_id: str, status: str | None = None
    ) -> list[dict[str, Any]]:
        ...

    def put_alert(self, alert: dict[str, Any]) -> dict[str, Any]:
        ...

    def update_alert_status(
        self, campus_id: str, alert_id: str, status: str
    ) -> dict[str, Any]:
        ...

    # Facility scorecards
    def query_scorecards(
        self, building_id: str
    ) -> list[dict[str, Any]]:
        ...

    # Application audit logs
    def record_audit_log(self, entry: dict[str, Any]) -> dict[str, Any]:
        ...

    def list_audit_logs(
        self, actor_id: str
    ) -> list[dict[str, Any]]:
        ...
