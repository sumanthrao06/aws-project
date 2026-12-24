from datetime import datetime
from fastapi import APIRouter, Request, HTTPException, Query

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.get("")
def get_telemetry(
    request: Request,
    sensor_id: str,
    start: datetime,
    end: datetime,
    limit: int = Query(default=1000, ge=1, le=5000),
):
    try:
        readings = request.app.state.storage.query_sensor_readings(
            sensor_id=sensor_id,
            start=start,
            end=end,
            limit=limit,
        )
        return {
            "sensorId": sensor_id,
            "count": len(readings),
            "items": readings,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve telemetry",
        ) from exc
