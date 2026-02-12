#!/usr/bin/with-contenv bashio
# ==============================================================================
# Home Assistant Add-on: Telegram Instagram Downloader
# Runs the Telegram bot for downloading Instagram Reels
# ==============================================================================

# Read configuration from Home Assistant options
export TELEGRAM_BOT_TOKEN=$(bashio::config 'telegram_bot_token')

if [ -z "$TELEGRAM_BOT_TOKEN" ]; then
    bashio::log.fatal "TELEGRAM_BOT_TOKEN is not set! Please configure the add-on."
    exit 1
fi

bashio::log.info "Starting Telegram Instagram Downloader bot..."

# Run the bot
exec python3 /app/bot.py
