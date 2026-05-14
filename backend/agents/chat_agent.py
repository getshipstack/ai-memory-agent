import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

async def run_chat_agent(message: str, memories: list[str], history: list[dict]) -> str:
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    memory_context = ""
    if memories:
        memory_context = "Relevant things I remember about you:\n"
        memory_context += "\n".join(f"- {m}" for m in memories)
        memory_context += "\n\n"

    system_prompt = f"""You are a personal AI assistant with long-term memory. 
You remember things about the user across conversations and use that context 
to give more relevant, personalized responses.

{memory_context}Use the memories above naturally — don't announce that you're 
using them. Just let them inform how you respond. If no memories are relevant, 
respond normally.

Be conversational, direct, and genuinely helpful. You know this person."""

    messages = history + [{"role": "user", "content": message}]

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        system=system_prompt,
        messages=messages
    )

    return response.content[0].text