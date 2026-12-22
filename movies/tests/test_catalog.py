from rest_framework.test import APITestCase
from .helpers import make_movie
from movies.models import Genre
from datetime import date

class CatalogAccessTests(APITestCase):
    def test_guest_can_read_list_and_detail(self):
        movie = make_movie("Солярис")
        self.assertEqual(self.client.get("/api/movies/").status_code, 200)
        response = self.client.get(f"/api/movies/{movie.pk}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["title"], "Солярис")

    def test_unknown_id_returns_404(self):
        self.assertEqual(self.client.get("/api/movies/9999/").status_code, 404)

    def test_guest_cannot_write_catalog(self):
        payload = {"title": "X", "year": 2000, "duration_min": 90}
        self.assertEqual(
            self.client.post("/api/movies/", payload, format="json").status_code,
            403,
        )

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

class FilterTests(APITestCase):
    def setUp(self):
        self.drama = Genre.objects.create(name="Драма")
        self.comedy = Genre.objects.create(name="Комедия")
        self.a = make_movie("A", 2020, 120, False, False, [self.drama])
        self.b = make_movie("B", 2020, 80, True, False, [self.comedy])
        self.c = make_movie("C", 2015, 100, False, True, [self.drama])

    def titles(self, query):
        response = self.client.get(f"/api/movies/?{query}")
        self.assertEqual(response.status_code, 200)
        return [m["title"] for m in response.data["results"]]

    def test_genre(self):
        self.assertEqual(self.titles(f"genre={self.drama.pk}"), ["A", "C"])

    def test_year(self):
        self.assertEqual(self.titles("year=2020"), ["A", "B"])

    def test_min_duration(self):
        self.assertEqual(self.titles("min_duration=100"), ["A", "C"])

    def test_is_series(self):
        self.assertEqual(self.titles("is_series=true"), ["B"])
        self.assertEqual(self.titles("is_series=false"), ["A", "C"])

    def test_archived(self):
        self.assertEqual(self.titles("archived=false"), ["A", "B"])

    def test_combination_of_two(self):
        self.assertEqual(self.titles(f"genre={self.drama.pk}&archived=false"), ["A"])

    def test_no_matches_returns_200_and_empty_results(self):
        response = self.client.get("/api/movies/?year=1900")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])

    def test_invalid_value_returns_400(self):
        self.assertEqual(self.client.get("/api/movies/?year=abc").status_code, 400)

class SearchTests(APITestCase):
    def test_search_finds_part_of_title_and_skips_others(self):
        make_movie("Солярис")
        make_movie("Сталкер")
        response = self.client.get("/api/movies/?search=Соляр")
        self.assertEqual([m["title"] for m in response.data["results"]], ["Солярис"])

class RecentActionTests(APITestCase):
    def test_recent_returns_only_current_year(self):
        year = date.today().year
        make_movie("Новинка", year)
        make_movie("Старое", year - 3)
        response = self.client.get("/api/movies/recent/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([m["title"] for m in response.data["results"]], ["Новинка"])