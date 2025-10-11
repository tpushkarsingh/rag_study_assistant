from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..services.rag_pipeline_phase2 import query_rag_pipeline_2,save_message_to_db,get_session_details_for_session,SessionDetails

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    session_id: str
class ChatResponse(BaseModel):
    answer: str 


@router.post("/chat")
async def chat_with_notes(request: ChatRequest) -> ChatResponse:
    try:
        save_message_to_db(request.session_id, "user", request.query)
        answer = query_rag_pipeline_2(request.query, session_id=request.session_id)
        save_message_to_db(request.session_id, "user", answer)
        return ChatResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get answer: {e}")

