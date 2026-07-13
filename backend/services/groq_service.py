import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


MODEL = os.getenv("LLM_MODEL")

async def chat(messages: list):

    response = client.chat.completions.create(

        model=MODEL,

        messages=messages

    )

    return response.choices[0].message.content


