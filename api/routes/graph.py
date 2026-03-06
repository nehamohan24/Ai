from fastapi import APIRouter
router = APIRouter()
_last_graph = {}

@router.get("/graph")
def get_graph():
    return _last_graph