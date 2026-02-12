# Home Assistant Add-on: Telegram Instagram Downloader

[![Open your Home Assistant instance and show the add add-on repository dialog with a specific repository URL pre-filled.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Frinat-gabdullin%2Fhass-app-telegram-instagram-downloader)

Telegram бот для скачивания видео из Instagram Reels, реализованный как Home Assistant Add-on.

## Возможности

- Скачивание видео из Instagram Reels через Telegram бота
- Поддержка форматов ссылок: reel, reels, p, tv
- Работа через long polling (не требует белого IP)
- Автозапуск вместе с Home Assistant

## Установка

1. Нажмите кнопку выше или добавьте этот репозиторий в Home Assistant:
   - **Settings** → **Add-ons** → **Add-on Store** → меню ⋮ → **Repositories**
   - Вставьте URL: `https://github.com/rinat-gabdullin/hass-app-telegram-instagram-downloader`
2. Найдите **Telegram Instagram Downloader** в списке add-on'ов
3. Нажмите **Install**

## Настройка

1. Получите токен бота у [@BotFather](https://t.me/BotFather) в Telegram
2. В настройках add-on'а укажите `telegram_bot_token`
3. Запустите add-on

## Использование

1. Найдите вашего бота в Telegram
2. Отправьте `/start`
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

## Лицензия

MIT
