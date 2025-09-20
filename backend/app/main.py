from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .api import routes_pdf, routes_chat
from .core import config

app = FastAPI(title="Student Study Buddy", description="An AI-powered study assistant that helps students by processing their notes and answering questions based on them.", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust this in production for security
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)   

app.include_router(routes_pdf.router, prefix="/api/v1/notes", tags=["PDF Upload"])
app.include_router(routes_chat.router, prefix="/api/v1/qna", tags=["Chat"])

@app.get("/api/v1/health", tags=["Health Check"]) 
def health_check():
    return {"status": "ok"}