import os
import anthropic
from dotenv import load_dotenv

load_dotenv()

async def extract_memory(user_message: str, agent_response: str):
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    prompt = f"""You are a memory extraction system. Review this conversation exchange 
and decide if it contains anything worth remembering long-term about the user.

Worth remembering: goals, skills, projects, preferences, important facts about 
their life, career, or learning journey.

NOT worth remembering: greetings, simple questions, temporary topics.

User said: {user_message}
Assistant responded: {agent_response}

If there is something worth remembering, write it as a single concise sentence 
starting with "User". Example: "User is transitioning into AI engineering and 
has no formal coding background."

If there is nothing worth remembering, respond with exactly: NOTHING"""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=200,
        messages=[{"role": "user", "content": prompt}]
    )

    result = response.content[0].text.strip()
    if result == "NOTHING":
        return None
    return result