from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from habits.models import Habit
from habits.paginators import HabitPagination
from habits.permissions import IsOwner
from habits.serializers import HabitSerializer


# === СПИСОК СВОИХ ПРИВЫЧЕК И СОЗДАНИЕ НОВОЙ ===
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
class HabitPublicListAPIView(generics.ListAPIView):
    """GET — список публичных привычек (is_public=True) без возможности редактирования и удаления."""

    serializer_class = HabitSerializer
    pagination_class = HabitPagination
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Habit.objects.filter(is_public=True).select_related('user', 'related_habit')


# === ПРОСМОТР, РЕДАКТИРОВАНИЕ И УДАЛЕНИЕ СВОЕЙ ПРИВЫЧКИ ===
class HabitRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    """CRUD-операции с конкретной привычкой (доступны только её владельцу)."""

    queryset = Habit.objects.select_related('user', 'related_habit')
    serializer_class = HabitSerializer
    permission_classes = [IsAuthenticated, IsOwner]
