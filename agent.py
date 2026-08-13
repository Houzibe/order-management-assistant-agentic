#Multi_Agent System using LangGraph with Ollama
import os
import json
from typing import Literal, List, Dict, Any, Optional
from dotenv import load_dotenv

#LangChain imports
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import MessagesState, StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langchain.agents import create_agent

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

order_agent = create_agent(
    llm,
    tools=order_agent_tools,
    system_prompt=(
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
support_agent = create_agent(
    llm,
    tools=[],
    system_prompt=(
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
def supervisor_node(state: MessagesState):
    """
    Supervisor Agent: Routes user queries to the appropriate specialist.
    """
    #Get the last user message
    last_message = state["messages"][-1]
    content = last_message.content.lower() if hasattr(last_message, 'content') else ""

    #Defining routing criteria based on keywords
    order_keywords = [
        "order", "orders", "ord-", "status", "shipped", "delivered",
        "pending", "payment", "refund", "tracking", "delivery",
        "item", "items", "cart", "checkout", "invoice"
    ]
    support_keywords = ["help", "support", "question", "issue", "problem", "inquiry", "contact", "customer service"]

    is_order_query = any(keyword in content for keyword in order_keywords)
    is_support_query = any(keyword in content for keyword in support_keywords)

    #Also check if it's explicitly about orders
    if is_order_query or "order" in content:
        #Route to Order Agent
        return {"next": "order_agent", "message": state["messages"][-1]}
    else:
        #Route to Support Agent
        return {"next": "support_agent", "message": state["messages"][-1]}

#Define the state type
class State(MessagesState):
    next: str

#Build the graph
builder = StateGraph(State)

#Add nodes
builder.add_node("supervisor", supervisor_node)
builder.add_node("order_agent", order_agent)
builder.add_node("support_agent", support_agent)

# Add edges
builder.add_edge("supervisor", "order_agent")
builder.add_edge("supervisor", "support_agent")
builder.add_edge("order_agent", END)
builder.add_edge("support_agent", END)

# Set entry point
builder.set_entry_point("supervisor")

# Compile with memory
memory = MemorySaver()
graph = builder.compile(checkpointer=memory)

#Run function
def run_agent(query: str, thread_id: str = "1") -> str:
    """
    Run the agent system with a user query.
    
    Args:
        query: The user's query string
        thread_id: Thread ID for conversation memory (default: "1")
    
    Returns:
        The agent's response as a string
    """
    config = {"configurable": {"thread_id": thread_id}}
    
    try:
        result = graph.invoke(
            {"messages": [HumanMessage(content=query)]},
            config=config
        )
        
        # Extract the final response
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                return msg.content
        
        return "No response from agent."
    
    except Exception as e:
        return f"Error: {str(e)}"

#Test Function
def test_agent():
    """Run a series of test queries."""
    test_queries = [
        "What is the status of order ORD-001?",
        "Show me my recent orders",
        "Tell me about all orders",
        "Hello, how are you?",
        "What is order ORD-999?",
    ]
    
    print("\n" + "="*60)
    print("🧪 TESTING AGENT SYSTEM WITH OLLAMA")
    print("="*60)
    
    for query in test_queries:
        print(f"\n👤 User: {query}")
        print(f"🤖 Agent: ", end="")
        response = run_agent(query)
        print(response)
        print("-"*40)

if __name__ == "__main__":
    test_agent()
