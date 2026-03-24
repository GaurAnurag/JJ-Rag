import json
import os
import uuid
from datetime import datetime
from typing import List, Optional

HISTORY_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "chat_history")
os.makedirs(HISTORY_DIR, exist_ok=True)

INDEX_FILE = os.path.join(HISTORY_DIR, "_index.json")
MAX_SESSIONS = 5


def _load_index() -> list:
    if os.path.exists(INDEX_FILE):
        with open(INDEX_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save_index(index: list):
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2)


def _session_path(session_id: str) -> str:
    return os.path.join(HISTORY_DIR, f"{session_id}.json")


def list_sessions() -> list:
    """Return the list of session summaries (id, title, timestamp), newest first."""
    index = _load_index()
    return index[:MAX_SESSIONS]


def get_session(session_id: str) -> Optional[dict]:
    """Load and return a full session including all messages."""
    path = _session_path(session_id)
    if not os.path.exists(path):
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_session(session_id: str, title: str, messages: list) -> dict:
    """Save or update a chat session. Returns the saved session summary."""
    session_data = {
        "id": session_id,
        "title": title[:80],
        "messages": messages,
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }

    # Write session file
    with open(_session_path(session_id), "w", encoding="utf-8") as f:
        json.dump(session_data, f, indent=2, ensure_ascii=False)

    # Update index
    index = _load_index()
    idx = next((i for i, s in enumerate(index) if s["id"] == session_id), None)
    summary = {
        "id": session_data["id"],
        "title": session_data["title"],
        "timestamp": session_data["timestamp"],
        "message_count": len(messages),
    }

    if idx is not None:
        index[idx] = summary
    else:
        index.insert(0, summary)

    # Enforce max sessions — delete old files
    while len(index) > MAX_SESSIONS:
        old = index.pop()
        old_path = _session_path(old["id"])
        if os.path.exists(old_path):
            os.remove(old_path)

    _save_index(index)
    return summary


def delete_session(session_id: str) -> bool:
    """Delete a session. Returns True if deleted."""
    index = _load_index()
    index = [s for s in index if s["id"] != session_id]
    _save_index(index)

    path = _session_path(session_id)
    if os.path.exists(path):
        os.remove(path)
        return True
    return False


def create_session() -> dict:
    """Create a new empty session and return its summary."""
    session_id = str(uuid.uuid4())[:8]
    return save_session(session_id, "New Chat", [])
