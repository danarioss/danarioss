"""
test_customer_handler.py — Unit tests for the customer interaction automation logic.

All eBay API calls are mocked so no real credentials are needed.
"""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

from src.customer_handler import (
    _days_ago,
    _extract_buyer_name,
    _extract_item_title,
    _parse_date,
    run_all,
    send_delivery_followups,
    send_feedback_requests,
    send_order_confirmations,
    handle_buyer_messages,
)
from src import config as cfg


def _make_order(days_ago: int = 0, has_tracking: bool = False) -> dict:
    """Build a minimal fake eBay order dict."""
    now = datetime.now(timezone.utc)
    created = (now - timedelta(days=days_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    modified = created
    order = {
        "orderId": "TEST-ORDER-001",
        "creationDate": created,
        "lastModifiedDate": modified,
        "buyer": {"username": "test_buyer"},
        "lineItems": [{"title": "Test Item Title"}],
        "fulfillmentHrefs": [],
        "fulfillmentStartInstructions": [],
    }
    if has_tracking:
        order["fulfillmentStartInstructions"] = [
            {
                "shippingStep": {
                    "shippingCarrierCode": "USPS",
                    "shipTo": {
                        "contactAddress": {"trackingNumber": "123456789"}
                    },
                }
            }
        ]
    return order


class TestHelpers:
    def test_parse_date_utc(self):
        dt = _parse_date("2026-03-18T12:00:00.000Z")
        assert dt.tzinfo is not None
        assert dt.year == 2026

    def test_days_ago_zero(self):
        now = datetime.now(timezone.utc)
        assert _days_ago(now) == 0

    def test_days_ago_three(self):
        three_days_ago = datetime.now(timezone.utc) - timedelta(days=3)
        assert _days_ago(three_days_ago) == 3

    def test_extract_buyer_name(self):
        order = {"buyer": {"username": "john_doe_99"}}
        assert _extract_buyer_name(order) == "john_doe_99"

    def test_extract_buyer_name_fallback(self):
        assert _extract_buyer_name({}) == "Valued Customer"

    def test_extract_item_title(self):
        order = {"lineItems": [{"title": "Cool Vintage Lamp"}]}
        assert _extract_item_title(order) == "Cool Vintage Lamp"

    def test_extract_item_title_empty(self):
        assert _extract_item_title({}) == "your item"


class TestSendOrderConfirmations:
    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_sends_confirmation_for_new_order(self, mock_send):
        mock_send.return_value = {}
        orders = [_make_order(days_ago=0)]
        result = send_order_confirmations(orders)
        assert result == 1
        mock_send.assert_called_once()

    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_skips_old_orders(self, mock_send):
        orders = [_make_order(days_ago=2)]
        result = send_order_confirmations(orders)
        assert result == 0
        mock_send.assert_not_called()

    @patch("src.customer_handler.api.send_message_to_buyer", side_effect=Exception("API error"))
    def test_handles_api_error_gracefully(self, mock_send):
        orders = [_make_order(days_ago=0)]
        result = send_order_confirmations(orders)
        assert result == 0  # Failed, but didn't raise


class TestSendDeliveryFollowups:
    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_sends_followup_on_correct_day(self, mock_send):
        mock_send.return_value = {}
        delay = cfg.DELIVERY_FOLLOWUP_DELAY_DAYS
        orders = [_make_order(days_ago=delay)]
        result = send_delivery_followups(orders)
        assert result == 1
        mock_send.assert_called_once()

    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_skips_if_wrong_day(self, mock_send):
        orders = [_make_order(days_ago=0)]
        result = send_delivery_followups(orders)
        assert result == 0
        mock_send.assert_not_called()


class TestSendFeedbackRequests:
    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_sends_feedback_request_on_correct_day(self, mock_send):
        mock_send.return_value = {}
        delay = cfg.DELIVERY_FOLLOWUP_DELAY_DAYS + cfg.FEEDBACK_REQUEST_DELAY_DAYS
        orders = [_make_order(days_ago=delay)]
        result = send_feedback_requests(orders)
        assert result == 1
        mock_send.assert_called_once()

    @patch("src.customer_handler.api.send_message_to_buyer")
    def test_skips_if_wrong_day(self, mock_send):
        orders = [_make_order(days_ago=1)]
        result = send_feedback_requests(orders)
        assert result == 0
        mock_send.assert_not_called()


class TestRunAll:
    @patch("src.customer_handler.handle_buyer_messages", return_value=2)
    @patch("src.customer_handler.send_order_confirmations", return_value=1)
    @patch("src.customer_handler.send_shipping_notifications", return_value=0)
    @patch("src.customer_handler.send_delivery_followups", return_value=3)
    @patch("src.customer_handler.send_feedback_requests", return_value=1)
    def test_run_all_returns_summary(self, *mocks):
        summary = run_all(orders=[])
        assert summary["auto_replies"] == 2
        assert summary["order_confirmations"] == 1
        assert summary["delivery_followups"] == 3
        assert summary["feedback_requests"] == 1
        assert "shipping_notifications" in summary

    @patch("src.customer_handler.handle_buyer_messages", return_value=0)
    @patch("src.customer_handler.send_order_confirmations", return_value=0)
    @patch("src.customer_handler.send_shipping_notifications", return_value=0)
    @patch("src.customer_handler.send_delivery_followups", return_value=0)
    @patch("src.customer_handler.send_feedback_requests", return_value=0)
    def test_run_all_with_empty_orders(self, *mocks):
        summary = run_all(orders=[])
        assert all(v == 0 for v in summary.values())
