"""
config.py — Load and validate environment configuration for eBay automation.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# eBay API credentials
EBAY_APP_ID = os.getenv("EBAY_APP_ID", "")
EBAY_CERT_ID = os.getenv("EBAY_CERT_ID", "")
EBAY_DEV_ID = os.getenv("EBAY_DEV_ID", "")
EBAY_USER_TOKEN = os.getenv("EBAY_USER_TOKEN", "")

# Environment: "PRODUCTION" or "SANDBOX"
EBAY_ENVIRONMENT = os.getenv("EBAY_ENVIRONMENT", "SANDBOX").upper()

# API base URLs
EBAY_API_URLS = {
    "PRODUCTION": "https://api.ebay.com",
    "SANDBOX": "https://api.sandbox.ebay.com",
}

EBAY_BASE_URL = EBAY_API_URLS.get(EBAY_ENVIRONMENT, EBAY_API_URLS["SANDBOX"])

# Automation timing settings
POLL_INTERVAL_MINUTES = int(os.getenv("POLL_INTERVAL_MINUTES", "15"))
FEEDBACK_REQUEST_DELAY_DAYS = int(os.getenv("FEEDBACK_REQUEST_DELAY_DAYS", "3"))
DELIVERY_FOLLOWUP_DELAY_DAYS = int(os.getenv("DELIVERY_FOLLOWUP_DELAY_DAYS", "7"))

# Seller info
SELLER_NAME = os.getenv("SELLER_NAME", "kaimerch")
SELLER_EMAIL = os.getenv("SELLER_EMAIL", "")


def validate_config() -> bool:
    """Return True if all required credentials are set, False otherwise."""
    required = {
        "EBAY_APP_ID": EBAY_APP_ID,
        "EBAY_CERT_ID": EBAY_CERT_ID,
        "EBAY_DEV_ID": EBAY_DEV_ID,
        "EBAY_USER_TOKEN": EBAY_USER_TOKEN,
    }
    missing = [key for key, val in required.items() if not val]
    if missing:
        print(f"[CONFIG] Missing required environment variables: {', '.join(missing)}")
        return False
    return True
