"""
ebay_client.py — Lightweight wrapper around the eBay REST APIs used by this automation.

Handles OAuth token management and provides helper methods for:
- Fetching buyer messages (Post Order API)
- Replying to messages
- Fetching recent orders (Fulfillment API)
- Sending feedback requests (via messaging)
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

import requests

from src.config import EBAY_BASE_URL, EBAY_USER_TOKEN

logger = logging.getLogger(__name__)

_SESSION = requests.Session()
_SESSION.headers.update(
    {
        "Authorization": f"Bearer {EBAY_USER_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json",
        "X-EBAY-C-MARKETPLACE-ID": "EBAY_US",
    }
)


def _get(endpoint: str, params: dict | None = None) -> dict[str, Any]:
    """Make a GET request to the eBay API and return the JSON response."""
    url = f"{EBAY_BASE_URL}{endpoint}"
    response = _SESSION.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def _post(endpoint: str, payload: dict) -> dict[str, Any]:
    """Make a POST request to the eBay API and return the JSON response."""
    url = f"{EBAY_BASE_URL}{endpoint}"
    response = _SESSION.post(url, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

def get_recent_orders(days: int = 7) -> list[dict]:
    """Return orders created within the last *days* days."""
    since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime(
        "%Y-%m-%dT%H:%M:%S.000Z"
    )
    data = _get(
        "/sell/fulfillment/v1/order",
        params={"filter": f"creationdate:[{since}..]", "limit": 50},
    )
    return data.get("orders", [])


def get_order(order_id: str) -> dict[str, Any]:
    """Return a single order by order ID."""
    return _get(f"/sell/fulfillment/v1/order/{order_id}")


# ---------------------------------------------------------------------------
# Messaging (Post Order API)
# ---------------------------------------------------------------------------

def get_buyer_messages(page_size: int = 20) -> list[dict]:
    """Return recent buyer inquiry threads."""
    data = _get(
        "/post-order/v2/inquiry",
        params={"limit": page_size, "fieldgroups": "INQUIRY_DETAILS"},
    )
    return data.get("inquiries", [])


def reply_to_message(inquiry_id: str, message_body: str) -> dict[str, Any]:
    """Post a reply to an existing buyer inquiry thread."""
    payload = {"message": message_body}
    return _post(f"/post-order/v2/inquiry/{inquiry_id}/send_message", payload)


def send_message_to_buyer(order_id: str, message_body: str) -> dict[str, Any]:
    """Send a proactive message to the buyer of a given order."""
    payload = {
        "orderId": order_id,
        "message": message_body,
    }
    return _post("/post-order/v2/inquiry", payload)
