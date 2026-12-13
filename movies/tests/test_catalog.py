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

class PaginationTests(APITestCase):
    def test_eleven_objects_split_10_and_1_with_unique_ids(self):
        for i in range(9):
            make_movie(f"Фильм {i}")
        make_movie("Дубль")
        make_movie("Дубль")  # одинаковые названия — разные id
        
        first = self.client.get("/api/movies/").data
        second = self.client.get("/api/movies/?page=2").data
        
        self.assertEqual(first["count"], 11)
        self.assertEqual(len(first["results"]), 10)
        self.assertEqual(len(second["results"]), 1)
        
        ids = [m["id"] for m in first["results"] + second["results"]]
        self.assertEqual(len(set(ids)), 11)