from fastapi import APIRouter, BackgroundTasks, Depends
from schemas.chat import ChatRequest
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
