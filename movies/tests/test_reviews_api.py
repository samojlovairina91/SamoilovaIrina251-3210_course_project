"""п. 1.3 и п. 2.2: четыре обязательных сценария + удаление."""
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from movies.models import Review

from .helpers import make_movie

User = get_user_model()


class ReviewApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("anna", password="pass12345")
        self.other = User.objects.create_user("boris", password="pass12345")
        self.movie = make_movie("Солярис")

    def test_valid_post_creates_review_with_owner(self):
        self.client.force_authenticate(user=self.user)
        payload = {"movie": self.movie.pk, "rating": 10, "text": "Точный финал"}
        response = self.client.post("/api/reviews/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Review.objects.count(), 1)
        review = Review.objects.get()
        self.assertEqual(review.owner, self.user)
        self.assertEqual(review.movie, self.movie)

    def test_rating_boundaries(self):
        self.client.force_authenticate(user=self.user)
        payload = {"movie": self.movie.pk, "rating": 10, "text": "Отзыв"}
        ok = self.client.post("/api/reviews/", payload, format="json")
        self.assertEqual(ok.status_code, 201)

        payload["rating"] = 11
        bad = self.client.post("/api/reviews/", payload, format="json")
        self.assertEqual(bad.status_code, 400)
        self.assertIn("rating", bad.data)
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 10)

    def test_lower_boundary_one_ok_zero_rejected(self):
        self.client.force_authenticate(user=self.user)
        payload = {"movie": self.movie.pk, "rating": 1, "text": ""}
        self.assertEqual(self.client.post("/api/reviews/", payload, format="json").status_code, 201)
        payload["rating"] = 0
        bad = self.client.post("/api/reviews/", payload, format="json")
        self.assertEqual(bad.status_code, 400)
        self.assertIn("rating", bad.data)
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.get().rating, 1)

    def test_post_without_login_is_rejected(self):
        payload = {"movie": self.movie.pk, "rating": 7, "text": "Без входа"}
        response = self.client.post("/api/reviews/", payload, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

    def test_list_returns_only_own_reviews(self):
        mine = Review.objects.create(movie=self.movie, owner=self.user, rating=8, text="Мой")
        Review.objects.create(movie=self.movie, owner=self.other, rating=3, text="Чужой")
        self.client.force_authenticate(user=self.user)
        response = self.client.get("/api/reviews/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data["results"]], [mine.pk])
        self.assertEqual(Review.objects.count(), 2)

    def test_list_without_login_is_rejected(self):
        self.assertEqual(self.client.get("/api/reviews/").status_code, 403)

    def test_delete_own_review_returns_204(self):
        review = Review.objects.create(movie=self.movie, owner=self.user, rating=5, text="")
        self.client.force_authenticate(user=self.user)
        self.assertEqual(self.client.delete(f"/api/reviews/{review.pk}/").status_code, 204)
        self.assertEqual(Review.objects.count(), 0)

    def test_delete_foreign_review_is_rejected(self):
        review = Review.objects.create(movie=self.movie, owner=self.other, rating=5, text="")
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(f"/api/reviews/{review.pk}/")
        self.assertIn(response.status_code, (403, 404))
        self.assertEqual(Review.objects.count(), 1)
