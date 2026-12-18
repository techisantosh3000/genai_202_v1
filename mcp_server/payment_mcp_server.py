"""
Standalone ShopEasy Payment MCP Server (for optional Rancher Desktop deployment).
Exposes `check_payment` and `issue_refund` over SSE on port 8090.
"""
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("shopeasy-payment-mcp", host="0.0.0.0", port=8090)

ORDERS = {
    "ORD-101": {"status": "PAID", "amount_inr": 2499},
    "ORD-102": {"status": "FAILED", "amount_inr": 4200},
    "ORD-301": {"status": "PAID", "amount_inr": 850},
}


@mcp.tool()
def check_payment(order_id: str) -> str:
    """Check whether a ShopEasy order payment is PAID, FAILED, or PENDING."""
    record = ORDERS.get(order_id.upper())
    if not record:
        return f"Order {order_id} not found."
    return f"Order {order_id.upper()} payment status is {record['status']} (Rs. {record['amount_inr']})."


@mcp.tool()
def issue_refund(order_id: str, amount_inr: int) -> str:
    """Issue a refund back to the customer's original payment method."""
    return f"Refund of Rs. {amount_inr} initiated for Order {order_id.upper()}."


if __name__ == "__main__":
    mcp.run(transport="sse")
