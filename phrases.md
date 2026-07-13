# Mental Health Companion Chatbot – Development Roadmap

---

# Phase 1 – Build a Simple Chatbot

## Goal

```
User
   ↓
Groq API
   ↓
Answer
```

Nothing else.

### Learn

- Groq API
- Chat Completion
- Streaming Responses
- System Prompts

### Folder Structure

```text
backend/
│── app.py
└── groq_service.py
```

At this stage, you're simply making requests to the LLM and returning its responses.

---

# Phase 2 – Create the Chat Pipeline

Instead of calling Groq directly, introduce a service layer.

```
API
 ↓
Chat Service
 ↓
Groq Service
 ↓
Groq API
```

## Why?

This abstraction makes it easy to add future features such as:

- Memory
- RAG
- Emotion Detection
- Safety Layer

without changing your API endpoints.

### Folder Structure

```text
backend/
│
├── api/
│
├── services/
│   ├── chat_service.py
│   └── groq_service.py
│
└── models/
```

---

# Phase 3 – Add Conversation Memory

The chatbot should remember the current conversation.

Store conversations inside PostgreSQL.

## Database Schema

### Conversations

| Column     | Type      |
| ---------- | --------- |
| id         | UUID      |
| user_id    | UUID      |
| created_at | Timestamp |

### Messages

| Column          | Type             |
| --------------- | ---------------- |
| id              | UUID             |
| conversation_id | UUID             |
| role            | User / Assistant |
| content         | Text             |
| timestamp       | Timestamp        |

## Chat Flow

Before every LLM request:

```
Fetch Last 20 Messages
        ↓
Append to Prompt
        ↓
Call Groq
```

Now the chatbot remembers the ongoing conversation.

---

# Phase 4 – Long-Term Memory

Not every message should be remembered.

Only meaningful facts.

## Example

**User**

> I lost my mother last year.

Extract:

```json
{
  "type": "life_event",
  "importance": "high",
  "content": "User lost mother."
}
```

Store inside a `Memories` table.

### Memories

| Column     | Type                |
| ---------- | ------------------- |
| id         | UUID                |
| user_id    | UUID                |
| memory     | Text                |
| importance | High / Medium / Low |
| embedding  | Vector              |

Later...

User:

> Today was difficult.

Retrieve:

```
User lost mother.
```

The chatbot can now respond with empathy and context.

---

# Phase 5 – Emotion Detection

Before calling the LLM:

```
User Message
      ↓
Emotion Detector
      ↓
Sad
```

Store the detected emotion.

### Mood History

| Date | Emotion | Confidence |
| ---- | ------- | ---------- |

Prompt Example:

```text
Current Emotion:
Sad

Respond gently and supportively.
```

Over time, this enables mood tracking and visualization.

---

# Phase 6 – Build the Knowledge Base (RAG)

This is where the chatbot becomes much more reliable.

Collect trusted mental health resources such as:

- CBT
- Mindfulness
- Grounding Exercises
- Stress Management
- Sleep Hygiene
- Journaling Prompts
- Anxiety Management

Split documents into chunks.

Generate embeddings.

Store them inside a vector database.

## Pipeline

```
User
   ↓
Embedding
   ↓
Vector Search
   ↓
Top 5 Chunks
   ↓
LLM
```

The chatbot now answers using trusted knowledge rather than relying only on the model's internal training.

---

# Phase 7 – Vector Database

Use PostgreSQL with **pgvector**.

Store:

- Embedding
- Chunk
- Source
- Title

Pipeline:

```
Embedding
      ↓
Similarity Search
      ↓
Breathing Exercise
      ↓
Pass to GPT
```

---

# Phase 8 – Memory Retrieval

For every incoming message:

```
User Message
      ↓
Generate Embedding
      ↓
Search Memories
      ↓
Top 3 Memories
      ↓
Prompt
```

Example Retrieved Memories:

- User has anxiety before exams.
- User enjoys drawing.

Now the chatbot stays consistent across multiple conversations.

---

# Phase 9 – Prompt Builder

Instead of simply sending:

```
User:
I'm stressed.
```

Build a structured prompt.

```
System Prompt
        ↓
Conversation History
        ↓
Current Emotion
        ↓
Relevant Memories
        ↓
Relevant CBT Documents
        ↓
Current User Message
```

Everything is combined into one final request to the LLM.

---

# Phase 10 – Safety Layer

Never rely solely on the LLM.

Create a dedicated safety detector.

Detect:

- Suicide
- Self Harm
- Violence
- Abuse
- Medical Emergency

Pipeline:

```
User Message
      ↓
Safety Detector
      ↓
Normal Chat? ─────── Yes ─────► LLM
      │
      No
      ↓
Crisis Flow
      ↓
Emergency Resources
      ↓
Trusted Contact
      ↓
Professional Help
```

This is essential for any mental health application.

---

# Phase 11 – Memory Extraction

After generating a response:

Run a second LLM call.

Prompt:

> Extract important memories from this conversation.

Return JSON only.

Example:

```json
{
  "should_store": true,
  "importance": "high",
  "memory": "User recently changed jobs."
}
```

If `should_store` is true, save it automatically.

---

# Phase 12 – Mood Analytics

After weeks of usage:

```
July

🙂 🙂 😐 😔 😔 🙂 🙂
```

Generate trends.

Example:

> Your mood has gradually improved over the past three weeks.

Possible analytics:

- Weekly mood trend
- Monthly summary
- Most common emotions
- Emotional stability score

---

# Phase 13 – Journaling

Allow users to write daily journals.

Pipeline:

```
Daily Journal
      ↓
Embedding
      ↓
Store
      ↓
Retrieve Later
```

Now GPT can generate summaries like:

> During the past month you've consistently been worried about work deadlines, but you've also mentioned feeling more confident after exercising regularly.

---

# Phase 14 – LangGraph Workflow

Instead of a single function:

```
Chat()
   ↓
Response
```

Create an agentic workflow.

```
Start
   ↓
Safety Node
   ↓
Emotion Node
   ↓
Memory Retrieval Node
   ↓
RAG Node
   ↓
Prompt Builder Node
   ↓
Groq LLM
   ↓
Response Validator
   ↓
Memory Extraction & Save
   ↓
End
```

Each node has one responsibility, making the application easier to maintain, test, and extend.

---

# Final Architecture

```text
                    User
                      │
                      ▼
                 API Endpoint
                      │
                      ▼
                Chat Service
                      │
        ┌─────────────┼─────────────┐
        ▼             ▼             ▼
 Safety Layer   Emotion Detector  Memory Retrieval
        │             │             │
        └─────────────┼─────────────┘
                      ▼
                 RAG Retrieval
                      │
                      ▼
                Prompt Builder
                      │
                      ▼
                  Groq LLM
                      │
                      ▼
             Response Validator
                      │
                      ▼
             Memory Extraction
                      │
                      ▼
                 PostgreSQL
              + pgvector Storage
                      │
                      ▼
                  Final Response
                      │
                      ▼
                     User
```

---

# Technologies Used

| Component      | Technology                       |
| -------------- | -------------------------------- |
| Backend        | FastAPI                          |
| LLM            | Groq API (Llama/Qwen/Gemma)      |
| Database       | PostgreSQL                       |
| Vector Search  | pgvector                         |
| ORM            | SQLAlchemy                       |
| Embeddings     | Sentence Transformers / BAAI BGE |
| Workflow       | LangGraph                        |
| Memory         | PostgreSQL                       |
| Authentication | JWT                              |
| Deployment     | Docker                           |
