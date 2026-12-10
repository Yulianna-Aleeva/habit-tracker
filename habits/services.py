import requests
from django.conf import settings

# === ОТПРАВКА УВЕДОМЛЕНИЯ В TELEGRAM ===
def send_telegram_message(chat_id: str, text: str) -> None:
    """Отправляет текстовое напоминание пользователю через Telegram Bot API."""
    if not settings.TELEGRAM_BOT_TOKEN or not chat_id:
        return

    url = f'https://telegram.org{settings.TELEGRAM_BOT_TOKEN}/sendMessage'
    payload = {
        'chat_id': chat_id,
        'text': text,
    }
    requests.post(url, json=payload, timeout=10)

# === ВРЕМЕННАЯ ОТПРАВКА УВЕДОМЛЕНИЯ В MAX (ДЛЯ ЛОКАЛЬНОЙ ПРОВЕРКИ) ===
def send_max_message(chat_id: str, text: str) -> None:
    """Отправляет тестовое напоминание пользователю через MAX Bot API."""
    if not getattr(settings, 'MAX_BOT_TOKEN', '') or not chat_id:
        return

    url = 'https://max.ru'
    headers = {'Authorization': settings.MAX_BOT_TOKEN}
    params = {'chat_id': chat_id}
    payload = {'text': text}
    requests.post(url, headers=headers, params=params, json=payload, timeout=10)
