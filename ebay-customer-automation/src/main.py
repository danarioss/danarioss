"""
main.py — Entry point for the eBay Customer Interaction Automation.

Run this script to start the automation scheduler.  It polls eBay at the
configured interval and handles:
  - Auto-replies to buyer inquiries
  - Order confirmation messages
  - Shipping notification messages
  - Delivery follow-up messages
  - Feedback request messages

Usage:
    python -m src.main            # run once
    python -m src.main --loop     # run on a schedule (default: every 15 min)
"""

import argparse
import logging
import sys
import time

import schedule

from src.config import POLL_INTERVAL_MINUTES, validate_config
from src.customer_handler import run_all

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_once() -> None:
    """Execute all automations a single time and print the summary."""
    summary = run_all()
    print("\n📬 Automation Run Summary")
    print("─" * 40)
    for key, count in summary.items():
        label = key.replace("_", " ").title()
        print(f"  {label}: {count}")
    print("─" * 40)


def run_scheduled(interval_minutes: int) -> None:
    """Run automations on a repeating schedule."""
    logger.info(
        "Starting eBay Customer Automation — polling every %d minutes",
        interval_minutes,
    )
    run_once()  # run immediately on startup
    schedule.every(interval_minutes).minutes.do(run_once)

    while True:
        schedule.run_pending()
        time.sleep(30)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="eBay Customer Interaction Automation"
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help="Run on a schedule instead of once (interval set in .env)",
    )
    args = parser.parse_args(argv)

    if not validate_config():
        logger.error(
            "Configuration is incomplete. Copy .env.example to .env and fill in your eBay credentials."
        )
        return 1

    if args.loop:
        run_scheduled(POLL_INTERVAL_MINUTES)
    else:
        run_once()

    return 0


if __name__ == "__main__":
    sys.exit(main())
