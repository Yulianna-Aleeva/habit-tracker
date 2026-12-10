from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_telegram_message


# === ПЕРИОДИЧЕСКАЯ ЗАДАЧА РАССЫЛКИ НАПОМИНАНИЙ О ПРИВЫЧКАХ ===
@shared_task
def send_habit_reminders() -> int:
    """Проверяет привычки, по которым наступило время выполнения, и отправляет напоминания в Telegram."""
    now = timezone.localtime()
    current_date = now.date()
    current_time = now.time()

    habits = Habit.objects.filter(
        is_pleasant=False,
        time__lte=current_time,
    ).select_related('user', 'related_habit')

    sent_count = 0

    for habit in habits:
        if habit.last_sent_at is not None:
            last_sent_date = timezone.localtime(habit.last_sent_at).date()
            if (current_date - last_sent_date) < timedelta(days=habit.periodicity):
                continue

        user = habit.user
        if not user.tg_chat_id:
            continue

        reward_text = (
            f'Вознаграждение: {habit.reward}'
            if habit.reward
            else (f'Приятная привычка: {habit.related_habit.action}' if habit.related_habit else '')
        )
        message = (
            f'Напоминание от «КВАНТА ВОЛИ»!\n'
            f'Пора выполнить привычку: {habit.action}\n'
            f'Место: {habit.place} | Время: {habit.time.strftime("%H:%M")}\n'
            f'{reward_text}'.strip()
        )

        send_telegram_message(user.tg_chat_id, message)
        habit.last_sent_at = now
        habit.save(update_fields=['last_sent_at'])
        sent_count += 1

    return sent_count
