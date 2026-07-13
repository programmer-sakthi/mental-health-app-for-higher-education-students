import os
import json
import re
import math
from dotenv import load_dotenv
from groq import Groq
from database import local_memory
from services.embedding_service import get_embedding

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = os.getenv("LLM_MODEL")

async def extract_and_store_memories(user_id: int, user_msg: str, assistant_reply: str):
    local_memory.init_db()
    
    prompt = f"""
You are an expert AI agent that extracts important long-term facts about a user from their conversation with a chatbot.
Analyze the conversation turn below and extract any new, important, or updated facts about the user.

Categories of interest:
1. Personal Information (Name, nickname, age, occupation, college, etc.)
2. Preferences (Preferred language, response style, pronouns, reminder preferences, etc.)
3. Goals (Reduce anxiety, improve sleep, become more confident, etc.)
4. Interests (Music, sports, books, hobbies, etc.)
5. Routine (Works night shift, studies in the evening, meditates every morning, etc.)
6. Mental Health Triggers (Exams, public speaking, loneliness, workload, etc.)
7. Helpful Coping Strategies (Journaling, breathing exercises, walks, etc.)
8. Support Network (Has supportive parents, close friend, therapist, etc.)
9. Progress (Anxiety has improved, completed CBT exercises, journaling streak, etc.)
10. Communication Style (Prefers brief/detailed, wants direct advice, prefers motivational responses, etc.)

Instructions:
- Extract ONLY facts that fit these categories.
- Do NOT extract transient states (e.g., "User is currently sad" is a short-term state, but "User has exam stress" or "User has general anxiety" is long-term).
- Format each fact as a complete, third-person sentence (e.g., "User's name is Alex." or "User likes playing tennis.").
- Respond ONLY with a valid JSON list of strings (facts). Do not write any other explanation or code.
- If no long-term facts are present, return an empty list: [].

Conversation Turn:
User: {user_msg}
Assistant: {assistant_reply}

JSON Output:
"""
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.0
        )
        content = response.choices[0].message.content.strip()
        
        # Robustly parse JSON (extract anything between the outer brackets)
        match = re.search(r'\[.*\]', content, re.DOTALL)
        if match:
            facts = json.loads(match.group(0))
        else:
            facts = json.loads(content)
            
        if not isinstance(facts, list):
            return
            
        # Get existing memories to prevent duplicates
        existing_memories = local_memory.get_user_memories(user_id)
        existing_contents = {m["content"].lower().strip() for m in existing_memories}
        
        for fact in facts:
            fact = fact.strip()
            if not fact:
                continue
            
            # Simple check for duplication
            if fact.lower().strip() in existing_contents:
                continue
                
            # Store new memory
            embedding = get_embedding(fact)
            local_memory.save_memory(user_id, fact, embedding)
            print(f"[Memory Extracted & Saved] User ID {user_id}: {fact}")
            
    except Exception as e:
        print(f"Error extracting memories: {e}")

def cosine_similarity(v1, v2):
    dot_product = sum(a * b for a, b in zip(v1, v2))
    magnitude1 = math.sqrt(sum(a * a for a in v1))
    magnitude2 = math.sqrt(sum(b * b for b in v2))
    if magnitude1 == 0 or magnitude2 == 0:
        return 0.0
    return dot_product / (magnitude1 * magnitude2)

def is_profile_memory(content: str) -> bool:
    content_lower = content.lower()
    profile_keywords = [
        "name is", 
        "nickname is", 
        "pronouns are", 
        "preferred language is", 
        "preferred nickname is",
        "pronoun is"
    ]
    return any(keyword in content_lower for keyword in profile_keywords)

def retrieve_relevant_memories(user_id: int, query_text: str, top_n: int = 3, threshold: float = 0.35) -> list[str]:
    local_memory.init_db()
    memories = local_memory.get_user_memories(user_id)
    if not memories:
        return []
        
    query_emb = get_embedding(query_text)
    
    profile_memories = []
    other_memories = []
    
    for m in memories:
        if is_profile_memory(m["content"]):
            profile_memories.append(m["content"])
        else:
            sim = cosine_similarity(query_emb, m["embedding"])
            other_memories.append((sim, m["content"]))
            
    # Sort non-profile memories by similarity descending
    other_memories.sort(key=lambda x: x[0], reverse=True)
    
    # Filter by threshold and take top N
    relevant_other = [content for sim, content in other_memories if sim >= threshold]
    
    # Combine profile memories (always included) and relevant other memories
    return profile_memories + relevant_other[:top_n]
