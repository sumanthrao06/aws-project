import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from backend.app.storage.local import LocalJsonStore


class TestLocalJsonStore(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = LocalJsonStore(
            Path(self.temp_dir.name) / "test_store.json"
        )
        self.now = datetime.now(timezone.utc)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_building_and_sensor_storage(self):
        data = self.store._read()
        data["buildings"].append({
            "campusId": "CAMPUS-01",
            "buildingId": "BLD-01",
            "name": "Science Hall"
        })
        data["sensors"].append({
            "buildingId": "BLD-01",
            "sensorId": "SNS-01",
            "roomId": "ROOM-01"
        })
        self.store._write(data)

        self.assertEqual(
            len(self.store.list_buildings("CAMPUS-01")), 1
        )
        self.assertEqual(
            len(self.store.list_sensors("BLD-01")), 1
        )

        result = self.store.update_sensor_heartbeat(
            "BLD-01", "SNS-01", self.now
        )
        self.assertEqual(result["lastSeen"], self.store._utc(self.now))

    def test_telemetry_storage_and_duplicate_prevention(self):
        event = {
            "sensorId": "SNS-01",
            "buildingId": "BLD-01",
            "eventId": "EVENT-001",
            "recordedAt": self.now,
            "value": 25.5,
            "unit": "C",
            "type": "temperature"
        }

        saved = self.store.record_telemetry(event)
        self.assertEqual(saved["eventId"], "EVENT-001")

        results = self.store.query_sensor_readings(
            "SNS-01",
            self.now - timedelta(minutes=1),
            self.now + timedelta(minutes=1)
        )
        self.assertEqual(len(results), 1)

        with self.assertRaises(ValueError):
            self.store.record_telemetry(event)

    def test_alert_storage_and_status_update(self):
        alert = {
            "campusId": "CAMPUS-01",
            "alertId": "ALERT-001",
            "detectedAt": self.now,
            "status": "New"
        }

        self.store.put_alert(alert)
        self.assertEqual(
            len(self.store.list_alerts("CAMPUS-01")), 1
        )

        updated = self.store.update_alert_status(
            "CAMPUS-01", "ALERT-001", "Acknowledged"
        )
        self.assertEqual(updated["status"], "Acknowledged")

    def test_scorecard_storage(self):
        data = self.store._read()
        data["scorecards"].append({
            "buildingId": "BLD-01",
            "periodTypePeriodStart": "MONTHLY#2026-12"
        })
        self.store._write(data)

        self.assertEqual(
            len(self.store.query_scorecards("BLD-01")), 1
        )

    def test_audit_log_storage(self):
        entry = {
            "actorId": "USER-001",
            "eventId": "AUDIT-001",
            "timestamp": self.now,
            "action": "SENSOR_UPDATED"
        }

        saved = self.store.record_audit_log(entry)
        self.assertEqual(saved["actorId"], "USER-001")
        self.assertEqual(len(self.store._read()["audit_logs"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
