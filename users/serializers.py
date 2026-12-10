from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from users.models import User

# === СЕРИАЛИЗАТОР РЕГИСТРАЦИИ ПОЛЬЗОВАТЕЛЯ ===
class UserRegisterSerializer(serializers.ModelSerializer):
    """Сериализатор регистрации нового пользователя с проверкой уникальности email и хешированием пароля."""

    email = serializers.EmailField(
        validators=[
            UniqueValidator(
                queryset=User.objects.all(),
                message='Пользователь с таким email уже зарегистрирован.',
            )
        ]
    )
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'email', 'password', 'tg_chat_id', 'max_chat_id')

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

# === СЕРИАЛИЗАТОР ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UserProfileSerializer(serializers.ModelSerializer):
    """Сериализатор просмотра и редактирования профиля (включая привязку Telegram Chat ID)."""

    class Meta:
        model = User
        fields = ('id', 'email', 'tg_chat_id', 'max_chat_id')
        read_only_fields = ('id', 'email')
