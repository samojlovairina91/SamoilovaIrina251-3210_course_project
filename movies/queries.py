"""п. 11: два сложных запроса на Q-объектах (& — И, | — ИЛИ, ~ — НЕ)."""
from datetime import date

from django.db.models import Q

from .models import Movie

SHORT_LIMIT_MIN = 40  # короче этого — «короткая работа»


def feature_films_or_new_series():
    """Фильмы от 90 минут ИЛИ сериалы, вышедшие после 2020 года, кроме архивных."""
    long_film = Q(is_series=False) & Q(duration_min__gte=90)
    new_series = Q(is_series=True) & Q(year__gt=2020)
    return Movie.objects.filter((long_film | new_series) & ~Q(archived=True))


def series_or_current_year_premieres(year_from, year_to, short_limit=SHORT_LIMIT_MIN):
    """Сериалы ИЛИ премьеры текущего года за период [year_from, year_to],
    кроме коротких работ (короче short_limit минут)."""
    current_year = date.today().year
    kind = Q(is_series=True) | Q(year=current_year)
    period = Q(year__range=(year_from, year_to))
    return Movie.objects.filter((kind & period) & ~Q(duration_min__lt=short_limit))