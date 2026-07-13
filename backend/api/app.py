from services.chat_service import process_chat_message
from schemas.chat import ChatRequest
from fastapi import FastAPI, BackgroundTasks

app = FastAPI()

@app.post("/chat")
async def process_chat(req: ChatRequest, background_tasks: BackgroundTasks):
    reply = await process_chat_message(req, background_tasks)
    print(reply)
    return {"reply": reply}
