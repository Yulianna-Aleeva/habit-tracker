from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from habits.models import Habit
from habits.paginators import HabitPagination
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


# === СПИСОК СВОИХ ПРИВЫЧЕК И СОЗДАНИЕ НОВОЙ ===
@extend_schema_view(
    get=extend_schema(tags=['Привычки'], summary='Список привычек текущего пользователя (пагинация по 5)'),
    post=extend_schema(tags=['Привычки'], summary='Создать новую полезную или приятную привычку'),
)
class HabitListCreateAPIView(generics.ListCreateAPIView):
    """GET — список привычек текущего пользователя с пагинацией; POST — создание новой привычки."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(user=self.request.user).select_related('user', 'related_habit')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# === СПИСОК ПУБЛИЧНЫХ ПРИВЫЧЕК (ТОЛЬКО ЧТЕНИЕ) ===
@extend_schema(tags=['Привычки'], summary='Список публичных привычек (только чтение)')
class HabitPublicListAPIView(generics.ListAPIView):
    """GET — список публичных привычек (is_public=True) без возможности редактирования и удаления."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(is_public=True).select_related('user', 'related_habit')


# === ПРОСМОТР, РЕДАКТИРОВАНИЕ И УДАЛЕНИЕ СВОЕЙ ПРИВЫЧКИ ===
@extend_schema_view(
    get=extend_schema(tags=['Привычки'], summary='Детальная информация о привычке'),
    put=extend_schema(tags=['Привычки'], summary='Полностью обновить свою привычку'),
    patch=extend_schema(tags=['Привычки'], summary='Частично обновить свою привычку'),
    delete=extend_schema(tags=['Привычки'], summary='Удалить свою привычку'),
)
class HabitRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """CRUD-операции с конкретной привычкой (доступны только её владельцу)."""

    queryset = Habit.objects.select_related('user', 'related_habit')
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
