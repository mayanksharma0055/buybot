"""AI Shopping Assistant endpoint — the chatbot available on every page."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_optional_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.misc import ChatMessageRequest, ChatMessageResponse
from app.services.ai_assistant_service import AIAssistantService

router = APIRouter(prefix="/assistant", tags=["AI Assistant"])


@router.post("/chat", response_model=ChatMessageResponse)
async def chat_with_assistant(
    data: ChatMessageRequest,
    user: User | None = Depends(get_optional_current_user),
    db: AsyncSession = Depends(get_db),
) -> ChatMessageResponse:
    return await AIAssistantService(db).chat(
        message=data.message,
        conversation_id=data.conversation_id,
        user_id=user.id if user else None,
    )
