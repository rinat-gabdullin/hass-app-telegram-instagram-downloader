#!/usr/bin/env python3
"""
Telegram бот для скачивания Instagram Reels.
Работает через long polling (без необходимости белого IP).
Home Assistant Add-on версия.
"""

import os
import re
import asyncio
import tempfile
import logging
import json
from pathlib import Path

from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Регулярное выражение для Instagram ссылок
INSTAGRAM_PATTERN = re.compile(
    r'(?:https?://)?(?:www\.)?(?:instagram\.com|instagr\.am)/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)'
)


def get_token() -> str | None:
    """Получает токен бота из HA options или переменных окружения."""
    # Сначала пробуем переменные окружения (установленные run.sh)
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    if token:
        return token

    # Пробуем прочитать из HA options.json
    options_path = '/data/options.json'
    if os.path.exists(options_path):
        try:
            with open(options_path) as f:
                options = json.load(f)
            return options.get('telegram_bot_token')
        except Exception as e:
            logger.error(f"Error reading options.json: {e}")

    return None


def extract_instagram_url(text: str) -> str | None:
    """Извлекает Instagram URL из текста."""
    match = INSTAGRAM_PATTERN.search(text)
    if match:
        return match.group(0)
    return None


async def download_instagram_video(url: str) -> tuple[str | None, str | None]:
    """
    Скачивает видео с Instagram.
    Возвращает путь к файлу и описание ошибки (если есть).
    """
    temp_dir = tempfile.mkdtemp()
    output_path = os.path.join(temp_dir, 'video.mp4')

    ydl_opts = {
        'outtmpl': output_path,
        'format': 'best[ext=mp4]/best',
        'quiet': True,
        'no_warnings': True,
        'extract_flat': False,
        'max_filesize': 50 * 1024 * 1024,
        'http_headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-us,en;q=0.5',
        },
    }

    try:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: yt_dlp.YoutubeDL(ydl_opts).download([url])
        )

        if os.path.exists(output_path):
            return output_path, None

        for file in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, file)
            if os.path.isfile(file_path):
                return file_path, None

        return None, "Не удалось найти скачанный файл"

    except yt_dlp.utils.DownloadError as e:
        error_msg = str(e)
        if "Private" in error_msg or "login" in error_msg.lower():
            return None, "Это приватное видео или требуется авторизация"
        elif "404" in error_msg:
            return None, "Видео не найдено (возможно удалено)"
        else:
            logger.error(f"Download error: {e}")
            return None, f"Ошибка скачивания: {error_msg[:100]}"
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return None, f"Неизвестная ошибка: {str(e)[:100]}"


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start."""
    welcome_message = (
        "👋 Привет! Я бот для скачивания Instagram Reels.\n\n"
        "📱 Просто отправь мне ссылку на Instagram Reel, и я пришлю тебе видео!\n\n"
        "🔗 Поддерживаемые форматы ссылок:\n"
        "• instagram.com/reel/xxx\n"
        "• instagram.com/reels/xxx\n"
        "• instagram.com/p/xxx\n\n"
        "⚠️ Приватные видео не поддерживаются."
    )
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /help."""
    help_message = (
        "📖 Как использовать бота:\n\n"
        "1. Скопируй ссылку на Instagram Reel\n"
        "2. Отправь её мне\n"
        "3. Подожди немного, пока я скачаю видео\n"
        "4. Получи видео!\n\n"
        "⚠️ Ограничения:\n"
        "• Максимальный размер видео: 50 МБ\n"
        "• Приватные видео не поддерживаются\n"
        "• Некоторые видео могут быть недоступны"
    )
    await update.message.reply_text(help_message)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик текстовых сообщений."""
    text = update.message.text
    instagram_url = extract_instagram_url(text)

    if not instagram_url:
        await update.message.reply_text("Неправильное сообщение.")
        return

    status_message = await update.message.reply_text(
        "⏳ Скачиваю видео, подождите..."
    )

    video_path = None
    try:
        video_path, error = await download_instagram_video(instagram_url)

        if error:
            await status_message.edit_text(f"❌ {error}")
            return

        if not video_path:
            await status_message.edit_text("❌ Не удалось скачать видео")
            return

        file_size = os.path.getsize(video_path)
        if file_size > 50 * 1024 * 1024:
            await status_message.edit_text(
                "❌ Видео слишком большое (>50 МБ) для отправки через Telegram"
            )
            os.remove(video_path)
            return

        await status_message.edit_text("📤 Отправляю видео...")

        with open(video_path, 'rb') as video_file:
            await update.message.reply_video(
                video=video_file,
                supports_streaming=True,
                caption="📹 Видео скачано с Instagram"
            )

        await status_message.delete()
        logger.info(f"Successfully sent video for URL: {instagram_url}")

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        await status_message.edit_text(
            f"❌ Произошла ошибка при обработке: {str(e)[:100]}"
        )

    finally:
        if video_path and os.path.exists(video_path):
            try:
                os.remove(video_path)
                os.rmdir(os.path.dirname(video_path))
            except Exception:
                pass


def main() -> None:
    """Главная функция запуска бота."""
    token = get_token()

    if not token:
        logger.error("TELEGRAM_BOT_TOKEN is not configured!")
        print("❌ Ошибка: TELEGRAM_BOT_TOKEN не установлен!")
        return

    application = Application.builder().token(token).build()

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot started successfully!")
    print("🤖 Бот запущен!")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
