"""Модели каталога фильмов и сериалов и личных отзывов (п. 1.1)."""
from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from simple_history.models import HistoricalRecords

MIN_RELEASE_YEAR = 1888


def validate_release_year(value):
    current_year = date.today().year
    if value < MIN_RELEASE_YEAR or value > current_year:
        raise ValidationError(
            f"Год выпуска должен быть от {MIN_RELEASE_YEAR} до {current_year}."
        )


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
    year = models.PositiveSmallIntegerField("Год выпуска", validators=[validate_release_year])
    duration_min = models.PositiveIntegerField(
        "Продолжительность, мин",
        validators=[MinValueValidator(1, message="Продолжительность должна быть положительной.")],
    )
    is_series = models.BooleanField("Сериал", default=False)
    archived = models.BooleanField("В архиве", default=False)
    history = HistoricalRecords()

    class Meta:
        ordering = ["title", "id"]
        verbose_name = "Фильм / сериал"
        verbose_name_plural = "Фильмы и сериалы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(year__gte=MIN_RELEASE_YEAR), name="movie_year_gte_1888"
            ),
            models.CheckConstraint(
                condition=models.Q(duration_min__gt=0), name="movie_duration_positive"
            ),
        ]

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
    rating = models.PositiveSmallIntegerField(
        "Оценка", validators=[MinValueValidator(1), MaxValueValidator(10)]
    )
    text = models.TextField("Текст", blank=True)
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "Отзыв"
        verbose_name_plural = "Отзывы"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__range=(1, 10)), name="review_rating_1_to_10"
            ),
        ]

    def __str__(self):
        return f"{self.owner} → {self.movie.title}: {self.rating}/10"