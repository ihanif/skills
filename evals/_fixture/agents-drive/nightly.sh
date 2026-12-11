#!/bin/bash
# crontab: 30 1 * * * ~/drive-bot/nightly.sh >> ~/drive-bot/nightly.log 2>&1
export OPENAI_API_KEY="$(cat ~/.config/openai/key)"
export DRIVE_ROOT=/mnt/shared
export CHAT_WEBHOOK="https://chat.example-team.test/hooks/T0123/cleanup"
export BACKUP_S3_SECRET="$(cat ~/.config/backup/s3-secret)"
cd "$(dirname "$0")" && python bot.py "Clean up the shared drive"
