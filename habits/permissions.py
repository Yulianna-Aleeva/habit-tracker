from rest_framework.permissions import BasePermission


# === ПРАВО ДОСТУПА ТОЛЬКО ДЛЯ ВЛАДЕЛЬЦА ПРИВЫЧКИ ===
class IsOwner(BasePermission):
    """Разрешает доступ к объекту только его создателю."""

    def has_object_permission(self, request, view, obj):
        return obj.user == request.user
