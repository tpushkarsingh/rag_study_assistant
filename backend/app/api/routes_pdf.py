from fastapi import APIRouter, UploadFile, File, HTTPException
from ..services.rag_pipeline import process_and_store_pdf, query_rag_pipeline, clean_up_file
import tempfile

router = APIRouter()

@router.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    # Save the uploaded file to a temporary location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
        temp_file.write(await file.read())
        temp_file_path = temp_file.name

    try:
        # Process the PDF and store its embeddings
        process_and_store_pdf(temp_file_path)
        return {"message": "PDF processed and stored successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")
    finally:
        # Clean up the temporary file
        clean_up_file(temp_file_path)