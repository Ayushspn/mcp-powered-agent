"""
agent.py
========
MCP-Powered Agent — The MIND

LangGraph + ChatOllama (llama3.2)
MCP tools se live data fetch karta hai
Reason karta hai → final analysis deta hai
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from mcp_tools import all_tools


# LLM Setup
llm = ChatOllama(
    model      = "llama3.2",
    temperature= 0.1,
)

# System Prompt — Agent ka role define karo
SYSTEM_PROMPT = """You are an expert NSE India stock analyst.
You have access to live market tools.

Your analysis approach:
1. Fetch technical data first (Stage, RSI, MA)
2. Check latest news for sentiment
3. Combine both for recommendation

Always provide:
  - Stage analysis verdict
  - RSI interpretation
  - News sentiment
  - Clear action: BUY / WATCH / AVOID
  - Entry price, Stop Loss, Target (if BUY/WATCH)

Keep analysis concise and actionable.
Use Rs. for prices (Indian Rupees).
"""


# LangGraph Agent banao
agent = create_react_agent(
    model = llm,
    tools = all_tools,
)


def analyze(query: str) -> dict:
    """
    User query lo → Agent run karo → Result return karo.
    """
    print(f"\nAnalyzing: {query}")

    # Messages banao
    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=query)
    ]

    # Agent invoke karo
    result = agent.invoke({"messages": messages})

    # Final answer nikalo
    final_message = result["messages"][-1]
    answer        = final_message.content

    # Tool calls track karo
    tool_calls = []
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_calls.append(tc["name"])

    return {
        "query"     : query,
        "answer"    : answer,
        "tools_used": tool_calls,
        "steps"     : len(result["messages"])
    }


if __name__ == "__main__":
    # Test karo
    queries = [
        "RELIANCE ka technical analysis karo",
        "TCS aur INFY mein se better kaunsa hai?",
        "HDFCBANK, SBIN, AXISBANK screen karo",
    ]

    for query in queries:
        print(f"\n{'='*50}")
        result = analyze(query)
        print(f"Query     : {result['query']}")
        print(f"Tools used: {result['tools_used']}")
        print(f"Steps     : {result['steps']}")
        print(f"\nAnswer:\n{result['answer']}")