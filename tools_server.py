#MCP-style tool definitions for the agent system.
from typing import Dict, Any, List, Optional
import datetime

#Mock database
MOCK_ORDERS ={
    "ORD-001":{
        "status" : "Shipped",
        "date" : "2026-08-05",
        "total" : 149.99,
        "items" : 3,
        "customer" : "Toni Almeida"
    },
    "ORD-002":{
        "status" : "Processing",
        "date" : "2026-08-08",
        "total" : 299.50,
        "items" : 2,
        "customer" : "Jane Smith"
    },
    "ORD-003": {
        "status": "Delivered",
        "date": "2026-08-01",
        "total": 89.00,
        "items": 1,
        "customer": "Bob Johnson"
    },
    "ORD-004": {
        "status": "Pending Payment",
        "date": "2026-08-09",
        "total": 45.00,
        "items": 1,
        "customer": "Alice Brown"
    },
    "ORD-005": {
        "status": "Shipped",
        "date": "2026-08-10",
        "total": 234.99,
        "items": 4,
        "customer": "Charlie Wilson"
    }
}

#Tool Definition
def get_order_status(order_id: str) -> Dict[str, Any]:
    """
    Retrieve the status and details of a specific order.
    
    Args:
        order_id: The order ID to look up (e.g. ORD-001)
    
    Returns:
        Dictionary with order information
    """
    if order_id in MOCK_ORDERS:
        return{
            "found" : True,
            "order_id": order_id,
            **MOCK_ORDERS[order_id]
        }

    return{
        "found": False,
        "order_id": order_id,
        "status":"Not Found",
        "message": f"Order {order_id} does not exist in the system."
    }

def get_recent_orders(limit: int=3) -> List[Dict[str,Any]]:
    """
    Retrieve the most recent orders.
    
    Args:
        limit: Number of orders to return (default: 3)
    
    Returns:
        List of recent orders sorted by date (newest first)
    """
    sorted_orders = sorted(
        MOCK_ORDERS.items(),
        key=lambda x: x[1]["date"],
        reverse=True
    )
    result= [
        {"order_id": oid, **data}
        for oid, data in sorted_orders[:limit]
    ]
    return result

def get_order_summary() -> Dict[str, Any]:
    """
    Get a summary of all orders.
    
    Returns:
        Dictionary with order statistics
    """
    # Initialize counters - ensure they are dictionaries, NOT tuples
    status_counts: Dict[str, int] = {}
    total_orders: int = len(MOCK_ORDERS)
    total_revenue: float = 0.0
    
    # Process each order
    for order in MOCK_ORDERS.values():
        status = order["status"]
        
        # Count status occurrences
        if status in status_counts:
            status_counts[status] += 1
        else:
            status_counts[status] = 1
        
        # Accumulate revenue
        total_revenue += order["total"]
    
    # Calculate average
    average_value = round(total_revenue / total_orders, 2) if total_orders > 0 else 0.0
    
    return {
        "total_orders": total_orders,
        "status_counts": status_counts,
        "total_revenue": round(total_revenue, 2),
        "average_order_value": average_value
    }

#Total Registry
#This is what the agent  will use to call tools
TOOL_REGISTRY = {
    "get_order_status:" : {
        "function" : get_order_status,
        "description": "Get the status an details of a specific order by order ID",
        "parameters":{
            "type": "object",
            "properties": {
                "order_id":{
                    "type" : "string",
                    "description": "The order ID (e.g ORD-001, ORD-002)"
                }
            },
            "required": ["order_id"]
        }
    },
    "get_recent_orders:" : {
        "function" : get_recent_orders,
        "description": "Get the most recent orders",
        "parameters":{
            "type": "object",
            "properties": {
                "limit":{
                    "type" : "integer",
                    "description": "Number of recent orders to return (default: 3)",
                    "default": 3
                }
            }
        }
    },
    "get_order_summary:" : {
        "function" : get_order_summary,
        "description": "Get a summary of all orders including totals and status counts",
        "parameters":{
            "type": "object", 
            "properties": {
                "limit":{}
            }
        }
    }

}

#Tool Call Function
def call_tool(tool_name: str, **kwargs) -> Any:
    """"
    Execute a tool by name with the given arguments.
    """
    if tool_name not in TOOL_REGISTRY:
        return {"error": f"Unknown tool: {tool_name}"}

    try:
        tool_info = TOOL_REGISTRY[tool_name]
        result = tool_info["function"](**kwargs)
        return result
    except Exception as e:
        return {"error": f"Tool execution failed: {str(e)}"}

#For testing
if __name__ == "__main__":
    print("Testing tools:")
    print("\n1. Get Order Status for ORD-001:")
    print(get_order_status("ORD-001"))

    print("\n2. Get Recent Orders (limit=3):")
    print(get_recent_orders(3))

    print("\n3. Get Order Summary:")
    print(get_order_summary())