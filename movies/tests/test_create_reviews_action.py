"""п. 13: POST /api/movies/{id}/create-reviews/ и общая валидация с POST /api/reviews/."""
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from movies.models import Review

from .helpers import make_movie

User = get_user_model()


class CreateReviewsActionTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("anna", password="x")
        self.movie = make_movie("Солярис")
        self.other_movie = make_movie("Сталкер")
        self.action_url = f"/api/movies/{self.movie.pk}/create-reviews/"

    def test_valid_post_creates_review_linked_to_movie_and_owner(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.action_url, {"rating": 9, "text": "Сильно"}, format="json")
        self.assertEqual(response.status_code, 201)
        review = Review.objects.get()
        self.assertEqual(review.movie, self.movie)
        self.assertEqual(review.owner, self.user)

    def test_movie_in_body_is_ignored(self):
        self.client.force_authenticate(user=self.user)
        body = {"rating": 9, "text": "", "movie": self.other_movie.pk}
        self.client.post(self.action_url, body, format="json")
        self.assertEqual(Review.objects.get().movie, self.movie)

    def test_both_endpoints_require_login(self):
        self.assertEqual(
            self.client.post(self.action_url, {"rating": 5}, format="json").status_code, 403
        )
        body = {"movie": self.movie.pk, "rating": 5}
        self.assertEqual(self.client.post("/api/reviews/", body, format="json").status_code, 403)
        self.assertEqual(Review.objects.count(), 0)

    def test_both_endpoints_reject_same_invalid_rating(self):
        self.client.force_authenticate(user=self.user)
        via_action = self.client.post(self.action_url, {"rating": 11, "text": ""}, format="json")
        via_post = self.client.post(
            "/api/reviews/", {"movie": self.movie.pk, "rating": 11, "text": ""}, format="json"
        )
        self.assertEqual(via_action.status_code, 400)
        self.assertEqual(via_post.status_code, 400)
        self.assertEqual(via_action.data["rating"], via_post.data["rating"])
        self.assertEqual(Review.objects.count(), 0)

    def test_unknown_movie_returns_404(self):
        self.client.force_authenticate(user=self.user)
        url = "/api/movies/9999/create-reviews/"
        response = self.client.post(url, {"rating": 5}, format="json")
        self.assertEqual(response.status_code, 404)
