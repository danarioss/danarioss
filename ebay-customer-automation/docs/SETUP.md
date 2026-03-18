# eBay API Setup Guide

This guide walks you through getting your eBay API credentials so the automation can connect to your seller account.

---

## Step 1: Create an eBay Developer Account

1. Go to [https://developer.ebay.com](https://developer.ebay.com)
2. Sign in with your eBay seller account (or create one)
3. Accept the developer agreement

---

## Step 2: Create an Application

1. In the Developer Portal, click **My Account → Application Keys**
2. Click **Create Application** (or use an existing one)
3. Give it a name (e.g., `kaimerch-automation`)
4. Choose **Individual** account type
5. Click **Continue**

You'll receive three credentials:
- **App ID** (also called Client ID)
- **Cert ID** (also called Client Secret)
- **Dev ID**

Copy these into your `.env` file.

---

## Step 3: Generate a User Token

The User Token authorizes the application to act on behalf of your seller account.

### Using the Auth'n'Auth Flow (Recommended for Personal Use)

1. In the Developer Portal, go to **Application Keys**
2. Select your application and click **User Tokens**
3. Click **Get a Token from eBay via Your Application**
4. Sign in with your **eBay seller account**
5. Grant the requested permissions:
   - `https://api.ebay.com/oauth/api_scope/sell.fulfillment`
   - `https://api.ebay.com/oauth/api_scope/sell.messaging`
6. Copy the **User Access Token** into your `.env` as `EBAY_USER_TOKEN`

> ⚠️ **Token Expiration**: User tokens expire (typically after 18 months). When expired, repeat Step 3 to generate a new token.

---

## Step 4: Configure Your `.env` File

```env
# eBay API Credentials
EBAY_APP_ID=YourAppId-abc123
EBAY_CERT_ID=SandBoxYourCert-abc123
EBAY_DEV_ID=12345678-abcd-efgh-ijkl-mnopqrstuvwx
EBAY_USER_TOKEN=v^1.1#...your_long_token_here...

# Start with SANDBOX to test safely
EBAY_ENVIRONMENT=SANDBOX

# Timing
POLL_INTERVAL_MINUTES=15
FEEDBACK_REQUEST_DELAY_DAYS=3
DELIVERY_FOLLOWUP_DELAY_DAYS=7

# Your store info
SELLER_NAME=kaimerch
SELLER_EMAIL=danacybersec@gmail.com
```

---

## Step 5: Test in Sandbox First

1. Set `EBAY_ENVIRONMENT=SANDBOX` in your `.env`
2. Use Sandbox test buyer/seller accounts from the Developer Portal
3. Run: `python -m src.main`
4. Verify messages appear in the Sandbox Messaging Center

Once satisfied, change `EBAY_ENVIRONMENT=PRODUCTION` and use your real User Token.

---

## Required API Scopes

Make sure your application has access to the following scopes:

| Scope | Purpose |
|-------|---------|
| `sell.fulfillment` | Read orders and shipment data |
| `sell.messaging` | Send and receive messages to buyers |

---

## Troubleshooting

| Error | Solution |
|-------|----------|
| `401 Unauthorized` | Your token may be expired — regenerate it in the Developer Portal |
| `403 Forbidden` | Your app may be missing required scopes — check Application Keys |
| `404 Not Found` | Verify the API environment (Sandbox vs Production) in `.env` |
| `Missing required env vars` | Ensure `.env` is filled out and in the project root |
