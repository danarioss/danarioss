# 🤖 eBay Customer Interaction Automation

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![eBay API](https://img.shields.io/badge/eBay_API-REST-0064D2?style=for-the-badge&logo=ebay&logoColor=white)](https://developer.ebay.com/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

> Automate your eBay seller communication — order confirmations, shipping notifications, delivery follow-ups, feedback requests, and auto-replies to buyer questions.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📩 **Order Confirmation** | Automatically message buyers when an order is placed |
| 🚚 **Shipping Notification** | Notify buyers when tracking is uploaded |
| 📦 **Delivery Follow-Up** | Check in with buyers after estimated delivery |
| ⭐ **Feedback Request** | Politely ask for 5-star feedback post-delivery |
| 💬 **Auto-Reply** | Respond to buyer inquiries with keyword-based templates |
| 🔁 **Return Acknowledgment** | Auto-acknowledge return/refund requests |

---

## 🗂️ Project Structure

```
ebay-customer-automation/
├── src/
│   ├── __init__.py
│   ├── main.py               # Entry point & scheduler
│   ├── customer_handler.py   # Core automation logic
│   ├── ebay_client.py        # eBay REST API wrapper
│   ├── message_templates.py  # Message templates
│   └── config.py             # Environment configuration
├── tests/
│   ├── test_message_templates.py
│   └── test_customer_handler.py
├── docs/
│   └── SETUP.md              # Detailed setup guide
├── .env.example              # Environment variable template
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/danacybersec/danacybersec.git
cd danacybersec/ebay-customer-automation
pip install -r requirements.txt
```

### 2. Configure Credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your eBay API credentials (see [docs/SETUP.md](docs/SETUP.md) for how to get them):

```env
EBAY_APP_ID=your_app_id_here
EBAY_CERT_ID=your_cert_id_here
EBAY_DEV_ID=your_dev_id_here
EBAY_USER_TOKEN=your_user_token_here
EBAY_ENVIRONMENT=SANDBOX
```

### 3. Run Once (Manual Trigger)

```bash
python -m src.main
```

### 4. Run on a Schedule (Loop Mode)

```bash
python -m src.main --loop
```

The scheduler polls eBay every `POLL_INTERVAL_MINUTES` minutes (default: 15).

---

## 🧪 Running Tests

```bash
pip install pytest
pytest tests/ -v
```

---

## ⚙️ Configuration

All settings live in `.env` (copied from `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `EBAY_APP_ID` | — | Your eBay App ID |
| `EBAY_CERT_ID` | — | Your eBay Cert ID |
| `EBAY_DEV_ID` | — | Your eBay Dev ID |
| `EBAY_USER_TOKEN` | — | OAuth User Token |
| `EBAY_ENVIRONMENT` | `SANDBOX` | `SANDBOX` or `PRODUCTION` |
| `POLL_INTERVAL_MINUTES` | `15` | How often to check for new messages/orders |
| `FEEDBACK_REQUEST_DELAY_DAYS` | `3` | Days post-delivery before sending feedback request |
| `DELIVERY_FOLLOWUP_DELAY_DAYS` | `7` | Days after shipping before delivery follow-up |
| `SELLER_NAME` | `kaimerch` | Your eBay store/seller name used in messages |

---

## 📝 Message Templates

Templates are in `src/message_templates.py`. You can customize any message to match your brand voice. All templates use `{placeholder}` syntax:

```python
from src.message_templates import ORDER_CONFIRMATION, render_template

msg = render_template(
    ORDER_CONFIRMATION,
    buyer_name="John",
    item_title="Vintage Baseball Card",
    order_id="12-34567-89012",
    estimated_shipping_date="March 20, 2026",
    seller_name="kaimerch",
)
print(msg)
```

---

## 🔐 Security Notes

- **Never commit your `.env` file** — it contains sensitive API credentials.
- The `.env.example` file is safe to commit; it contains only placeholder values.
- Start with `EBAY_ENVIRONMENT=SANDBOX` to test without affecting real buyers.
- Rotate your eBay user token periodically for security.

---

## 📚 Resources

- [eBay Developer Portal](https://developer.ebay.com/)
- [eBay Fulfillment API Docs](https://developer.ebay.com/api-docs/sell/fulfillment/overview.html)
- [eBay Post Order API Docs](https://developer.ebay.com/api-docs/sell/post-order/overview.html)
- [kaimerch eBay Store](https://www.ebay.com/str/kaimerch)

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome! Feel free to open an issue or submit a pull request.

---

*Built by [danacybersec](https://github.com/danacybersec) — automating e-commerce one message at a time.*
