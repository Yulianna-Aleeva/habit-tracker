from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from users.models import User
from users.serializers import UserProfileSerializer, UserRegisterSerializer


# === РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ ===
@extend_schema(tags=['Пользователи'], summary='Регистрация нового пользователя')
class UserCreateAPIView(generics.CreateAPIView):
    """Регистрация нового пользователя (доступна без авторизации)."""

    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]


# === ПРОФИЛЬ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ ===
@extend_schema_view(
    get=extend_schema(tags=['Пользователи'], summary='Получить данные своего профиля'),
    put=extend_schema(tags=['Пользователи'], summary='Полностью обновить свой профиль'),
    patch=extend_schema(tags=['Пользователи'], summary='Частично обновить профиль (привязка tg_chat_id)'),
)
class UserProfileAPIView(generics.RetrieveUpdateAPIView):
    """Просмотр и обновление профиля текущего авторизованного пользователя (привязка tg_chat_id)."""

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
