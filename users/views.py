from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated

from users.models import User
from users.serializers import UserProfileSerializer, UserRegisterSerializer

# === РЕГИСТРАЦИЯ ПОЛЬЗОВАТЕЛЯ ===
class UserCreateAPIView(generics.CreateAPIView):
    """Регистрация нового пользователя (доступна без авторизации)."""

    queryset = User.objects.all()
    serializer_class = UserRegisterSerializer
    permission_classes = [AllowAny]

# === ПРОФИЛЬ ТЕКУЩЕГО ПОЛЬЗОВАТЕЛЯ ===
class UserProfileAPIView(generics.RetrieveUpdateAPIView):
    """Просмотр и обновление профиля текущего авторизованного пользователя (привязка tg_chat_id)."""

    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user
