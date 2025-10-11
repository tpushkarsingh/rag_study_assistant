from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import routes_pdf, routes_chat, routes_auth
from .services.rag_pipeline_phase2 import init_rag_components
import os
from dotenv import load_dotenv

# Load environment variables as early as possible
load_dotenv(dotenv_path=os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# Optional: sanity check
print(f"OPENAI_API_KEY ---->: {os.getenv('OPENAI_API_KEY')}")

app = FastAPI(
    title="Student Study Buddy",
    description="An AI-powered study assistant that helps students by processing notes and answering questions.",
    version="1.0.0"
)

# Allow cross-origin requests (adjust origins for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(routes_pdf.router, prefix="/api/v1/notes", tags=["PDF Upload"])
app.include_router(routes_chat.router, prefix="/api/v1/qna", tags=["Chat"])
app.include_router(routes_auth.router, prefix="/auth", tags=["Auth"])
init_rag_components()
# Health check endpoint
@app.get("/api/v1/health", tags=["Health Check"])
def health_check():
    return {"status": "ok"}
