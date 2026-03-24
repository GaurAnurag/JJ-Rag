from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from app.core.logger import get_logger

router = APIRouter(prefix="/api/feedback", tags=["Feedback"])
logger = get_logger()

class FeedbackRequest(BaseModel):
    message_id: str
    is_positive: bool
    comments: Optional[str] = None

@router.post("/")
async def submit_feedback(request: FeedbackRequest):
    """
    Endpoint to capture thumbs up/down feedback for a response.
    In a real system, this would write to a database. For now, it logs it.
    """
    feedback_type = "POSITIVE (+1)" if request.is_positive else "NEGATIVE (-1)"
    logger.info(f"FEEDBACK RECEIVED: {feedback_type} for msg {request.message_id}. Comments: {request.comments}")
    
    return {"status": "success", "message": "Feedback recorded."}
