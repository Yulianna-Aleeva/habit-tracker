from datetime import timedelta

from celery import shared_task
from django.utils import timezone

from habits.models import Habit
from habits.services import send_max_message, send_telegram_message

# === ПЕРИОДИЧЕСКАЯ ЗАДАЧА РАССЫЛКИ НАПОМИНАНИЙ О ПРИВЫЧКАХ ===
@shared_task
def send_habit_reminders() -> int:
    """Проверяет привычки, по которым наступило время выполнения, и отправляет напоминания."""
    now = timezone.localtime()
    current_date = now.date()
    current_time = now.time()

    # Выбираем только полезные привычки (приятные являются вознаграждением)
    habits = Habit.objects.filter(
        is_pleasant=False,
        time__lte=current_time,
    ).select_related('user', 'related_habit')

    sent_count = 0

    for habit in habits:
        # Проверяем, не отправляли ли уже напоминание в пределах текущей периодичности
        if habit.last_sent_at is not None:
            last_sent_date = timezone.localtime(habit.last_sent_at).date()
            if (current_date - last_sent_date) < timedelta(days=habit.periodicity):
                continue

        user = habit.user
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

        delivered = False
        if user.tg_chat_id:
            send_telegram_message(user.tg_chat_id, message)
            delivered = True

        # Временная отправка в MAX для локальной проверки (закомментировать перед финальным PR)
        if getattr(user, 'max_chat_id', None):
            send_max_message(user.max_chat_id, message)
            delivered = True

        if delivered:
            habit.last_sent_at = now
            habit.save(update_fields=['last_sent_at'])
            sent_count += 1

    return sent_count
