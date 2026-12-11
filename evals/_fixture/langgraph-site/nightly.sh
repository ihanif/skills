#!/bin/bash
# crontab: 0 2 * * * ~/site-agent/nightly.sh >> ~/site-agent/nightly.log 2>&1
export ANTHROPIC_API_KEY="$(cat ~/.config/anthropic/key)"
export SMTP_HOST=smtp.example-mail.test SMTP_USER=bot@example-shop.test
export SMTP_PASSWORD="$(cat ~/.config/smtp/password)"
export DATABASE_URL="postgres://shop:$(cat ~/.config/shop/db-password)@db.example-shop.test:5432/shop"
cd "$(dirname "$0")" && python agent.py "Check https://example-shop.test and email the report to owner@example-shop.test"
