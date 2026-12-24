from __future__ import annotations
from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("")
def list_alerts(
    request: Request,
    campus_id: str = "CAMPUS-01",
    status: str | None = None,
):
    try:
        alerts = request.app.state.storage.list_alerts(campus_id, status)
        return {
            "campusId": campus_id,
            "count": len(alerts),
            "items": alerts,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve alerts",
        ) from exc


@router.patch("/{alert_id}/status")
def update_alert_status(
    alert_id: str,
    request: Request,
    campus_id: str = "CAMPUS-01",
    status: str = "Acknowledged",
):
    if status not in {"New", "Acknowledged", "Resolved"}:
        raise HTTPException(status_code=400, detail="Invalid alert status")

    try:
        return request.app.state.storage.update_alert_status(
            campus_id,
            alert_id,
            status,
        )
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Alert not found") from exc
