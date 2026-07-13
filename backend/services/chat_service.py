from fastapi import BackgroundTasks, HTTPException, status
from database.database import SessionLocal
from database.models import Conversation, Message
from schemas.chat import ChatRequest
from services import groq_service
from services.memory_service import retrieve_relevant_memories, extract_and_store_memories

async def process_chat_message(req: ChatRequest, background_tasks: BackgroundTasks, user_id: int) -> str:
    db = SessionLocal()
    try:
        # Check if conversation exists and belongs to the user
        conversation = db.query(Conversation).filter(Conversation.id == req.chat_id).first()
        if conversation and conversation.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Unauthorized conversation access",
            )

        if not conversation:
            conversation = Conversation(id=req.chat_id, user_id=user_id)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        # Store the user's new message in the database
        user_message = Message(
            conversation_id=req.chat_id,
            role="user",
            content=req.message,
        )
        db.add(user_message)
        db.commit()

        # Fetch last 10 messages of this conversation, ordered by id descending, and reverse them to get chronological order.
        messages_db = (
            db.query(Message)
            .filter(Message.conversation_id == req.chat_id)
            .order_by(Message.id.desc())
            .limit(10)
            .all()
        )
        messages_db.reverse()

        # Retrieve relevant long-term memories for this user based on the current message context
        relevant_memories = retrieve_relevant_memories(user_id, req.message)

        # Format system instructions including retrieved memories
        system_content = "You are a supportive mental health companion chatbot."
        if relevant_memories:
            system_content += (
                "\n\nHere is some relevant long-term context about the user:\n"
                + "\n".join(f"- {m}" for m in relevant_memories) + "\n"
                "Use this context when relevant to make your response more personalized and empathetic."
            )

        formatted_messages = [{"role": "system", "content": system_content}]
        formatted_messages.extend([
            {"role": msg.role, "content": msg.content}
            for msg in messages_db
        ])

        # Call the LLM with the messages history and system context
        reply = await groq_service.chat(formatted_messages)

        # Store the assistant's reply in the database
        assistant_message = Message(
            conversation_id=req.chat_id,
            role="assistant",
            content=reply
        )
        db.add(assistant_message)
        db.commit()

        # Enqueue the memory extraction job to run asynchronously in the background
        background_tasks.add_task(extract_and_store_memories, user_id, req.message, reply)

        return reply
    finally:
        db.close()
