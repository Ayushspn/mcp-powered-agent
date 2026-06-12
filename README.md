# MCP-Powered Agent 🤖

**Agent (Mind) + MCP Tools (Hands) = Live Stock Analysis**

## Concept
- Agent = AI Mind (reasoning + planning)
- MCP Tools = Hands (live data fetching)
- Together = Autonomous stock analyst

## Tools (Hands)
- `get_stock_price()` → yfinance live prices
- `get_technical_analysis()` → RSI, Stage, MA
- `get_stock_news()` → gnews real headlines
- `screen_stocks()` → Nifty filter

## Tech Stack
- LangGraph + ChatOllama (llama3.2)
- yfinance + gnews
- FastAPI + React

## Run
```bash
# Backend
cd backend
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## Architecture
```
User Query → Agent (MIND) → MCP Tools (HANDS) → Analysis
```