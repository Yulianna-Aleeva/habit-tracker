from django.contrib import admin

from habits.models import Habit


# === АДМИН-ПАНЕЛЬ ПРИВЫЧЕК ===
@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    """Настройка отображения и фильтрации привычек в административной панели."""

    list_display = (
        'id',
        'user',
        'action',
        'time',
        'place',
        'is_pleasant',
        'periodicity',
        'duration',
        'is_public',
    )
    list_select_related = ('user', 'related_habit')
    list_filter = ('is_pleasant', 'is_public', 'periodicity')
    search_fields = ('action', 'place', 'user__email')
