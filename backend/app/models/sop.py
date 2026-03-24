from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class DocumentChunk(BaseModel):
    id: str
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    
    # helper properties based on metadata
    @property
    def page(self) -> int:
        return self.metadata.get("page", 0)
        
    @property
    def source(self) -> str:
        return self.metadata.get("source", "unknown")
