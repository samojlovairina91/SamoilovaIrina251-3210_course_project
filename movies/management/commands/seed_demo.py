"""Демонстрационные данные: жанры, 16 фильмов/сериалов, пользователи и отзывы.

Команда идемпотентна: повторный запуск не создаёт дубликатов.
На чистой базе id жанров 1–5 и id фильмов 1–16 совпадают с README.
"""
from datetime import date

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from movies.models import Genre, Movie, Review

GENRES = ["Драма", "Фантастика", "Комедия", "Триллер", "Документальный"]

CURRENT_YEAR = date.today().year

# (название, год, минут, сериал, архив, жанры)
MOVIES = [
    ("Солярис", 1972, 167, False, False, ["Фантастика", "Драма"]),
    ("Солярис", 2002, 99, False, False, ["Фантастика", "Драма"]),
    ("Сталкер", 1979, 162, False, False, ["Фантастика", "Драма"]),
    ("Интерстеллар", 2014, 169, False, False, ["Фантастика", "Драма"]),
    ("Во все тяжкие", 2008, 47, True, False, ["Драма", "Триллер"]),
    ("Дом Дракона", 2022, 60, True, False, ["Фантастика", "Драма"]),
    ("Игра в кальмара", 2021, 55, True, False, ["Триллер", "Драма"]),
    ("Бумажный дом", 2017, 70, True, True, ["Триллер"]),
    ("Короткая встреча", 2020, 25, False, False, ["Драма"]),
    ("Операция «Ы»", 1965, 95, False, False, ["Комедия"]),
    ("Бриллиантовая рука", 1968, 94, False, False, ["Комедия"]),
    ("Дюна: Часть вторая", 2024, 166, False, False, ["Фантастика"]),
    (f"Премьера {CURRENT_YEAR}", CURRENT_YEAR, 105, False, False, ["Триллер"]),
    (f"Короткометражка {CURRENT_YEAR}", CURRENT_YEAR, 20, False, False, ["Комедия"]),
    ("Планета Земля", 2006, 50, True, False, ["Документальный"]),
    ("Старый хит", 1990, 120, False, True, ["Драма"]),
]

PASSWORD = "demo12345"


class Command(BaseCommand):
    help = "Создаёт демонстрационные данные и тестовых пользователей"

    def handle(self, *args, **options):
        User = get_user_model()

        genres = {name: Genre.objects.get_or_create(name=name)[0] for name in GENRES}

        movies = []
        for title, year, minutes, is_series, archived, genre_names in MOVIES:
            movie, created = Movie.objects.get_or_create(
                title=title,
                year=year,
                defaults={
                    "duration_min": minutes,
                    "is_series": is_series,
                    "archived": archived,
                },
            )
            if created:
                movie.genres.set([genres[name] for name in genre_names])
            movies.append(movie)

        admin, created = User.objects.get_or_create(
            username="admin", defaults={"is_staff": True, "is_superuser": True}
        )
        if created:
            admin.set_password(PASSWORD)
            admin.save()
        users = {}
        for username in ("anna", "boris"):
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(PASSWORD)
                user.save()
            users[username] = user

        if not Review.objects.exists():
            Review.objects.create(movie=movies[0], owner=users["anna"], rating=10, text="Шедевр")
            Review.objects.create(movie=movies[2], owner=users["anna"], rating=9, text="Глубоко")
            Review.objects.create(movie=movies[0], owner=users["boris"], rating=8, text="Медленно")
            Review.objects.create(movie=movies[4], owner=users["boris"], rating=9, text="Сильно")

        self.stdout.write(self.style.SUCCESS("Демо-данные готовы."))
        self.stdout.write(f"Пользователи: admin, anna, boris. Пароль у всех: {PASSWORD}")
