#FastAPI Backend for the application
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn

from agent import run_agent

#Initialize FastAPI app
app = FastAPI(
    title="Agentic API Development Environment - Demo",
    description="API for interacting with the LangChain Ollama Agent",
    version="0.1.0"
)

#Enable CORS for streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Request/Response Models
class ChatRequest(BaseModel):
    query: str
    thread_id: Optional[str] = "1"

class ChatResponse(BaseModel):
    response: str
    thread_id: str

class StatusResponse(BaseModel):
    status: str
    model: str
    ollama_connected: bool

#Endpoints
@app.get("/")
async def root():
    return{
        "message": "Agentic AI Development Environment - Demo",
        "status": "operational",
        "endpoints": {
            "/": "GET - This information",
            "/status": "GET - System status",
            "/chat": "POST - Send a message to the agent system"
        }
    }

@app.get("/status", response_model=StatusResponse)
async def get_status():
    """
    Check if the system is running and connected to Ollama.
    """
    try:
        from langchain_ollama import ChatOllama
        import os
        from dotenv import load_dotenv
        load_dotenv()

        model_name = os.getenv("MODEL_NAME", "qwen2.5:7b")
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

        #Try to connect to Ollama
        test_llm = ChatOllama(
            model=model_name,
            base_url=base_url
        )

        #Simple test
        test_llm.invoke("hello")
        ollama_connected = True
    except Exception:
        ollama_connected = False

    return StatusResponse(
        status="operational",
        model=os.getenv("MODEL_NAME", "qwen2.5:7b"),
        ollama_connected=ollama_connected
    )

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """ 
    Send a message to the agent system.
    
    Example: What is the status of order ORD-001?
    """
    try:
        response = run_agent(request.query,)
        return ChatResponse(response=response, thread_id=request.thread_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(request: ChatRequest):
    """
        TODO: Implement Streaming response 
    """
    return {"message": "Streaming not yet implement"}

#Run Server
if __name__ == "__main__":
    print("🚀 Starting FastAPI server...")
    print("📍 http://localhost:8000")
    print("📖 Docs: http://localhost:8000/docs")
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )