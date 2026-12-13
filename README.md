# Каталог фильмов и сериалов — курсовая работа по серверной разработке

Вариант 01 «Фильмы и сериалы». Заявленная оценка: **4** (пункты 1–14).
Репозиторий: https://github.com/samojlovairina91/SamoilovaIrina251-3210_course_project


## Версии

- Python 3.13
- Django 5.2 (LTS)
- Django REST framework 3.16
- django-simple-history 3.8+, django-import-export 4.3+, openpyxl

## Установка и запуск

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # демо-данные и тестовые пользователи
python manage.py runserver
python manage.py test             # тесты
```

После запуска: http://127.0.0.1:8000/api/movies/ и админка http://127.0.0.1:8000/admin/.

## Пользователи и данные

`python manage.py seed_demo` создаёт 5 жанров, 16 фильмов и
сериалов, 4 отзыва и пользователей. Пароль у всех: `demo12345`.

| Логин | Роль |
|---|---|
| `admin` | сотрудник и суперпользователь (админка, запись в каталог) |
| `anna`, `boris` | обычные пользователи |

Вход в браузере: http://127.0.0.1:8000/api-auth/login/ 

## Два основных запроса

Успех. Войдите как `anna`:

```bash
curl -u anna:demo12345 -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Content-Type: application/json" \
  -d '{"movie": 1, "rating": 10, "text": "Точный финал"}'
```

Ожидаю `201 Created` и JSON с `"owner": "anna"`, `"rating": 10`.

Ошибка бизнес-правила (оценка вне диапазона):

```bash
curl -u anna:demo12345 -X POST http://127.0.0.1:8000/api/reviews/ \
  -H "Content-Type: application/json" \
  -d '{"movie": 1, "rating": 11, "text": "Слишком много"}'
```

Ожидаю `400 Bad Request`: `{"rating": ["Оценка должна быть целым числом от 1 до 10."]}`,
число отзывов не меняется.

## Проверки по пунктам задания (оценка «4»)

| Пункт | Что выполнить | Ожидаю |
|---|---|---|
| 1.1 | `python manage.py showmigrations movies` | `[X] 0001_initial` |
| 1.2 | `GET /api/movies/`, `GET /api/movies/1/` без входа; `GET /api/movies/9999/` | 200, 200, 404; `POST /api/movies/` гостем — 403 |
| 1.3 | Войти как anna: `POST /api/reviews/`, `GET /api/reviews/`, `DELETE /api/reviews/{id}/` | 201, 200 (только свои), 204. Без входа — 403. Чужой отзыв — 404, не удаляется |
| 2.1 | rating 10, затем 11 | 201, затем 400 с полем `rating` |
| 2.2 | `python manage.py test movies.tests.test_reviews_api` | все тесты OK |
| 3 | `GET /api/movies/` и `GET /api/movies/?page=2` | 10 объектов, затем 6 |
| 4 | `?genre=2`, `?year=2020`, `?min_duration=90`, `?is_series=true`, `?archived=false`; комбинация `?genre=1&archived=false`; пустой `?year=1900` | подходящие записи; пустой — 200 и `"results": []` |
| 5 | `GET /api/movies/?search=Соляр` | два «Солярис», остальных нет |
| 6 | `GET /api/movies/recent/` | только фильмы текущего года |
| 7 | В админке измените год фильма, откройте «История» (`/admin/movies/movie/1/history/`) | видны старое и новое значения |
| 8 | Админка → Фильмы и сериалы → «Экспорт» → XLSX | скачивается файл с заголовками |
| 9 | Админка: список, поиск, фильтры, карточка с fieldsets, отзывы внутри карточки | см. отчёт |
| 11 | `python manage.py shell`, затем `from movies.queries import *` | см. отчёт, п. 11 |
| 12 | Войти как admin: `POST /api/movies/` с годом 1887 и 2000 (`duration_min`: 0 и 90) | 400, затем 201 |
| 13 | `POST /api/movies/1/create-reviews/` `{"rating": 9, "text": "Сильно"}` | 201, `movie=1`, владелец — вы |
| 14 | В окне экспорта выберите ресурс «ActiveCatalogResource» или «RatingsReportResource» | файлы с русскими колонками |

## Структура

```
config/              настройки и корневые адреса
movies/models.py     Genre, Movie, Review
movies/serializers.py, views.py, urls.py, filters.py
movies/queries.py    запросы с Q (п. 11)
movies/resources.py  выгрузка в Excel (п. 8, 14)
movies/admin.py      админка (п. 9)
movies/tests/        тесты
```
