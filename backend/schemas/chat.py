from datetime import datetime

from pydantic import BaseModel


class ChatRequest(BaseModel):
    chat_id: str
    message: str


class ConversationSummary(BaseModel):
    id: str
    created_at: datetime

    class Config:
        orm_mode = True


class MessageRead(BaseModel):
    id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        orm_mode = True


class ConversationDetail(BaseModel):
    id: str
    created_at: datetime
    messages: list[MessageRead]

    class Config:
        orm_mode = True
