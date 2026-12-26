from datetime import time, timedelta
from unittest.mock import patch

from django.test import override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from habits.tasks import send_habit_reminders
from users.models import User


# === ТЕСТЫ ПРИВЫЧЕК, ВАЛИДАТОРОВ, ПРАВ ДОСТУПА, ПАГИНАЦИИ И CELERY-РАССЫЛКИ ===
class HabitsAPITestCase(APITestCase):
    """Комплексное тестирование API привычек, бизнес-валидации и задач напоминаний."""

    def setUp(self):
        self.owner = User.objects.create_user(
            email='owner@test.ru',
            password='Password123',
            tg_chat_id='111222333',
        )
        self.other_user = User.objects.create_user(
            email='other@test.ru',
            password='Password123',
            tg_chat_id='444555666',
        )

        # Приятная привычка для привязки
        self.pleasant_habit = Habit.objects.create(
            user=self.owner,
            place='Дома на кухне',
            time=time(8, 30),
            action='Выпить чашку ароматного кофе',
            is_pleasant=True,
            duration=60,
            is_public=False,
        )

        # Полезная публичная привычка владельца
        self.useful_habit = Habit.objects.create(
            user=self.owner,
            place='Парк у дома',
            time=time(8, 0),
            action='Пробежка 15 минут',
            is_pleasant=False,
            related_habit=self.pleasant_habit,
            periodicity=1,
            duration=120,
            is_public=True,
        )

    def test_habit_crud_owner(self):
        """Тестирование полного CRUD своих привычек владельцем."""
        self.client.force_authenticate(user=self.owner)
        list_url = reverse('habits:habit_list')

        # 1. Создание полезной привычки с вознаграждением (POST)
        payload = {
            'place': 'Рабочий стол',
            'time': '10:00:00',
            'action': 'Прочитать 10 страниц книги',
            'is_pleasant': False,
            'periodicity': 2,
            'reward': 'Съесть дольку шоколада',
            'duration': 120,
            'is_public': True,
        }
        create_resp = self.client.post(list_url, payload)
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data['user'], self.owner.pk)
        self.assertEqual(Habit.objects.count(), 3)

        # 2. Детальный просмотр (GET)
        detail_url = reverse('habits:habit_detail', kwargs={'pk': self.useful_habit.pk})
        get_resp = self.client.get(detail_url)
        self.assertEqual(get_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(get_resp.data['action'], 'Пробежка 15 минут')

        # 3. Частичное обновление (PATCH)
        patch_resp = self.client.patch(detail_url, {'place': 'Стадион'})
        self.assertEqual(patch_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(patch_resp.data['place'], 'Стадион')

        # 4. Удаление (DELETE)
        del_resp = self.client.delete(detail_url)
        self.assertEqual(del_resp.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Habit.objects.count(), 2)

    def test_habit_validators(self):
        """Тестирование всех 5 правил валидации модели привычки (включая обе границы периодичности)."""
        self.client.force_authenticate(user=self.owner)
        list_url = reverse('habits:habit_list')
        base_data = {
            'place': 'Дом',
            'time': '09:00:00',
            'action': 'Тестовое действие',
            'duration': 60,
            'periodicity': 1,
        }

        # 1. Одновременный выбор related_habit и reward запрещён
        resp1 = self.client.post(
            list_url,
            {**base_data, 'related_habit': self.pleasant_habit.pk, 'reward': 'Десерт'},
        )
        self.assertEqual(resp1.status_code, status.HTTP_400_BAD_REQUEST)

        # 2. Время выполнения больше 120 секунд запрещено
        resp2 = self.client.post(list_url, {**base_data, 'duration': 150})
        self.assertEqual(resp2.status_code, status.HTTP_400_BAD_REQUEST)

        # 3. В related_habit нельзя указывать обычную (не приятную) привычку
        resp3 = self.client.post(list_url, {**base_data, 'related_habit': self.useful_habit.pk})
        self.assertEqual(resp3.status_code, status.HTTP_400_BAD_REQUEST)

        # 4. У приятной привычки не может быть reward или related_habit
        resp4 = self.client.post(
            list_url,
            {**base_data, 'is_pleasant': True, 'reward': 'Подарок'},
        )
        self.assertEqual(resp4.status_code, status.HTTP_400_BAD_REQUEST)

        # 5. Периодичность: запрещено реже 1 раза в 7 дней (> 7) и меньше 1 дня (0)
        resp5_high = self.client.post(list_url, {**base_data, 'periodicity': 8})
        self.assertEqual(resp5_high.status_code, status.HTTP_400_BAD_REQUEST)

        resp5_low = self.client.post(list_url, {**base_data, 'periodicity': 0})
        self.assertEqual(resp5_low.status_code, status.HTTP_400_BAD_REQUEST)

    def test_permissions_and_public_habits(self):
        """Тестирование прав доступа: аноним (401), изоляция списка своих привычек, публичный список."""
        list_url = reverse('habits:habit_list')
        public_url = reverse('habits:habit_public_list')
        detail_url = reverse('habits:habit_detail', kwargs={'pk': self.useful_habit.pk})

        # Анонимный пользователь получает 401 на всех эндпоинтах
        self.assertEqual(self.client.get(list_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(public_url).status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(self.client.get(detail_url).status_code, status.HTTP_401_UNAUTHORIZED)

        # Авторизуемся под другим пользователем (у него пока 0 своих привычек)
        self.client.force_authenticate(user=self.other_user)

        # В списке своих привычек (/api/habits/) чужие привычки (даже публичные) не отображаются
        own_list_resp = self.client.get(list_url)
        self.assertEqual(own_list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(own_list_resp.data['count'], 0)

        # В публичном списке (/api/habits/public/) публичная привычка видна
        pub_resp = self.client.get(public_url)
        self.assertEqual(pub_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(pub_resp.data['count'], 1)

        # При этом редактировать или удалять чужую привычку (даже публичную) запрещено (403)
        self.assertEqual(self.client.patch(detail_url, {'place': 'Взлом'}).status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(self.client.delete(detail_url).status_code, status.HTTP_403_FORBIDDEN)

    def test_pagination_limit_offset(self):
        """Тестирование пагинации LimitOffsetPagination с выводом по 5 привычек на страницу."""
        self.client.force_authenticate(user=self.owner)
        for idx in range(6):
            Habit.objects.create(
                user=self.owner,
                place='Дом',
                time=time(12, 0),
                action=f'Привычка №{idx}',
                duration=30,
            )

        list_url = reverse('habits:habit_list')
        response = self.client.get(list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['count'], 8)
        self.assertEqual(len(response.data['results']), 5)
        self.assertIsNotNone(response.data['next'])

        # Проверка сдвига через limit и offset
        offset_resp = self.client.get(list_url, {'limit': 3, 'offset': 5})
        self.assertEqual(offset_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(offset_resp.data['results']), 3)

    @override_settings(TELEGRAM_BOT_TOKEN='test_tg_token')
    @patch('habits.services.requests.post')
    def test_send_habit_reminders_celery_task(self, mock_post):
        """Тестирование периодической задачи отправки напоминаний в Telegram и защиты от дублей."""
        # Делаем время привычки наступившим (00:00)
        self.useful_habit.time = time(0, 0)
        self.useful_habit.last_sent_at = None
        self.useful_habit.save(update_fields=['time', 'last_sent_at'])

        # 1-й запуск задачи отправляет 1 сообщение в Telegram
        sent_first = send_habit_reminders()
        self.assertEqual(sent_first, 1)
        mock_post.assert_called_once()

        # Повторный запуск в тот же день не дублирует сообщение
        sent_second = send_habit_reminders()
        self.assertEqual(sent_second, 0)

        # Сдвигаем last_sent_at на 2 дня назад -> при periodicity=1 напоминание снова отправляется
        self.useful_habit.last_sent_at = timezone.now() - timedelta(days=2)
        self.useful_habit.save(update_fields=['last_sent_at'])
        sent_third = send_habit_reminders()
        self.assertEqual(sent_third, 1)
