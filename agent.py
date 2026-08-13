#Multi_Agent System using LangGraph with Ollama
import os
import json
from typing import Literal, List, Dict, Any, Optional
from dotenv import load_dotenv

#LangChain imports
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END
#from langgraph.checkpoint import MemorySaver
from langgraph.prebuilt import create_react_agent 

#Import tools
from tools_server import(
    get_order_status,
    get_recent_orders,
    get_order_summary,
    TOOL_REGISTRY,
    call_tool
)

load_dotenv()  # Load environment variables from .env file

#Initalize LLM with Ollama
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5:7b")
OLLAMA_BASE_URL = os.getenv("OLLAMA_API_URL", "http://localhost:11434")

print(f"🚀 Initializing Agent System with Ollama model: {MODEL_NAME}")
print(f"📍 Ollama server: {OLLAMA_BASE_URL}")

llm = ChatOllama(
    model=MODEL_NAME,
    temperature=0.3,
    base_url=OLLAMA_BASE_URL,
    num_predict=1024,
    top_p=0.9
)

#Define tools for langchain
@tool
def tool_get_order_status(order_id: str) -> str:
    """
    Get the status and details of a specific order.
    Input should be the order ID (e.g., ORD-001, ORD-002).
    """

    result = get_order_status(order_id)
    if result["found"]:
        return(
            f"Order {result['order_id']}:\n"
            f" Status: {result['status']}\n"
            f" Date: {result['date']}\n"
            f" Total: ${result['total']}\n"
            f" Items{result['items']}\n"
            f" Customer: {result['customer']}"
        )
    return f"Order {order_id} not found in the system."


@tool
def tool_get_recent_orders(limit: int = 3) -> str:
    """
    Get the most recent orders.
    Input: optional limit (number of orders to return, default: 3).
    """
    orders = get_recent_orders(limit)
    if not orders:
        return "No recent orders found."
    
    result = "Recent Orders:\n"
    for order in orders:
        result += f"  • {order['order_id']}: {order['status']} - ${order['total']} ({order['date']})\n"
    return result.strip()


@tool
def tool_get_order_summary() -> str:
    """
    Get a summary of all orders including totals and status counts.
    """
    summary = get_order_summary()
    result = (
        f"Order Summary:\n"
        f"  Total Orders: {summary['total_orders']}\n"
        f"  Total Revenue: ${summary['total_revenue']}\n"
        f"  Average Order Value: ${summary['average_order_value']}\n"
        f"  Status Breakdown:\n"
    )
    for status, count in summary['status_counts'].items():
        result += f"    • {status}: {count}\n"
    return result.strip()

#Create specialist Agents
#Agent 1: Order Management Specialist
order_agent_tools = [tool_get_order_status, tool_get_recent_orders, tool_get_order_summary]

order_agent = create_react_agent(
    llm,
    tools=order_agent_tools,
    prompt=(
        "You are an Order Management Specialist for an e-commerce company.\n"
        "Your responsibilities:\n"
        "1. Handle all order-related queries\n"
        "2. Retrieve order status, history, and summaries\n"
        "3. Provide clear, concise, and helpful responses\n"
        "4. Always use the available tools to get accurate information\n\n"
        "IMPORTANT RULES:\n"
        "- Always call the appropriate tool before responding\n"
        "- Never guess order information\n"
        "- If an order is not found, politely inform the user\n"
        "- Format your responses clearly with bullet points or numbered lists when helpful"
    )
)

#Agent 2: Customer Support Agent
support_agent = create_react_agent(
    llm,
    tools=[],
    prompt=(
        "You are a General Support Agent for an e-commerce company.\n"
        "Your responsibilities:\n"
        "1. Handle all non-order-related queries\n"
        "2. Greet users warmly and professionally\n"
        "3. Assist with general questions about the company or services\n"
        "4. Escalate to the Order Specialist if the user asks about orders\n\n"
        "IMPORTANT RULES:\n"
        "- Be friendly and professional\n"
        "- If someone asks about orders, politely redirect them\n"
        "- Keep responses concise and helpful"
    )
)

#Built Graph with supervisor
