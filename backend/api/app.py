from fastapi import FastAPI
from api.routes.auth import router as auth_router
from api.routes.chat import router as chat_router
from database.database import Base, engine
import database.models

app = FastAPI(title="Mental Health Chatbot API")

@app.on_event("startup")
def startup_event():
    Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(chat_router)
