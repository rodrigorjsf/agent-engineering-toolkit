import httpx


def fetch_orders(base_url: str) -> list[dict]:
    return httpx.get(f"{base_url}/orders").json()


def total_revenue(orders: list[dict]) -> int:
    return sum(order["total"] for order in orders)
