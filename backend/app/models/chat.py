from pydantic import BaseModel, Field
from typing import List, Optional

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class Citation(BaseModel):
    source: str
    page: int
    text_snippet: str
    ref_id: int = 0

class ChatResponse(BaseModel):
    answer: str
    sources: List[Citation] = Field(default_factory=list)
