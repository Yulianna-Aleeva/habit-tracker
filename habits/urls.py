from django.urls import path

from habits.views import (
    HabitListCreateAPIView,
    HabitPublicListAPIView,
    HabitRetrieveUpdateDestroyAPIView,
)

app_name = 'habits'

# === МАРШРУТЫ ПРИЛОЖЕНИЯ HABITS ===
urlpatterns = [
    path('', HabitListCreateAPIView.as_view(), name='habit_list'),
    path('public/', HabitPublicListAPIView.as_view(), name='habit_public_list'),
    path('<int:pk>/', HabitRetrieveUpdateDestroyAPIView.as_view(), name='habit_detail'),
]
