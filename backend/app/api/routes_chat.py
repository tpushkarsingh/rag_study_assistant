from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.rag_pipeline import query_rag_pipeline

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
class ChatResponse(BaseModel):
    answer: str 
@router.post("/chat")
async def chat_with_notes(request: ChatRequest) ->  ChatResponse:
    try:
        answer = query_rag_pipeline(request.query)
        return ChatResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get answer: {e}")