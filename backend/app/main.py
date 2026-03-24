from dotenv import load_dotenv
load_dotenv()  # Load .env file BEFORE anything else

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from app.api.routes_chat import router as chat_router, docs_router
from app.api.routes_history import history_router
from app.api.routes_feedback import router as feedback_router
from app.api.routes_auth import router as auth_router
from app.core.logger import get_logger
from app.core.database import engine, Base
import time
import os
from pathlib import Path

logger = get_logger()

# Compute absolute path to static directory
BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)
logger.info(f"Static directory resolved to: {STATIC_DIR}")
logger.info(f"PDF.js viewer exists: {(STATIC_DIR / 'pdfjs' / 'web' / 'viewer.html').exists()}")

app = FastAPI(title="Pharma RAG Platform API", version="0.1.0")

# Initialize SQLite database tables
Base.metadata.create_all(bind=engine)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Middleware to log all requests and response times."""
    start_time = time.time()
    response = await call_next(request)
    process_time = (time.time() - start_time) * 1000
    logger.info(
        f"{request.client.host} - \"{request.method} {request.url.path}\" "
        f"{response.status_code} - {process_time:.2f}ms"
    )
    return response

# Include API routers
app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(chat_router)
app.include_router(docs_router)
app.include_router(history_router)
app.include_router(feedback_router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Pharma RAG Platform API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

# Serve static files via explicit route (replaces StaticFiles mount for reliability)
@app.get("/static/{file_path:path}")
async def serve_static(file_path: str):
    """Serve static files (PDF.js viewer, etc.) from backend/static/ directory."""
    full_path = STATIC_DIR / file_path
    if not full_path.exists() or not full_path.is_file():
        logger.warning(f"Static file not found: {full_path}")
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail=f"Static file not found: {file_path}")
    
    # Determine content type
    ext = full_path.suffix.lower()
    content_types = {
        ".html": "text/html",
        ".css": "text/css",
        ".js": "application/javascript",
        ".mjs": "application/javascript",
        ".json": "application/json",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".svg": "image/svg+xml",
        ".woff": "font/woff",
        ".woff2": "font/woff2",
        ".ttf": "font/ttf",
        ".map": "application/json",
        ".pdf": "application/pdf",
        ".properties": "text/plain",
        ".ftl": "text/plain",
    }
    media_type = content_types.get(ext, "application/octet-stream")
    
    return FileResponse(
        path=str(full_path),
        media_type=media_type,
    )
