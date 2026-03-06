from fastapi import APIRouter
router = APIRouter()

_last_drifts = []

@router.get("/drift")
def get_drifts():
    return {"drifts": _last_drifts}

@router.post("/drift/{index}/approve")
def approve_drift(index: int):
    if 0 <= index < len(_last_drifts):
        _last_drifts[index]["decision"] = "Approved"
    return {"status": "ok"}

@router.post("/drift/{index}/reject")
def reject_drift(index: int):
    if 0 <= index < len(_last_drifts):
        _last_drifts[index]["decision"] = "Rejected"
    return {"status": "ok"}
