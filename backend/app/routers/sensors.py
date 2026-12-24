from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/sensors", tags=["Sensors"])


@router.get("")
def list_sensors(
    request: Request,
    building_id: str,
):
    try:
        sensors = request.app.state.storage.list_sensors(building_id)
        return {
            "buildingId": building_id,
            "count": len(sensors),
            "items": sensors,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve sensors",
        ) from exc
