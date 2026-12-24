from fastapi import APIRouter, Request, HTTPException

router = APIRouter(prefix="/audit", tags=["Audit Logs"])


@router.get("")
def list_audit_logs(
    request: Request,
    actor_id: str,
):
    try:
        logs = request.app.state.storage.list_audit_logs(actor_id)

        return {
            "actorId": actor_id,
            "count": len(logs),
            "items": logs,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve audit logs",
        ) from exc
