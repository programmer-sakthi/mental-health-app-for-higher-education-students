from pydantic import BaseModel

class ChatRequest(BaseModel):
    user_id: int
    chat_id: str
    message: str