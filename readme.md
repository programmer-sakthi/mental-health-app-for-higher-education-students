# 🧠 Mental Health Companion Chatbot

A context-aware mental health companion chatbot built for higher education students. Powered by **Groq LLMs** with **conversation history** and **long-term vector memory**, it delivers empathetic, personalized responses that improve over time.

---

## ✨ Features

- **LLM-Powered Chat** — Uses Groq API for fast, high-quality responses via models like Llama, Qwen, or Gemma.
- **Conversation History** — Stores messages in PostgreSQL and injects the last 10 messages into every prompt for coherent, multi-turn conversations.
- **Long-Term Memory** — Automatically extracts important user facts (name, goals, triggers, coping strategies, etc.) after each exchange and stores them as vector embeddings in a local SQLite database.
- **Semantic Memory Retrieval** — Uses `sentence-transformers` (`all-MiniLM-L6-v2`) to embed memories and retrieves the most relevant ones via cosine similarity for every new message.
- **Profile Memory Pinning** — Critical identity facts (name, pronouns, preferred language) are always included in the prompt, regardless of similarity score.
- **Background Processing** — Memory extraction runs asynchronously via FastAPI `BackgroundTasks`, so it never slows down the chat response.

---

## 🏗️ Architecture

```
User
  ↓
FastAPI  (/chat)
  ↓
Chat Service
  ├── Fetch conversation history (PostgreSQL)
  ├── Retrieve relevant long-term memories (SQLite + Embeddings)
  ├── Build prompt (system + memories + history)
  └── Call Groq LLM
  ↓
Response → User
  ↓ (background)
Memory Extraction → Embed & Store new facts
```

---

## 📁 Project Structure

```
mental-health-chatbot/
├── backend/
│   ├── api/
│   │   └── app.py                  # FastAPI app & /chat endpoint
│   ├── services/
│   │   ├── chat_service.py         # Core chat pipeline & orchestration
│   │   ├── groq_service.py         # Groq API client wrapper
│   │   ├── memory_service.py       # Memory extraction & semantic retrieval
│   │   └── embedding_service.py    # Sentence-transformer embedding generation
│   ├── database/
│   │   ├── database.py             # SQLAlchemy engine & session config
│   │   ├── init_db.py              # Database table creation script
│   │   ├── local_memory.py         # SQLite-based vector memory store
│   │   └── models/
│   │       ├── conversation.py     # Conversation model
│   │       └── message.py          # Message model
│   ├── schemas/
│   │   └── chat.py                 # Pydantic request schema
│   ├── requirements.txt
│   ├── .env.example
│   └── .gitignore
├── commands.txt                    # Quick-reference dev commands
├── phrases.md                      # Development roadmap & architecture plan
└── readme.md
```

---

## 🛠️ Tech Stack

| Component        | Technology                              |
| ---------------- | --------------------------------------- |
| Backend          | FastAPI + Uvicorn                       |
| LLM Provider     | Groq API (Llama / Qwen / Gemma)        |
| Database         | PostgreSQL (via Neon)                   |
| ORM              | SQLAlchemy                              |
| Long-Term Memory | SQLite + sentence-transformers vectors  |
| Embeddings       | `all-MiniLM-L6-v2` (SentenceTransformer) |
| Validation       | Pydantic                                |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL database (or a [Neon](https://neon.tech) serverless instance)
- [Groq API key](https://console.groq.com)

### 1. Clone the repository

```bash
git clone https://github.com/programmer-sakthi/mental-health-app-for-higher-education-students.git
cd mental-health-app-for-higher-education-students
```

### 2. Create and activate a virtual environment

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file and fill in your credentials:

```bash
cp .env.example .env
```

```env
GROQ_API_KEY=your_groq_api_key
LLM_MODEL=llama-3.3-70b-versatile
DATABASE_URL=postgresql://user:password@host/dbname
```

### 5. Initialize the database

```bash
python -m database.init_db
```

### 6. Run the server

```bash
uvicorn api.app:app --reload
```

The API will be available at `http://localhost:8000`. Interactive docs at `http://localhost:8000/docs`.

---

## 📡 API Reference

### `POST /chat`

Send a message and receive an AI-generated response.

**Request Body:**

```json
{
  "user_id": 1,
  "chat_id": "conv-abc-123",
  "message": "I've been feeling really anxious about my exams."
}
```

**Response:**

```json
{
  "reply": "I hear you — exam anxiety is incredibly common among students..."
}
```

---

## 🧠 How Memory Works

1. **After every chat exchange**, a background task sends the user message + assistant reply to the LLM with a structured extraction prompt.
2. The LLM identifies long-term facts across 10 categories: personal info, preferences, goals, interests, routine, mental health triggers, coping strategies, support network, progress, and communication style.
3. Each extracted fact is embedded using `all-MiniLM-L6-v2` and stored in the local SQLite vector database.
4. **Before every new response**, the system retrieves the top 3 most semantically similar memories (above a 0.35 cosine similarity threshold) plus all profile memories, and injects them into the system prompt.

---

## 🗺️ Roadmap

The full development roadmap is documented in [`phrases.md`](phrases.md). Upcoming phases include:

- [ ] Emotion detection & mood tracking
- [ ] RAG with trusted mental health resources (CBT, mindfulness, etc.)
- [ ] Safety layer for crisis detection
- [ ] Journaling support
- [ ] LangGraph agentic workflow
- [ ] Mood analytics & visualization
- [ ] Frontend UI
- [ ] Docker deployment

---

## 📄 License

This project is for educational and research purposes.
