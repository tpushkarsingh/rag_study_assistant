from fastapi import APIRouter, UploadFile, File, HTTPException, Form, Depends
from ..services.rag_pipeline_phase2 import process_and_store_pdf, is_valid_session, clean_up_file,init_session, save_session_to_db
from .routes_auth import get_current_user
import tempfile
import uuid

router = APIRouter()

@router.post("/upload-pdf")
async def upload_pdf(
    file: UploadFile = File(...),
    session_id: str = Form(...),
    current_user: dict = Depends(get_current_user)
):
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id is required")
    
    if not is_valid_session(session_id, current_user["user_id"]):
        raise HTTPException(status_code=400, detail="Invalid or expired session_id")
    
    session_id = session_id or str(uuid.uuid4())

    save_session_to_db(session_id,current_user["user_id"])
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    # Save temp file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(await file.read())
        temp_file_path = temp_file.name

    try:
        # Process PDF and store in session-specific vector store
        process_and_store_pdf(temp_file_path, session_id=session_id)
        return {"message": "PDF processed successfully.", "session_id": session_id}
    finally:
        clean_up_file(temp_file_path)