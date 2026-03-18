"""
customer_handler.py — Core automation logic for eBay customer interactions.

Responsibilities:
1. Auto-reply to incoming buyer questions using keyword-based routing.
2. Send order-confirmation messages when new orders are detected.
3. Send shipping-notification messages when tracking is uploaded.
4. Send delivery follow-up messages a configurable number of days post-delivery.
5. Send feedback-request messages after the follow-up window.
"""

import logging
from datetime import datetime, timedelta, timezone
from typing import Any

from src import ebay_client as api
from src.config import (
    DELIVERY_FOLLOWUP_DELAY_DAYS,
    FEEDBACK_REQUEST_DELAY_DAYS,
    SELLER_NAME,
)
from src.message_templates import (
    DELIVERY_FOLLOWUP,
    FEEDBACK_REQUEST,
    ORDER_CONFIRMATION,
    QUESTION_AUTO_REPLY,
    RETURN_ACKNOWLEDGMENT,
    SHIPPING_NOTIFICATION,
    render_template,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _parse_date(date_str: str) -> datetime:
    """Parse an eBay ISO-8601 date string into a timezone-aware datetime."""
    return datetime.fromisoformat(date_str.replace("Z", "+00:00"))


def _days_ago(dt: datetime) -> int:
    """Return how many whole days ago *dt* occurred."""
    delta = datetime.now(timezone.utc) - dt
    return delta.days


def _extract_buyer_name(order: dict) -> str:
    """Pull the buyer's first name (or username) from an order dict."""
    buyer = order.get("buyer", {})
    username = buyer.get("username", "Valued Customer")
    return username


def _extract_item_title(order: dict) -> str:
    """Return the title of the first line item in an order."""
    line_items = order.get("lineItems", [])
    if line_items:
        return line_items[0].get("title", "your item")
    return "your item"


# ---------------------------------------------------------------------------
# Auto-reply to buyer questions
# ---------------------------------------------------------------------------

KEYWORD_ROUTES: dict[str, str] = {
    "return": RETURN_ACKNOWLEDGMENT,
    "refund": RETURN_ACKNOWLEDGMENT,
}


def handle_buyer_messages() -> int:
    """
    Fetch open buyer inquiries and send an auto-reply if the message contains
    known keywords.  Returns the number of replies sent.
    """
    logger.info("Checking for new buyer messages…")
    inquiries = api.get_buyer_messages()
    replies_sent = 0

    for inquiry in inquiries:
        inquiry_id: str = inquiry.get("inquiryId", "")
        messages: list[dict] = inquiry.get("messages", [])
        if not messages:
            continue

        latest_message: str = messages[-1].get("message", "").lower()
        buyer_name: str = inquiry.get("buyerLoginName", "Valued Customer")
        order_id: str = inquiry.get("orderId", "N/A")

        # Choose template based on message content
        template = QUESTION_AUTO_REPLY
        for keyword, kw_template in KEYWORD_ROUTES.items():
            if keyword in latest_message:
                template = kw_template
                break

        body = render_template(
            template,
            buyer_name=buyer_name,
            item_title=inquiry.get("itemTitle", "your item"),
            order_id=order_id,
            return_case_id=inquiry_id,
            seller_name=SELLER_NAME,
        )

        try:
            api.reply_to_message(inquiry_id, body)
            logger.info("Replied to inquiry %s for buyer %s", inquiry_id, buyer_name)
            replies_sent += 1
        except Exception as exc:
            logger.error("Failed to reply to inquiry %s: %s", inquiry_id, exc)

    return replies_sent


# ---------------------------------------------------------------------------
# Order lifecycle messages
# ---------------------------------------------------------------------------

def send_order_confirmations(orders: list[dict]) -> int:
    """Send order-confirmation messages for recently placed orders."""
    sent = 0
    for order in orders:
        order_id: str = order.get("orderId", "")
        created_str: str = order.get("creationDate", "")
        if not created_str:
            continue

        created_at = _parse_date(created_str)
        # Only send confirmation for orders placed within the last hour
        if _days_ago(created_at) > 0:
            continue

        buyer_name = _extract_buyer_name(order)
        item_title = _extract_item_title(order)
        estimated_ship_date = (
            datetime.now(timezone.utc) + timedelta(days=2)
        ).strftime("%B %d, %Y")

        body = render_template(
            ORDER_CONFIRMATION,
            buyer_name=buyer_name,
            item_title=item_title,
            order_id=order_id,
            estimated_shipping_date=estimated_ship_date,
            seller_name=SELLER_NAME,
        )

        try:
            api.send_message_to_buyer(order_id, body)
            logger.info("Sent order confirmation for order %s", order_id)
            sent += 1
        except Exception as exc:
            logger.error("Failed to send confirmation for order %s: %s", order_id, exc)

    return sent


def send_shipping_notifications(orders: list[dict]) -> int:
    """Send shipping-notification messages when tracking info is available."""
    sent = 0
    for order in orders:
        order_id: str = order.get("orderId", "")
        fulfillment_hrefs: list[dict] = order.get("fulfillmentHrefs", [])
        if not fulfillment_hrefs:
            continue

        # Check if order was already shipped but message not yet sent
        # (In a real system, track sent messages in a local DB or file)
        shipments: list[dict] = order.get("fulfillmentStartInstructions", [])
        for shipment in shipments:
            tracking_number = shipment.get("shippingStep", {}).get("shipTo", {}).get(
                "contactAddress", {}
            ).get("trackingNumber", "")
            if not tracking_number:
                continue

            buyer_name = _extract_buyer_name(order)
            item_title = _extract_item_title(order)
            carrier = shipment.get("shippingStep", {}).get("shippingCarrierCode", "USPS")
            ship_date = datetime.now(timezone.utc).strftime("%B %d, %Y")
            estimated_delivery = (
                datetime.now(timezone.utc) + timedelta(days=5)
            ).strftime("%B %d, %Y")

            body = render_template(
                SHIPPING_NOTIFICATION,
                buyer_name=buyer_name,
                item_title=item_title,
                tracking_number=tracking_number,
                carrier=carrier,
                ship_date=ship_date,
                estimated_delivery_date=estimated_delivery,
                tracking_url=f"https://tools.usps.com/go/TrackConfirmAction?tLabels={tracking_number}",
                seller_name=SELLER_NAME,
            )

            try:
                api.send_message_to_buyer(order_id, body)
                logger.info("Sent shipping notification for order %s", order_id)
                sent += 1
            except Exception as exc:
                logger.error(
                    "Failed to send shipping notification for order %s: %s", order_id, exc
                )

    return sent


def send_delivery_followups(orders: list[dict]) -> int:
    """Send delivery follow-up messages the configured number of days after shipping."""
    sent = 0
    for order in orders:
        order_id: str = order.get("orderId", "")
        last_modified_str: str = order.get("lastModifiedDate", "")
        if not last_modified_str:
            continue

        last_modified = _parse_date(last_modified_str)
        days_since = _days_ago(last_modified)

        if days_since != DELIVERY_FOLLOWUP_DELAY_DAYS:
            continue

        buyer_name = _extract_buyer_name(order)
        item_title = _extract_item_title(order)

        body = render_template(
            DELIVERY_FOLLOWUP,
            buyer_name=buyer_name,
            item_title=item_title,
            seller_name=SELLER_NAME,
        )

        try:
            api.send_message_to_buyer(order_id, body)
            logger.info("Sent delivery follow-up for order %s", order_id)
            sent += 1
        except Exception as exc:
            logger.error(
                "Failed to send delivery follow-up for order %s: %s", order_id, exc
            )

    return sent


def send_feedback_requests(orders: list[dict]) -> int:
    """Send feedback-request messages the configured number of days after delivery."""
    sent = 0
    for order in orders:
        order_id: str = order.get("orderId", "")
        last_modified_str: str = order.get("lastModifiedDate", "")
        if not last_modified_str:
            continue

        last_modified = _parse_date(last_modified_str)
        days_since = _days_ago(last_modified)

        if days_since != DELIVERY_FOLLOWUP_DELAY_DAYS + FEEDBACK_REQUEST_DELAY_DAYS:
            continue

        buyer_name = _extract_buyer_name(order)
        item_title = _extract_item_title(order)

        body = render_template(
            FEEDBACK_REQUEST,
            buyer_name=buyer_name,
            item_title=item_title,
            seller_name=SELLER_NAME,
        )

        try:
            api.send_message_to_buyer(order_id, body)
            logger.info("Sent feedback request for order %s", order_id)
            sent += 1
        except Exception as exc:
            logger.error(
                "Failed to send feedback request for order %s: %s", order_id, exc
            )

    return sent


# ---------------------------------------------------------------------------
# Main orchestrator
# ---------------------------------------------------------------------------

def run_all(orders: list[dict] | None = None) -> dict[str, Any]:
    """
    Run all customer interaction automations.

    If *orders* is provided (e.g., in tests), it is used instead of making
    a live API call.  Returns a summary dict with counts of messages sent.
    """
    if orders is None:
        orders = api.get_recent_orders(days=30)

    summary = {
        "auto_replies": handle_buyer_messages(),
        "order_confirmations": send_order_confirmations(orders),
        "shipping_notifications": send_shipping_notifications(orders),
        "delivery_followups": send_delivery_followups(orders),
        "feedback_requests": send_feedback_requests(orders),
    }
    logger.info("Run complete: %s", summary)
    return summary
