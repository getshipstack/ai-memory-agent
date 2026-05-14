from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from agents.chat_agent import run_chat_agent
from agents.memory_agent import extract_memory
from memory import store_memory, search_memories
from models import ChatRequest
import os

load_dotenv()

app = FastAPI(title="AI Memory Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:5175"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

conversation_history = []

@app.get("/")
async def root():
    return {"message": "AI Memory Agent is running"}

@app.post("/chat")
async def chat(request: ChatRequest):
    global conversation_history
    memories = await search_memories(request.message)
    response = await run_chat_agent(
        request.message,
        memories,
        conversation_history
    )
    conversation_history.append({"role": "user", "content": request.message})
    conversation_history.append({"role": "assistant", "content": response})
    memory = await extract_memory(request.message, response)
    if memory:
        await store_memory(memory)
    return {
        "response": response,
        "memories_used": memories,
        "memory_stored": memory
    }

@app.get("/memories")
async def get_memories():
    from supabase import create_client
    supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))
    result = supabase.table("memories").select("*").order("created_at", desc=True).execute()
    return {"memories": result.data}

@app.delete("/memories")
async def clear_history():
    global conversation_history
    conversation_history = []
    return {"message": "Conversation history cleared"}
