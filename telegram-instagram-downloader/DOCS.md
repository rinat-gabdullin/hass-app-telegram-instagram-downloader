# Telegram Instagram Downloader

Telegram бот для скачивания видео из Instagram Reels, работающий как Home Assistant Add-on.

## Настройка

1. Получите токен бота у [@BotFather](https://t.me/BotFather) в Telegram
2. Установите add-on
3. В настройках add-on укажите `telegram_bot_token`
4. Запустите add-on

## Конфигурация

| Параметр | Описание |
|---|---|
| `telegram_bot_token` | Токен Telegram бота от @BotFather |

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте команду `/start`
3. Отправьте ссылку на Instagram Reel
4. Получите видео!

## Поддерживаемые ссылки

- `https://www.instagram.com/reel/ABC123/`
- `https://instagram.com/reels/ABC123/`
- `https://www.instagram.com/p/ABC123/`
- `https://instagr.am/reel/ABC123/`

## Ограничения

- Максимальный размер видео: 50 МБ (ограничение Telegram)
- Приватные видео не поддерживаются
