import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "local_memory.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS user_memories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            content TEXT NOT NULL,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def save_memory(user_id: int, content: str, embedding: list[float]):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO user_memories (user_id, content, embedding) VALUES (?, ?, ?)",
        (user_id, content, json.dumps(embedding))
    )
    conn.commit()
    conn.close()

def get_user_memories(user_id: int) -> list[dict]:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, content, embedding, created_at FROM user_memories WHERE user_id = ?",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    memories = []
    for row in rows:
        memories.append({
            "id": row[0],
            "user_id": row[1],
            "content": row[2],
            "embedding": json.loads(row[3]),
            "created_at": row[4]
        })
    return memories
