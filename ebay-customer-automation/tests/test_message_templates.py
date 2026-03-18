"""
test_message_templates.py — Unit tests for message template rendering.
"""

import pytest

from src.message_templates import (
    DELIVERY_FOLLOWUP,
    FEEDBACK_REQUEST,
    ORDER_CONFIRMATION,
    QUESTION_AUTO_REPLY,
    RETURN_ACKNOWLEDGMENT,
    SHIPPING_NOTIFICATION,
    render_template,
)


ORDER_VARS = {
    "buyer_name": "John",
    "item_title": "Vintage Baseball Card",
    "order_id": "12-34567-89012",
    "estimated_shipping_date": "March 20, 2026",
    "seller_name": "kaimerch",
}

SHIPPING_VARS = {
    "buyer_name": "Jane",
    "item_title": "Retro Coffee Mug",
    "tracking_number": "9400111899223397018200",
    "carrier": "USPS",
    "ship_date": "March 18, 2026",
    "estimated_delivery_date": "March 23, 2026",
    "tracking_url": "https://tools.usps.com/go/TrackConfirmAction?tLabels=9400111899223397018200",
    "seller_name": "kaimerch",
}

DELIVERY_VARS = {
    "buyer_name": "Sam",
    "item_title": "Vintage Lamp",
    "seller_name": "kaimerch",
}

FEEDBACK_VARS = {
    "buyer_name": "Alex",
    "item_title": "Sports Jersey",
    "seller_name": "kaimerch",
}

RETURN_VARS = {
    "buyer_name": "Chris",
    "item_title": "Collectible Figure",
    "return_case_id": "RETURN-001",
    "seller_name": "kaimerch",
}

QUESTION_VARS = {
    "buyer_name": "Pat",
    "seller_name": "kaimerch",
}


class TestRenderTemplate:
    def test_order_confirmation_renders(self):
        result = render_template(ORDER_CONFIRMATION, **ORDER_VARS)
        assert "John" in result
        assert "Vintage Baseball Card" in result
        assert "12-34567-89012" in result
        assert "kaimerch" in result

    def test_shipping_notification_renders(self):
        result = render_template(SHIPPING_NOTIFICATION, **SHIPPING_VARS)
        assert "Jane" in result
        assert "9400111899223397018200" in result
        assert "USPS" in result

    def test_delivery_followup_renders(self):
        result = render_template(DELIVERY_FOLLOWUP, **DELIVERY_VARS)
        assert "Sam" in result
        assert "Vintage Lamp" in result

    def test_feedback_request_renders(self):
        result = render_template(FEEDBACK_REQUEST, **FEEDBACK_VARS)
        assert "Alex" in result
        assert "Sports Jersey" in result
        assert "leave_feedback" in result

    def test_return_acknowledgment_renders(self):
        result = render_template(RETURN_ACKNOWLEDGMENT, **RETURN_VARS)
        assert "Chris" in result
        assert "RETURN-001" in result

    def test_question_auto_reply_renders(self):
        result = render_template(QUESTION_AUTO_REPLY, **QUESTION_VARS)
        assert "Pat" in result
        assert "30 days" in result

    def test_missing_placeholder_raises_value_error(self):
        with pytest.raises(ValueError, match="Missing template placeholder"):
            render_template(ORDER_CONFIRMATION, buyer_name="Dana")

    def test_render_returns_string(self):
        result = render_template(ORDER_CONFIRMATION, **ORDER_VARS)
        assert isinstance(result, str)

    def test_render_does_not_contain_unreplaced_placeholders(self):
        result = render_template(ORDER_CONFIRMATION, **ORDER_VARS)
        # No curly-brace placeholders should remain
        assert "{" not in result and "}" not in result
