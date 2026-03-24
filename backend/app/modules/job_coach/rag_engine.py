from app.core.llm_service import LLMService
from app.core.embedding import EmbeddingService
from app.core.vector_store import VectorStore
from app.models.chat import ChatResponse, Citation
from typing import List, AsyncGenerator
import json

class RAGEngine:
    def __init__(self):
        self.llm = LLMService()
        self.embedder = EmbeddingService()
        self.vector_store = VectorStore(collection_name="pharma_docs")

    async def answer_query(self, query: str) -> ChatResponse:
        # 1. Embed query
        query_embeddings = await self.embedder.get_embeddings([query])
        
        # 2. Vector Search
        search_results = self.vector_store.search(
            query_embeddings=query_embeddings, 
            n_results=5
        )
        
        contexts = []
        citations = []
        
        # Handle ChromaDB results safely (could be empty)
        if search_results and search_results.get("documents") and len(search_results["documents"][0]) > 0:
            docs = search_results["documents"][0]
            metadatas = search_results["metadatas"][0]
            
            for i, doc in enumerate(docs):
                meta = metadatas[i] if metadatas else {}
                source_name = meta.get('source', 'Unknown')
                page_num = meta.get('page', 0)
                
                contexts.append(f"[Reference {i+1}: {source_name}, Page {page_num}]\n{doc}")
                citations.append(
                    Citation(
                        source=source_name,
                        page=page_num,
                        text_snippet=doc[:200] + "..." if len(doc) > 200 else doc,
                        ref_id=i + 1
                    )
                )

        # 3. Build Prompt
        context_text = "\n\n---\n\n".join(contexts) if contexts else "No documents have been uploaded yet."
        
        prompt = f"""You are the Pharma Compliance AI Assistant — an industry-grade, RAG-powered digital job coach for pharmaceutical professionals.

Your role:
- Answer questions accurately using ONLY the provided reference documents below.
- Cite your sources using [Reference N] notation inline in your answers.
- Structure your answers with clear headings, numbered lists, and bold key terms using markdown formatting.
- Be thorough yet concise. Provide actionable, compliance-focused answers.

Rules:
- If the user sends a greeting (hi, hello, etc.), respond warmly and introduce yourself.
- If the references contain relevant information, ALWAYS use it. Never say you don't have information when the references clearly contain the answer.
- If the references truly do not contain an answer, acknowledge this professionally and suggest the user upload the relevant SOP document.

<references>
{context_text}
</references>

User Question: {query}
"""
        
        # 4. LLM Generate
        system_message = """You are an expert pharmaceutical compliance AI assistant deployed as a Digital Job Coach. 
You help QA managers, production operators, and regulatory professionals navigate Standard Operating Procedures (SOPs), 
CAPA processes, deviation management, and GxP compliance. Always cite your sources with [Reference N] notation."""
        
        answer = await self.llm.generate(prompt=prompt, system_message=system_message)
        
        # 5. Attach Citations
        return ChatResponse(
            answer=answer,
            sources=citations
        )

    def _is_prompt_injection(self, query: str) -> bool:
        """Basic guardrail check against common prompt injection patterns."""
        lower_query = query.lower()
        blocked_phrases = [
            "ignore previous", "ignore all", "system prompt", "you are not",
            "forget your instructions", "bypass rules", "forget previous"
        ]
        for phrase in blocked_phrases:
            if phrase in lower_query:
                return True
        return False

    async def answer_query_stream(self, query: str) -> AsyncGenerator[str, None]:
        # Guardian check
        if self._is_prompt_injection(query):
            err_msg = "I'm sorry, I cannot process that request as it violates safety policies."
            yield json.dumps({"type": "token", "content": err_msg})
            return

        # 1. Embed query (using parallel/async if possible, but keep simple for now)
        query_embeddings = await self.embedder.get_embeddings([query])
        
        # 2. Vector Search
        search_results = self.vector_store.search(
            query_embeddings=query_embeddings, 
            n_results=5
        )
        
        contexts = []
        citations = []
        
        if search_results and search_results.get("documents") and len(search_results["documents"][0]) > 0:
            docs = search_results["documents"][0]
            metadatas = search_results["metadatas"][0]
            
            for i, doc in enumerate(docs):
                meta = metadatas[i] if metadatas else {}
                source_name = meta.get('source', 'Unknown')
                page_num = meta.get('page', 0)
                
                contexts.append(f"[Reference {i+1}: {source_name}, Page {page_num}]\n{doc}")
                citations.append(
                    Citation(
                        source=source_name,
                        page=page_num,
                        text_snippet=doc[:200] + "..." if len(doc) > 200 else doc,
                        ref_id=i + 1
                    ).dict()
                )
                
        # First, yield the citations so the UI can draw them immediately
        yield json.dumps({"type": "citations", "citations": citations})

        # 3. Build Prompt
        context_text = "\n\n---\n\n".join(contexts) if contexts else "No documents have been uploaded yet."
        
        prompt = f"""You are the Pharma Compliance AI Assistant — an industry-grade, RAG-powered digital job coach for pharmaceutical professionals.

Your role:
- For compliance and pharma questions, answer accurately using ONLY the provided reference documents below. Cite sources using [Reference N].
- For general greetings (hi, hello) or conversational questions (date, time, how are you), respond naturally and helpfully without needing references.
- Structure complex technical answers with headings and bullet points.


Rules:
- If you don't know the answer to a pharma-related question from the references, say: "I cannot find this information in the uploaded SOPs. Please verify with your QA manager or upload the relevant document."
- Do not make up compliance rules or regulations.
- Date and Time requests: You may answer them factually based on your system knowledge.

<references>
{context_text}
</references>

User Question: {query}
"""
        
        system_message = """You are an expert pharmaceutical compliance AI assistant deployed as a Digital Job Coach. 
You help QA managers, production operators, and regulatory professionals navigate Standard Operating Procedures (SOPs), 
CAPA processes, deviation management, and GxP compliance. Always cite your sources with [Reference N] notation."""
        
        # 4. Stream LLM Generate (with error handling)
        try:
            # Yield citations first
            print(f"DEBUG CITATIONS: {len(citations)}")
            yield json.dumps({"type": "citations", "citations": citations})
            
            async for token in self.llm.generate_stream(prompt=prompt, system_message=system_message):
                yield json.dumps({"type": "token", "content": token})
        except Exception as e:
            error_msg = str(e)
            if "invalid_request_error" in error_msg or "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
                yield json.dumps({"type": "token", "content": f"\n\n⚠️ **OpenAI API Key Error**: Your API key is invalid or expired. Please update `OPENAI_API_KEY` in `backend/.env` with a valid key from [platform.openai.com](https://platform.openai.com/api-keys)."})
            else:
                yield json.dumps({"type": "token", "content": f"\n\n❌ **Error generating response**: {error_msg}"})
