"""п. 12: правила года и продолжительности — в API и в базе данных."""
from datetime import date

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from movies.models import Movie

from .helpers import make_movie

User = get_user_model()


class MovieRulesApiTests(APITestCase):
    def setUp(self):
        self.staff = User.objects.create_user("admin", password="x", is_staff=True)
        self.client.force_authenticate(user=self.staff)
        self.year = date.today().year

    def post(self, **overrides):
        payload = {"title": "Новый", "year": 2000, "duration_min": 90, **overrides}
        return self.client.post("/api/movies/", payload, format="json")

    def test_valid_movie_is_created(self):
        self.assertEqual(self.post().status_code, 201)
        self.assertEqual(Movie.objects.count(), 1)

    def test_year_boundaries(self):
        self.assertEqual(self.post(year=1888).status_code, 201)
        self.assertEqual(self.post(year=self.year).status_code, 201)
        for bad_year in (1887, self.year + 1):
            response = self.post(year=bad_year)
            self.assertEqual(response.status_code, 400)
            self.assertIn("year", response.data)
        self.assertEqual(Movie.objects.count(), 2)

    def test_duration_must_be_positive(self):
        self.assertEqual(self.post(duration_min=1).status_code, 201)
        response = self.post(duration_min=0)
        self.assertEqual(response.status_code, 400)
        self.assertIn("duration_min", response.data)
        self.assertEqual(Movie.objects.count(), 1)

    def test_regular_user_cannot_create_movie(self):
        self.client.force_authenticate(user=User.objects.create_user("anna", password="x"))
        self.assertEqual(self.post().status_code, 403)
        self.assertEqual(Movie.objects.count(), 0)

    def test_database_constraints(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_movie("Старый", year=1800)
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_movie("Нулевой", duration_min=0)
        self.assertEqual(Movie.objects.count(), 0)
