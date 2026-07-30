import sys
from pathlib import Path

# Allow `backend.app.*` imports when running via uvicorn from backend/ or `python main.py` from app/
_project_root = Path(__file__).resolve().parents[2]
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

import os

os.environ.setdefault("TRANSFORMERS_NO_TF", "1")
os.environ.setdefault("USE_TF", "0")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

from backend.app.database import engine, Base
from backend.app.routers import vault, scan, audit, evaluation, settings, dashboard
from backend.app.services.evaluation_service import seed_database_if_empty
from backend.app.database import SessionLocal

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Initialize database tables
logger.info("Initializing database tables...")
Base.metadata.create_all(bind=engine)

# Seed database with default data if empty
db = SessionLocal()
try:
    seed_database_if_empty(db)
finally:
    db.close()

app = FastAPI(
    title="Semantic Data Exfiltration Detector API",
    description="Backend API for AI-Powered Confidential Information Leakage Detection",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development ease, allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(dashboard.router)
app.include_router(scan.router)
app.include_router(vault.router)
app.include_router(audit.router)
app.include_router(evaluation.router)
app.include_router(settings.router)

@app.get("/health", tags=["General"])
def health_check():
    """Simple API health check endpoint."""
    return {"status": "healthy", "service": "Semantic Data Exfiltration Detector Backend"}

if __name__ == "__main__":
    uvicorn.run("backend.app.main:app", host="127.0.0.1", port=8000, reload=True)
