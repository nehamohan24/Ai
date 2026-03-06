from fastapi import APIRouter
from core.models import QueryRequest
from rag.retriever import answer_query

router = APIRouter()

@router.post("/query")
def nl_query(req: QueryRequest):
    return answer_query(req.question, req.history)