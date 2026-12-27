# Проект «КВАНТА ВОЛИ»

«КВАНТА ВОЛИ» — REST API бэкенд трекера полезных привычек по книге Джеймса Клира «Атомные привычки».  
Режим «ClearHabit» включает 3 принципа формирования привычек:

- **TwoMinute** — старт привычки за 2 минуты (правило 120 секунд).
- **HabitLoop** — петля привычки (триггер → действие → награда).
- **OnePercent** — фокус на регулярности без пропусков (периодичность не реже 1 раза в 7 дней).

## Технологический стек

* **Backend:** Python 3.10+, Django 5.x, Django REST Framework
* **База данных:** PostgreSQL
* **Авторизация и безопасность:** JWT (`djangorestframework-simplejwt`), CORS (`django-cors-headers`), разграничение
  прав доступа (`IsOwner`)
* **Фоновые задачи и интеграции:** Celery, Redis, `django-celery-beat`, Telegram Bot API (`requests`)
* **Документация и качество кода:** OpenAPI / Swagger / ReDoc (`drf-spectacular`), `coverage`, `flake8`, `isort`
* **Контейнеризация и CI/CD:** Docker, Docker Compose, Nginx, GitHub Actions

## Запуск через Docker

1. Клонируйте репозиторий: `git clone https://github.com/Yulianna-Aleeva/habit-tracker.git`
2. Создайте файл `.env` в корне проекта по шаблону [.env.template](.env.template).
3. Соберите образы и запустите все сервисы в фоновом режиме:
   ```sh
   docker compose up -d --build
   ```
4. При необходимости создайте суперпользователя:
   ```sh
   docker compose exec web python manage.py createsuperuser
   ```
5. Проект будет доступен по адресу `http://127.0.0.1` (Swagger UI — `http://127.0.0.1:8000/api/docs/`).
6. Для остановки контейнеров выполните `docker compose down`.

## Установка и запуск

1. Клонируйте репозиторий и перейдите в папку проекта:
   ```sh
   git clone https://github.com/Yulianna-Aleeva/habit-tracker.git
   cd habit-tracker
   ```
2. Установите зависимости и активируйте виртуальное окружение:
   ```sh
   poetry install
   poetry env activate
   ```
   *(Альтернативно через `pip`: создайте виртуальное окружение и выполните `pip install -r requirements.txt`).*
3. Создайте файл `.env` на основе [.env.template](.env.template) и заполните переменные окружения.
4. Примените миграции и создайте суперпользователя:
   ```sh
   python manage.py migrate
   python manage.py createsuperuser
   ```
5. Запустите сервер разработки:
   `python manage.py runserver`

## Переменные окружения (.env)

Шаблон переменных находится в файле [.env.template](.env.template):

* `SECRET_KEY`, `DEBUG` — секретный ключ и режим отладки Django.
* `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT` — параметры подключения к
  PostgreSQL.
* `REDIS_LOCATION` — адрес брокера сообщений и бэкенда результатов Redis (по умолчанию `redis://127.0.0.1:6379/1`).
* `CORS_ALLOWED_ORIGIN` — разрешённый домен фронтенда для CORS (по умолчанию `http://localhost:8000`).
* `TELEGRAM_BOT_TOKEN` — токен бота Telegram для отправки напоминаний.

## Запуск фоновых и периодических задач (Celery)

При запущенном сервере Redis выполните в отдельных терминалах:

`celery -A config worker -l INFO`
`celery -A config beat -l INFO`

*(На Windows для запуска воркера используйте пул `solo`: `celery -A config worker -l INFO --pool=solo`).*

## Особенности модели данных

Модель `Habit` содержит все поля из технического задания (пользователь, место, время, действие, признак приятной
привычки, связанная привычка, периодичность, вознаграждение, время выполнения в секундах, признак публичности), а также
служебное поле **`last_sent_at`** — оно фиксирует дату и время последней отправки напоминания и защищает пользователя от
повторных уведомлений в пределах заданной периодичности.

## Эндпоинты API

Базовый адрес локального сервера: `http://127.0.0.1:8000`

| Метод                           | Путь                        | Описание                                                                                       |
|:--------------------------------|:----------------------------|:-----------------------------------------------------------------------------------------------|
| `GET`                           | `/admin/`                   | Административная панель Django                                                                 |
| `GET`                           | `/api/schema/`              | Схема OpenAPI (YAML/JSON)                                                                      |
| `GET`                           | `/api/docs/`                | Интерактивная документация Swagger UI                                                          |
| `GET`                           | `/api/redoc/`               | Документация API в формате ReDoc                                                               |
| `POST`                          | `/api/users/register/`      | Регистрация нового пользователя                                                                |
| `POST`                          | `/api/users/token/`         | Получение пары JWT-токенов (`access` и `refresh`)                                              |
| `POST`                          | `/api/users/token/refresh/` | Обновление `access`-токена по `refresh`-токену                                                 |
| `GET`, `PUT`, `PATCH`           | `/api/users/profile/`       | Просмотр и обновление своего профиля (привязка `tg_chat_id`)                                   |
| `GET`, `POST`                   | `/api/habits/`              | Список привычек текущего пользователя (`limit`/`offset`, по 5 на страницу) и создание привычки |
| `GET`                           | `/api/habits/public/`       | Список публичных привычек (`is_public=True`, только чтение)                                    |
| `GET`, `PUT`, `PATCH`, `DELETE` | `/api/habits/<id>/`         | Просмотр, редактирование и удаление своей привычки                                             |

## Тестирование и качество кода

Обычный запуск тестов:

`python manage.py test`

Запуск тестов с замером покрытия (`coverage`):

```sh
coverage run --source='.' --omit='*/migrations/*,manage.py,config/*' manage.py test
coverage report -m
```

Проверка стиля кода (PEP 8):

`flake8`

## Деплой на сервер и CI/CD

Проект развёрнут на облачном сервере Ubuntu через Docker Compose и Nginx с автоматическим пайплайном GitHub Actions.

- **Сервер:** http://153.51.190.203/api/docs/
- **Архитектура:**
  - Nginx принимает трафик на порту 80, отдаёт статику и медиа, остальные запросы проксирует в контейнер Django.
  - Файрвол ufw открывает только порты 22, 80 и 443; контейнеры перезапускаются автоматически.
- **Автоматизация CI/CD:**
  - При каждом `push` и `pull_request` поднимаются сервисы PostgreSQL и Redis, выполняется проверка стиля кода (`flake8`), запускаются тесты и проверяется сборка Docker-образа.
  - После успешного прохождения проверок пайплайн подключается к серверу по SSH и перезапускает контейнеры.

## Лицензия

Этот проект лицензирован по [лицензии MIT](LICENSE.txt).
