import fitz  # PyMuPDF
import uuid
from typing import List, Optional
import os
from app.models.sop import DocumentChunk

class PDFParser:
    def __init__(self, chunk_size: int = 1000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def parse_file(self, file_path: str, source_name: Optional[str] = None) -> List[DocumentChunk]:
        """Parses a PDF file and returns it as semantically chunked DocumentChunk objects."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
            
        doc = fitz.open(file_path)
        chunks = []
        source = source_name or os.path.basename(file_path)

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text("text")
            
            # Simple chunking logic (extend to semantic splitting using headers if needed)
            paragraphs = text.split("\n\n")
            current_chunk_text = ""
            
            for paragraph in paragraphs:
                paragraph = paragraph.strip()
                if not paragraph:
                    continue
                    
                if len(current_chunk_text) + len(paragraph) < self.chunk_size:
                    current_chunk_text += paragraph + "\n"
                else:
                    if current_chunk_text:
                        chunks.append(
                            DocumentChunk(
                                id=str(uuid.uuid4()),
                                text=current_chunk_text.strip(),
                                metadata={
                                    "source": source,
                                    "page": page_num + 1
                                }
                            )
                        )
                    current_chunk_text = paragraph + "\n"
            
            # Append remaining text on page
            if current_chunk_text.strip():
                chunks.append(
                    DocumentChunk(
                        id=str(uuid.uuid4()),
                        text=current_chunk_text.strip(),
                        metadata={
                            "source": source,
                            "page": page_num + 1
                        }
                    )
                )
                
        return chunks
