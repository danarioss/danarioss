"""
message_templates.py — Pre-written message templates for automated eBay buyer communication.

All templates use {placeholder} syntax for dynamic substitution.
"""

# Sent automatically when an order is placed
ORDER_CONFIRMATION = """Hi {buyer_name},

Thank you so much for your order! 🎉

Your order for **{item_title}** has been received and is being prepared for shipment.

📦 Order #: {order_id}
🚚 Estimated Shipping: {estimated_shipping_date}

I'll send you a tracking number as soon as your package ships. If you have any questions in the meantime, feel free to message me here!

Thanks again for shopping with {seller_name} — I really appreciate your business!

Best,
{seller_name}"""

# Sent when tracking info is uploaded
SHIPPING_NOTIFICATION = """Hi {buyer_name},

Great news — your order has shipped! 🚚📦

📋 Item: {item_title}
🔢 Tracking Number: {tracking_number}
🚚 Carrier: {carrier}
📅 Shipped On: {ship_date}

You can track your package here: {tracking_url}

Estimated delivery: {estimated_delivery_date}

Please let me know if you have any questions or concerns. I hope you love your purchase!

Best,
{seller_name}"""

# Sent a few days after estimated delivery
DELIVERY_FOLLOWUP = """Hi {buyer_name},

I hope your order arrived safely! 😊

I wanted to quickly check in to make sure everything with **{item_title}** looks great. If there's anything at all that isn't right, please message me before leaving feedback and I'll make it right — your satisfaction is my top priority.

If you're happy with your purchase, I'd really appreciate a 5-star review when you get a chance! It helps small sellers like me grow.

Thank you so much for your business!

Best,
{seller_name}"""

# Sent a few days after delivery to request feedback
FEEDBACK_REQUEST = """Hi {buyer_name},

Thank you for your recent purchase of **{item_title}**! I hope it exceeded your expectations. 🌟

If you have a moment, I'd love it if you could leave feedback on your experience. Positive feedback means the world to small sellers and helps other buyers feel confident shopping with us.

👉 Leave feedback here: https://www.ebay.com/fdbk/leave_feedback

If for any reason you're not completely satisfied, please reach out to me first — I'm happy to resolve any issues quickly!

Thanks again,
{seller_name}"""

# Generic auto-reply for incoming buyer questions
QUESTION_AUTO_REPLY = """Hi {buyer_name},

Thank you for reaching out! I've received your message and will get back to you within 24 hours. ⏰

In the meantime, here are answers to some common questions:

📦 **Shipping**: Most orders ship within 1–2 business days via USPS or UPS.
🔄 **Returns**: I accept returns within 30 days of delivery — no questions asked.
❓ **Item Condition**: All items are as described in the listing. Photos show the actual item.

If your question is urgent, feel free to add more detail and I'll prioritize your message!

Best,
{seller_name}"""

# Sent when a return/refund is requested
RETURN_ACKNOWLEDGMENT = """Hi {buyer_name},

Thank you for contacting me about your return for **{item_title}**. I'm sorry it didn't work out!

I've approved your return request. Here's what to do next:

1. Pack the item securely in its original packaging if possible.
2. Ship it to the return address provided in the eBay return portal.
3. Once I receive the item, I'll issue your full refund within 1 business day.

📋 Return Case #: {return_case_id}

Please don't hesitate to message me if you have any questions. I want to make this as easy as possible for you!

Best,
{seller_name}"""


def render_template(template: str, **kwargs) -> str:
    """Render a message template by substituting all {placeholders} with provided values."""
    try:
        return template.format(**kwargs)
    except KeyError as exc:
        raise ValueError(f"Missing template placeholder: {exc}") from exc
