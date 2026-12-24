from __future__ import annotations
import csv
import io
import logging
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field

from backend.app.aws.auth import create_aws_auth
from backend.app.aws.sqs import SQSClient
from backend.app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ingestion", tags=["Telemetry Ingestion"])

REQUIRED_CSV_COLUMNS = [
    "sensorId",
    "buildingId",
    "roomId",
    "timestamp",
    "metric",
    "value",
    "unit",
]


class TelemetryEvent(BaseModel):
    sensorId: str = Field(min_length=1)
    buildingId: str = Field(min_length=1)
    eventId: str = Field(min_length=1)
    recordedAt: datetime
    value: float
    unit: str
    type: str
    roomId: str | None = None
    sourceType: str = "AUTOMATED"


def _get_sqs_client() -> SQSClient | None:
    if not settings.AWS_ENABLED or not settings.SQS_TELEMETRY_QUEUE_URL:
        return None
    auth = create_aws_auth(settings.AWS_REGION, "sqs")
    return SQSClient(
        region=settings.AWS_REGION,
        queue_url=settings.SQS_TELEMETRY_QUEUE_URL,
        auth=auth,
    )


@router.post("/telemetry")
def ingest_telemetry(
    event: TelemetryEvent,
    request: Request,
):
    payload = event.model_dump(mode="json")
    try:
        stored = request.app.state.storage.record_telemetry(
            event.model_dump()
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to record telemetry",
        ) from exc

    queued = False
    queue_error: str | None = None
    sqs_client = _get_sqs_client()
    if sqs_client is not None:
        try:
            sqs_client.send_message(payload)
            queued = True
        except Exception as exc:
            logger.warning("Failed to enqueue telemetry event %s to SQS: %s", event.eventId, exc)
            queue_error = str(exc)

    response: dict[str, Any] = {
        "message": "Telemetry recorded successfully",
        "item": stored,
        "queued": queued,
    }
    if queue_error is not None:
        response["queueError"] = queue_error
    return response


def _load_known_sensors(storage: Any) -> set[tuple[str | None, str | None]]:
    if hasattr(storage, "_read"):
        store_data = storage._read()
        return {
            (s.get("sensorId"), s.get("buildingId"))
            for s in store_data.get("sensors", [])
        }

    known: set[tuple[str | None, str | None]] = set()
    if hasattr(storage, "list_sensors"):
        for building_id in ("BLD-01", "BLD-02", "BLD-03", "BLD-04"):
            try:
                for s in storage.list_sensors(building_id):
                    known.add((s.get("sensorId"), s.get("buildingId")))
            except Exception:
                continue
    return known


@router.post("/manual-csv")
async def ingest_manual_csv(
    file: UploadFile = File(...),
    request: Request = None,
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    raw_bytes = await file.read()
    try:
        text = raw_bytes.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded") from exc

    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="CSV header row is missing")

    missing_cols = [c for c in REQUIRED_CSV_COLUMNS if c not in reader.fieldnames]
    if missing_cols:
        raise HTTPException(
            status_code=400,
            detail=f"Missing required CSV columns: {', '.join(missing_cols)}",
        )

    storage = request.app.state.storage
    known_sensors = _load_known_sensors(storage)

    accepted = []
    errors = []

    for row_num, row in enumerate(reader, start=2):
        sensor_id = (row.get("sensorId") or "").strip()
        building_id = (row.get("buildingId") or "").strip()
        room_id = (row.get("roomId") or "").strip()
        ts_raw = (row.get("timestamp") or "").strip()
        metric = (row.get("metric") or "").strip()
        val_raw = (row.get("value") or "").strip()
        unit = (row.get("unit") or "").strip()
        event_id = (row.get("eventId") or "").strip() or f"EVT-MAN-{uuid4().hex[:8].upper()}"

        if not all([sensor_id, building_id, ts_raw, metric, val_raw, unit]):
            errors.append({"row": row_num, "eventId": event_id, "error": "Missing required field value"})
            continue

        if known_sensors and (sensor_id, building_id) not in known_sensors:
            errors.append({
                "row": row_num,
                "eventId": event_id,
                "error": f"Unknown sensorId '{sensor_id}' for buildingId '{building_id}'",
            })
            continue

        try:
            recorded_at = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
            if recorded_at.tzinfo is None:
                recorded_at = recorded_at.replace(tzinfo=timezone.utc)
        except ValueError:
            errors.append({"row": row_num, "eventId": event_id, "error": f"Invalid timestamp '{ts_raw}'"})
            continue

        try:
            value = float(val_raw)
        except ValueError:
            errors.append({"row": row_num, "eventId": event_id, "error": f"Non-numeric value '{val_raw}'"})
            continue

        payload = {
            "sensorId": sensor_id,
            "buildingId": building_id,
            "roomId": room_id or None,
            "eventId": event_id,
            "recordedAt": recorded_at,
            "value": value,
            "unit": unit,
            "type": metric,
            "sourceType": "MANUAL_UPLOAD",
            "source": "manual_upload",
            "isVerified": False,
            "dataQuality": "unverified",
            "verificationStatus": "UNVERIFIED",
            "label": "Manually Uploaded",
            "uploadFileName": file.filename,
        }

        try:
            stored = storage.record_telemetry(payload)
            stored.update({
                "source": "manual_upload",
                "isVerified": False,
                "dataQuality": "unverified",
                "verificationStatus": "UNVERIFIED",
                "label": "Manually Uploaded",
                "uploadFileName": file.filename,
            })
            accepted.append(stored)
        except ValueError as exc:
            errors.append({"row": row_num, "eventId": event_id, "error": str(exc)})

    if accepted and hasattr(storage, "record_audit_log"):
        now_iso = datetime.now(timezone.utc).isoformat()
        storage.record_audit_log({
            "actorId": "ADMIN-LOCAL",
            "eventId": f"AUD-MAN-{uuid4().hex[:8].upper()}",
            "timestamp": now_iso,
            "action": "MANUAL_TELEMETRY_CSV_UPLOAD",
            "resourceId": file.filename,
            "details": {
                "acceptedCount": len(accepted),
                "rejectedCount": len(errors),
                "source": "manual_upload",
                "dataQuality": "unverified",
            },
        })

    return {
        "fileName": file.filename,
        "verificationStatus": "UNVERIFIED",
        "label": "Manually Uploaded",
        "dataQuality": "unverified",
        "acceptedCount": len(accepted),
        "rejectedCount": len(errors),
        "accepted": accepted,
        "errors": errors,
    }
