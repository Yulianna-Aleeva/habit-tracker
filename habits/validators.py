from rest_framework import serializers


# === КОМПЛЕКСНЫЙ ВАЛИДАТОР МОДЕЛИ ПРИВЫЧКИ ===
class HabitValidator:
    """Проверяет все бизнес-ограничения полезной и приятной привычки (с учётом PATCH-запросов)."""

    requires_context = True

    def __call__(self, attrs, serializer):
        instance = getattr(serializer, 'instance', None)

        # Берём значения из запроса, а при частичном обновлении (PATCH) — из текущего объекта в БД
        is_pleasant = attrs.get('is_pleasant', getattr(instance, 'is_pleasant', False))
        related_habit = attrs.get('related_habit', getattr(instance, 'related_habit', None))
        reward = attrs.get('reward', getattr(instance, 'reward', None))
        duration = attrs.get('duration', getattr(instance, 'duration', 120))
        periodicity = attrs.get('periodicity', getattr(instance, 'periodicity', 1))

        # 1. Исключить одновременный выбор связанной привычки и вознаграждения
        if related_habit and reward:
            raise serializers.ValidationError(
                'Нельзя одновременно указать связанную привычку и вознаграждение.'
            )

        # 2. Время выполнения должно быть не больше 120 секунд
        if duration is not None and (duration <= 0 or duration > 120):
            raise serializers.ValidationError(
                {'duration': 'Время выполнения привычки должно быть от 1 до 120 секунд.'}
            )

        # 3. В связанные привычки могут попадать только привычки с признаком приятной привычки
        if related_habit and not related_habit.is_pleasant:
            raise serializers.ValidationError(
                {'related_habit': 'В связанные привычки можно добавлять только приятные привычки.'}
            )

        # 4. У приятной привычки не может быть вознаграждения или связанной привычки
        if is_pleasant and (reward or related_habit):
            raise serializers.ValidationError(
                'У приятной привычки не может быть вознаграждения или связанной привычки.'
            )

        # 5. Нельзя выполнять привычку реже, чем 1 раз в 7 дней
        if periodicity is not None and (periodicity < 1 or periodicity > 7):
            raise serializers.ValidationError(
                {'periodicity': 'Нельзя выполнять привычку реже, чем 1 раз в 7 дней (допустимо от 1 до 7 дней).'}
            )
