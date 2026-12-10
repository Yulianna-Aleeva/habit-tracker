from django.contrib import admin
from django.urls import include, path

# === ГЛАВНЫЙ РОУТИНГ ПРОЕКТА ===
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/users/', include('users.urls', namespace='users')),
    path('api/habits/', include('habits.urls', namespace='habits')),
]
