from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import User

# === АДМИН-ПАНЕЛЬ ПОЛЬЗОВАТЕЛЕЙ ===
@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Настройка отображения, создания и смены пароля пользователей в админ-панели."""

    list_display = ('id', 'email', 'tg_chat_id', 'max_chat_id', 'is_active', 'is_staff')
    search_fields = ('email', 'tg_chat_id', 'max_chat_id')
    ordering = ('id',)

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Мессенджеры для уведомлений', {'fields': ('tg_chat_id', 'max_chat_id')}),
        ('Права доступа', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Важные даты', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (
            None,
            {
                'classes': ('wide',),
                'fields': ('email', 'password1', 'password2', 'tg_chat_id', 'max_chat_id'),
            },
        ),
    )
