from __future__ import annotations
from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/rooms", tags=["Rooms"])


@router.get("")
def list_rooms(
    request: Request,
    building_id: str,
    floor_id: str | None = None,
):
    try:
        rooms = request.app.state.storage.list_rooms(
            building_id,
            floor_id,
        )
        return {
            "buildingId": building_id,
            "floorId": floor_id,
            "count": len(rooms),
            "items": rooms,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve rooms",
        ) from exc
