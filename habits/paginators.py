from rest_framework.pagination import LimitOffsetPagination


# === ПАГИНАТОР ДЛЯ СПИСКА ПРИВЫЧЕК ===
class HabitPagination(LimitOffsetPagination):
    """Пагинация с выводом по 5 привычек на страницу и поддержкой limit/offset."""

    default_limit = 5
    max_limit = 50
