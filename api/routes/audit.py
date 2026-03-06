import json, os
from fastapi import APIRouter
from core.config import AUDIT_PATH

router = APIRouter()

@router.get("/audit")
def get_audit():
    if os.path.exists(AUDIT_PATH):
        with open(AUDIT_PATH) as f:
            return {"log": json.load(f)}
    return {"log": []}