"""Модели каталога фильмов и сериалов и личных отзывов (п. 1.1)."""
from django.conf import settings
from django.db import models


class Genre(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Жанр"
        verbose_name_plural = "Жанры"

    def __str__(self):
        return self.name


class Movie(models.Model):
    title = models.CharField("Название", max_length=255)
    genres = models.ManyToManyField(Genre, related_name="movies", blank=True, verbose_name="Жанры")
    year = models.PositiveSmallIntegerField("Год выпуска")
    duration_min = models.PositiveIntegerField("Продолжительность, мин")
    is_series = models.BooleanField("Сериал", default=False)
    archived = models.BooleanField("В архиве", default=False)

    class Meta:
        # п. 3: постоянный порядок; id делает порядок однозначным при одинаковых названиях
        ordering = ["title", "id"]
        verbose_name = "Фильм / сериал"
        verbose_name_plural = "Фильмы и сериалы"

    def __str__(self):
        kind = "сериал" if self.is_series else "фильм"
        return f"{self.title} ({self.year}, {kind})"


class Review(models.Model):
    movie = models.ForeignKey(
        Movie, on_delete=models.PROTECT, related_name="reviews", verbose_name="Фильм"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Автор",
    )
    rating = models.PositiveSmallIntegerField("Оценка")
    text = models.TextField("Текст", blank=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"{self.owner} → {self.movie.title}: {self.rating}/10"