"""п. 11: два запроса с Q-объектами."""
from datetime import date

from django.test import TestCase

from movies.queries import feature_films_or_new_series, series_or_current_year_premieres

from .helpers import make_movie


class QueryOneTests(TestCase):
    def test_films_90_or_new_series_except_archived(self):
        long_film = make_movie("Длинный фильм", 2000, 120)
        new_series = make_movie("Новый сериал", 2022, 50, is_series=True)
        short_film = make_movie("Короткий фильм", 2000, 80)
        old_series = make_movie("Старый сериал", 2019, 50, is_series=True)
        archived_film = make_movie("Архивный фильм", 2000, 130, archived=True)
        archived_series = make_movie("Архивный сериал", 2023, 50, is_series=True, archived=True)

        result = set(feature_films_or_new_series())
        self.assertEqual(result, {long_film, new_series})
        for excluded in (short_film, old_series, archived_film, archived_series):
            self.assertNotIn(excluded, result)


class QueryTwoTests(TestCase):
    def test_series_or_current_year_premieres_in_period_except_short(self):
        current = date.today().year
        series = make_movie("Сериал", 2015, 45, is_series=True)
        premiere = make_movie("Премьера", current, 105)
        short_premiere = make_movie("Короткая премьера", current, 20)
        old_film = make_movie("Старый фильм", 2012, 100)
        out_of_period = make_movie("Сериал вне периода", 1999, 45, is_series=True)

        result = set(series_or_current_year_premieres(2010, current))
        self.assertEqual(result, {series, premiere})
        for excluded in (short_premiere, old_film, out_of_period):
            self.assertNotIn(excluded, result)