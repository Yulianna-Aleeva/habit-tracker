from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from users.models import User


# === ТЕСТЫ РЕГИСТРАЦИИ, АВТОРИЗАЦИИ И ПРОФИЛЯ ПОЛЬЗОВАТЕЛЯ ===
class UsersAPITestCase(APITestCase):
    """Тестирование регистрации, получения JWT-токенов и обновления профиля (tg_chat_id)."""

    def setUp(self):
        self.user = User.objects.create_user(
            email='user@test.ru',
            password='Password123',
            tg_chat_id='123456789',
        )

    def test_user_registration_and_duplicate_email(self):
        """Тестирование регистрации нового пользователя и запрета дублирующего email."""
        url = reverse('users:register')
        response = self.client.post(
            url,
            {'email': 'newuser@test.ru', 'password': 'Password123', 'tg_chat_id': '987654321'},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 2)

        # Повторная регистрация с тем же email возвращает 400
        dup_resp = self.client.post(url, {'email': 'newuser@test.ru', 'password': 'Password123'})
        self.assertEqual(dup_resp.status_code, status.HTTP_400_BAD_REQUEST)

    def test_jwt_token_obtain_and_refresh(self):
        """Тестирование получения и обновления пары JWT-токенов."""
        token_url = reverse('users:token_obtain_pair')
        response = self.client.post(token_url, {'email': 'user@test.ru', 'password': 'Password123'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

        refresh_url = reverse('users:token_refresh')
        refresh_resp = self.client.post(refresh_url, {'refresh': response.data['refresh']})
        self.assertEqual(refresh_resp.status_code, status.HTTP_200_OK)
        self.assertIn('access', refresh_resp.data)

    def test_user_profile_retrieve_and_update(self):
        """Тестирование просмотра и обновления своего профиля (привязка Telegram Chat ID)."""
        url = reverse('users:profile')

        # Анонимный пользователь получает 401
        self.assertEqual(self.client.get(url).status_code, status.HTTP_401_UNAUTHORIZED)

        self.client.force_authenticate(user=self.user)
        get_resp = self.client.get(url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.data['email'], 'user@test.ru')

        patch_resp = self.client.patch(url, {'tg_chat_id': '555666777'})
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.user.refresh_from_db()
        self.assertEqual(self.user.tg_chat_id, '555666777')
