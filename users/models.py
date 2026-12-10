from django.contrib.auth.base_user import BaseUserManager
from django.contrib.auth.models import AbstractUser
from django.db import models

# === МЕНЕДЖЕР ПОЛЬЗОВАТЕЛЕЙ (АВТОРИЗАЦИЯ ПО EMAIL) ===
class UserManager(BaseUserManager):
    """Менеджер создания обычных пользователей и суперпользователей по email."""

    use_in_migrations = True

    def _create_user(self, email, password, **extra_fields):
        if not email:
            raise ValueError('Поле email обязательно для заполнения.')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)
        return self._create_user(email, password, **extra_fields)

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Суперпользователь должен иметь is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Суперпользователь должен иметь is_superuser=True.')

        return self._create_user(email, password, **extra_fields)

# === МОДЕЛЬ ПОЛЬЗОВАТЕЛЯ ===
class User(AbstractUser):
    """Модель пользователя трекера привычек с входом по email и привязкой Telegram."""

    username = None
    email = models.EmailField(unique=True, verbose_name='Email')
    tg_chat_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='Telegram Chat ID',
    )
    # Временное поле для локальной проверки уведомлений через MAX (закомментировать перед финальным PR)
    max_chat_id = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        verbose_name='MAX Chat ID',
    )

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
        ordering = ('id',)

    def __str__(self):
        return self.email
