from langchain.tools import tool

# Pretend order database
ORDERS = {
    "A1001": {"email": "riya@example.com", "item": "Wireless Earbuds", "amount": 3499.0, "status": "delivered", "delivered_days_ago": 5},
    "A1002": {"email": "karan@example.com", "item": "Laptop Stand", "amount": 1299.0, "status": "delivered", "delivered_days_ago": 50},
    "A1003": {"email": "meera@example.com", "item": "Gaming Monitor", "amount": 18999.0, "status": "delivered", "delivered_days_ago": 3},
}


def execute_tool(name: str, args: dict) -> dict:
    """The actual logic behind each tool (plain Python, no LangChain)."""
    if name == "lookup_order":
        order = ORDERS.get(args["order_id"])
        if not order or order["email"].lower() != args["email"].lower():
            return {"error": "Order not found or email does not match."}
        return {"order_id": args["order_id"], **order}

    if name == "issue_refund":
        if args["order_id"] not in ORDERS:
            return {"error": "Order not found."}
        return {"success": True, "refunded": args["amount"], "order_id": args["order_id"]}

    if name == "escalate_to_human":
        return {"success": True, "ticket": "T-1001", "reason": args["reason"]}

    return {"error": f"Unknown tool {name}"}


# LangChain wrappers: the docstrings are what the model reads to decide when to use each tool
@tool
def lookup_order(order_id: str, email: str) -> dict:
    """Look up an order. Requires the order ID and the email on the order."""
    return execute_tool("lookup_order", {"order_id": order_id, "email": email})


@tool
def issue_refund(order_id: str, amount: float) -> dict:
    """Issue a refund for an order."""
    return execute_tool("issue_refund", {"order_id": order_id, "amount": amount})


@tool
def escalate_to_human(reason: str) -> dict:
    """Escalate the case to a human agent."""
    return execute_tool("escalate_to_human", {"reason": reason})


TOOLS = [lookup_order, issue_refund, escalate_to_human]
