"""
main.py
=======
MCP-Powered Agent — FastAPI Server

Endpoints:
  POST /chat    → agent analyze karo
  GET  /health  → server status
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from agent import analyze

app = FastAPI(title="MCP-Powered Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",
                   "http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query: str


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model" : "llama3.2",
        "tools" : [
            "get_stock_price",
            "get_technical_analysis",
            "get_stock_news",
            "screen_stocks"
        ]
    }


@app.post("/chat")
def chat(req: ChatRequest):
    """Agent se analysis lo."""
    result = analyze(req.query)
    return result