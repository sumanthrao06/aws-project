from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/scorecards", tags=["Facility Scorecards"])


@router.get("")
def list_scorecards(
    request: Request,
    building_id: str,
):
    try:
        scorecards = request.app.state.storage.query_scorecards(building_id)

        return {
            "buildingId": building_id,
            "count": len(scorecards),
            "items": scorecards,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve facility scorecards",
        ) from exc
