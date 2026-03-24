import chromadb
from chromadb.config import Settings
import os
from typing import List, Dict, Any, Optional

class VectorStore:
    def __init__(self, collection_name: str = "pharma_docs"):
        # Since docker isn't running, use local persistent storage instead of HTTP client
        persist_dir = os.path.join(os.path.dirname(__file__), "..", "..", "chroma_db")
        os.makedirs(persist_dir, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=persist_dir)
        self.collection = self.client.get_or_create_collection(name=collection_name)

    def add_documents(self, ids: List[str], embeddings: List[List[float]], documents: List[str], metadatas: Optional[List[Dict[str, Any]]] = None):
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas
        )

    def search(self, query_embeddings: List[List[float]], n_results: int = 5, where: Optional[Dict[str, Any]] = None):
        return self.collection.query(
            query_embeddings=query_embeddings,
            n_results=n_results,
            where=where
        )

    def delete(self, ids: List[str]):
        self.collection.delete(ids=ids)
