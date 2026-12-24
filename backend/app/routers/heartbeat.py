from datetime import datetime, timezone

from fastapi import APIRouter, Request, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/sensors", tags=["Sensor Health"])


class HeartbeatEvent(BaseModel):
    buildingId: str
    sensorId: str
    observedAt: datetime


@router.post("/heartbeat")
def update_heartbeat(
    event: HeartbeatEvent,
    request: Request,
):
    try:
        result = request.app.state.storage.update_sensor_heartbeat(
            event.buildingId,
            event.sensorId,
            event.observedAt,
        )
        return {
            "message": "Sensor heartbeat updated",
            "sensor": result,
        }
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
