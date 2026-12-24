from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/buildings", tags=["Buildings"])


@router.get("")
def list_buildings(
    request: Request,
    campus_id: str = "CAMPUS-01",
):
    try:
        buildings = request.app.state.storage.list_buildings(campus_id)
        return {
            "campusId": campus_id,
            "count": len(buildings),
            "items": buildings,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve buildings",
        ) from exc


@router.get("/{building_id}")
def get_building(
    building_id: str,
    request: Request,
    campus_id: str = "CAMPUS-01",
):
    building = request.app.state.storage.get_building(
        campus_id,
        building_id,
    )

    if building is None:
        raise HTTPException(
            status_code=404,
            detail="Building not found",
        )

    return building
