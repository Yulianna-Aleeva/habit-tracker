from rest_framework import serializers

from habits.models import Habit
from habits.validators import HabitValidator


# === СЕРИАЛИЗАТОР ПРИВЫЧКИ ===
class HabitSerializer(serializers.ModelSerializer):
    """Сериализатор полезной или приятной привычки с бизнес-валидацией."""

    class Meta:
        model = Habit
        fields = (
            'id',
            'user',
            'place',
            'time',
            'action',
            'is_pleasant',
            'related_habit',
            'periodicity',
            'reward',
            'duration',
            'is_public',
        )
        read_only_fields = ('id', 'user')
        validators = [HabitValidator()]
