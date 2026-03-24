from fastapi import APIRouter, Body
from pydantic import BaseModel
from typing import List, Optional
from app.core.chat_history import (
    list_sessions,
    get_session,
    save_session,
    delete_session,
    create_session,
)

history_router = APIRouter(prefix="/api/history", tags=["Chat History"])


class MessagePayload(BaseModel):
    role: str
    content: str
    sources: Optional[list] = []


class SaveSessionPayload(BaseModel):
    session_id: str
    title: str
    messages: List[MessagePayload]


@history_router.get("/sessions")
def api_list_sessions():
    """List all saved chat sessions (max 5, newest first)."""
    return {"sessions": list_sessions()}


@history_router.get("/sessions/{session_id}")
def api_get_session(session_id: str):
    """Get a full chat session by ID, including all messages."""
    session = get_session(session_id)
    if not session:
        return {"error": "Session not found"}, 404
    return session


@history_router.post("/sessions")
def api_save_session(payload: SaveSessionPayload):
    """Save or update a chat session."""
    messages = [m.dict() for m in payload.messages]
    summary = save_session(payload.session_id, payload.title, messages)
    return {"status": "saved", "session": summary}


@history_router.post("/sessions/new")
def api_create_session():
    """Create a brand-new empty session."""
    summary = create_session()
    return {"status": "created", "session": summary}


@history_router.delete("/sessions/{session_id}")
def api_delete_session(session_id: str):
    """Delete a session by ID."""
    deleted = delete_session(session_id)
    return {"status": "deleted" if deleted else "not_found"}
