# Pharma RAG Platform - Documentation
Here is a breakdown of what each file does in your Phase 1 Setup.

## Backend (Python/FastAPI)
The backend `/backend/` directory handles the AI logic, database connections, and API endpoints.

- **`app/main.py`**: The entry point for the backend server. It initializes FastAPI and connects your API routers.
- **`app/api/routes_chat.py`**: Defines the API endpoints for the frontend to communicate with. For example, it handles receiving PDF uploads `/api/documents/upload` and receiving chat messages `/api/chat`.
- **`app/core/llm_service.py`**: Contains the `LLMService` class. It safely wraps the OpenAI API so that the platform can send prompts and receive responses from the AI.
- **`app/core/embedding.py`**: Contains the `EmbeddingService`. It converts text (like sentences from your SOPs) into lists of numbers (vector embeddings) so the AI can measure how similar two pieces of text are.
- **`app/core/vector_store.py`**: Handles all connections to ChromaDB. It allows you to save document embeddings and search for them later based on a user's question.
- **`app/core/pdf_parser.py`**: The `PDFParser` utility. It reads a PDF file, extracts the text on each page, and breaks the text down into smaller readable chunks.
- **`app/modules/job_coach/rag_engine.py`**: The central "brain" connecting Phase 1 together. When a user asks a question, this file converts the question to an embedding, searches the vector store for matching SOP chunks, formats the prompt, and tells the LLM to answer the question using the retrieved sources.
- **`app/models/chat.py` & `app/models/sop.py`**: These define the shape of your data (like `ChatResponse`, `Citation`, and `DocumentChunk`) to ensure strict typing.
- **`Dockerfile` & `requirements.txt`**: Used by Docker to install Python and all required libraries inside an isolated container.

## Frontend (React/Vite)
The frontend `/frontend/` directory contains the User Interface you'll interact with in your browser.

- **`src/pages/Chat.jsx`**: The main chat dashboard. It provides the UI for uploading PDFs to the backend, rendering the chat message history, formatting the AI's responses, and displaying citation labels so you can see where the AI got its answers (e.g. *Source: SOP.pdf (Page 4)*).
- **`src/App.jsx`**: The React router. It handles rendering the Chat page.
- **`vite.config.js` & `tailwind.config.js`**: Setup configurations for the Vite build tool and Tailwind (which is used for the modern CSS styling of the tool).
- **`Dockerfile` & `package.json`**: Used by Docker to install Node.js and the React dependencies inside an isolated container.

## Platform Root
- **`docker-compose.yml`**: The master blueprint for running the platform. With one command (`docker-compose up --build`), it spins up 5 containers and connects them together:
  1. Your FastAPI Backend
  2. Your React Frontend
  3. A PostgreSQL Database (for future persistence)
  4. A Redis Cache (for fast in-memory operations)
  5. ChromaDB (the Vector Database)
