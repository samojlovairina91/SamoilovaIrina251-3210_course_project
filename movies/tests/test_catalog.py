from rest_framework.test import APITestCase
from .helpers import make_movie

class CatalogAccessTests(APITestCase):
    def test_guest_can_read_list_and_detail(self):
        movie = make_movie("Солярис")
        self.assertEqual(self.client.get("/api/movies/").status_code, 200)
        response = self.client.get(f"/api/movies/{movie.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["title"], "Солярис")

    def test_unknown_id_returns_404(self):
        self.assertEqual(self.client.get("/api/movies/9999/").status_code, 404)