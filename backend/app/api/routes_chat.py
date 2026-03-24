from fastapi import APIRouter, UploadFile, File, BackgroundTasks, HTTPException, Header, Depends
from fastapi.responses import FileResponse, StreamingResponse
from app.models.chat import ChatRequest, ChatResponse
from app.core.logger import get_logger
from app.modules.job_coach.rag_engine import RAGEngine
from app.core.pdf_parser import PDFParser
from app.core.embedding import EmbeddingService
from app.core.vector_store import VectorStore
from app.models.sop import DocumentChunk
from app.core.auth import get_current_user
from app.models.user import User
import os
import shutil
import uuid

# Persistent uploads directory
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)

router = APIRouter(prefix="/api/chat", tags=["Chat"])
docs_router = APIRouter(prefix="/api/documents", tags=["Documents"])

rag_engine = RAGEngine()
pdf_parser = PDFParser()
embedder = EmbeddingService()
vector_store = VectorStore()
logger = get_logger()

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".csv", ".doc", ".docx", ".json"}

@router.post("/", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest, current_user: User = Depends(get_current_user)):
    logger.info(f"Received chat request: {request.message[:50]}... from {current_user.email}")
    try:
        response = await rag_engine.answer_query(request.message)
        return response
    except Exception as e:
        logger.error(f"Error in chat_with_agent: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stream")
async def chat_with_agent_stream(request: ChatRequest, current_user: User = Depends(get_current_user)):
    logger.info(f"Received streaming chat request: {request.message[:50]}... from {current_user.email}")
    try:
        async def event_generator():
            async for chunk in rag_engine.answer_query_stream(request.message):
                yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"
            
        return StreamingResponse(event_generator(), media_type="text/event-stream")
    except Exception as e:
        logger.error(f"Error in chat_stream: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def parse_text_file(file_path: str, source_name: str, chunk_size: int = 1000):
    """Parse plain text files (.txt, .md, .csv, etc.) into chunks."""
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    
    chunks = []
    paragraphs = content.split("\n\n")
    current_chunk = ""
    page_num = 1
    
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue
        if len(current_chunk) + len(para) < chunk_size:
            current_chunk += para + "\n"
        else:
            if current_chunk.strip():
                chunks.append(DocumentChunk(
                    id=str(uuid.uuid4()),
                    text=current_chunk.strip(),
                    metadata={"source": source_name, "page": page_num}
                ))
                page_num += 1
            current_chunk = para + "\n"
    
    if current_chunk.strip():
        chunks.append(DocumentChunk(
            id=str(uuid.uuid4()),
            text=current_chunk.strip(),
            metadata={"source": source_name, "page": page_num}
        ))
    
    return chunks

async def process_document_bg(file_path: str, filename: str):
    try:
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == ".pdf":
            chunks = pdf_parser.parse_file(file_path, source_name=filename)
        else:
            chunks = parse_text_file(file_path, source_name=filename)
        
        if not chunks:
            return
            
        texts = [chunk.text for chunk in chunks]
        ids = [chunk.id for chunk in chunks]
        metadatas = [chunk.metadata for chunk in chunks]
        
        batch_size = 100
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]
            batch_metadatas = metadatas[i:i + batch_size]
            
            embeddings = await embedder.get_embeddings(batch_texts)
            
            vector_store.add_documents(
                ids=batch_ids,
                embeddings=embeddings,
                documents=batch_texts,
                metadatas=batch_metadatas
            )
    except Exception as e:
        print(f"Error processing document: {e}")

@docs_router.post("/upload")
async def upload_document(
    background_tasks: BackgroundTasks, 
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    logger.info(f"Upload request for {file.filename} by {current_user.email} (Role: {current_user.role})")
    if current_user.role != "Admin":
        logger.warning(f"Unauthorized upload attempt by {current_user.email}")
        raise HTTPException(status_code=403, detail="Unauthorized. Only Admins can upload compliance source documents.")
        
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported file format '{ext}'. Supported: {', '.join(SUPPORTED_EXTENSIONS)}"
        )
        
    save_path = os.path.join(UPLOADS_DIR, file.filename)
    
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    background_tasks.add_task(process_document_bg, save_path, file.filename)
    
    return {"message": "Document uploaded and processing started in background", "filename": file.filename}

@docs_router.get("/")
def list_documents():
    """List all uploaded documents."""
    files = []
    for f in os.listdir(UPLOADS_DIR):
        fpath = os.path.join(UPLOADS_DIR, f)
        if os.path.isfile(fpath):
            files.append({"name": f, "size": os.path.getsize(fpath)})
    return {"documents": files}


@docs_router.get("/view/{filename}")
def view_document(filename: str):
    """Serve an uploaded document for viewing."""
    file_path = os.path.join(UPLOADS_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Determine content type
    ext = os.path.splitext(filename)[1].lower()
    content_types = {
        ".pdf": "application/pdf",
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".csv": "text/csv",
        ".json": "application/json",
        ".doc": "application/msword",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }
    media_type = content_types.get(ext, "application/octet-stream")
    
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=filename,
        headers={"Content-Disposition": f"inline; filename=\"{filename}\""}
    )
