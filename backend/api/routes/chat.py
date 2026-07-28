from uuid import uuid4
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from database.database import SessionLocal
from database.models import Conversation, Message
from schemas.chat import ChatRequest, ConversationSummary, ConversationDetail
from services.auth_service import get_current_user
from services.chat_service import process_chat_message

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/")
async def process_chat(
    req: ChatRequest,
    background_tasks: BackgroundTasks,
    current_user=Depends(get_current_user),
):
    reply = await process_chat_message(req, background_tasks, current_user.id)
    return {"reply": reply}


@router.post(
    "/conversations",
    response_model=ConversationSummary,
    status_code=status.HTTP_201_CREATED,
)
def create_conversation(current_user=Depends(get_current_user)):
    db = SessionLocal()
    try:
        conversation_id = str(uuid4())
        conversation = Conversation(
            id=conversation_id,
            user_id=current_user.id,
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation
    finally:
        db.close()


@router.get(
    "/conversations",
    response_model=List[ConversationSummary],
)
def list_conversations(current_user=Depends(get_current_user)):
    db = SessionLocal()
    try:
        conversations = (
            db.query(Conversation)
            .filter(Conversation.user_id == current_user.id)
            .order_by(Conversation.created_at.desc())
            .all()
        )
        return conversations
    finally:
        db.close()


@router.get(
    "/conversations/{chat_id}",
    response_model=ConversationDetail,
)
def get_conversation(chat_id: str, current_user=Depends(get_current_user)):
    db = SessionLocal()
    try:
        conversation = (
            db.query(Conversation)
            .filter(Conversation.id == chat_id)
            .first()
        )
        if not conversation or conversation.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found",
            )

        messages_db = (
            db.query(Message)
            .filter(Message.conversation_id == chat_id)
            .order_by(Message.id.asc())
            .all()
        )
        return {
            "id": conversation.id,
            "created_at": conversation.created_at,
            "messages": messages_db,
        }
    finally:
        db.close()
