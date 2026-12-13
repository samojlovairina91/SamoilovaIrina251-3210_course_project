"""п. 8: ресурсы экспорта в Excel."""
from io import BytesIO

from django.test import TestCase
from openpyxl import load_workbook

from movies.models import Genre, Movie
from movies.resources import ActiveCatalogResource

from .helpers import make_movie
from django.contrib.auth import get_user_model
from movies.models import Review
from movies.resources import RatingsReportResource

User = get_user_model()


class ActiveCatalogExportTests(TestCase):
    def test_only_active_rows_with_readable_values(self):
        drama = Genre.objects.create(name="Драма")
        thriller = Genre.objects.create(name="Триллер")
        make_movie("Альфа", 2010, 100, genres=[drama, thriller])
        make_movie("Бета", 2011, 50, is_series=True)
        make_movie("Архив", 2000, 90, archived=True)

        dataset = ActiveCatalogResource().export()
        self.assertEqual(len(dataset), 2)
        rows = dataset.dict
        self.assertEqual(rows[0]["Название"], "Альфа")
        self.assertEqual(rows[0]["Тип"], "Фильм")
        self.assertEqual(set(rows[0]["Жанры"].split(", ")), {"Драма", "Триллер"})
        self.assertEqual(rows[1]["Тип"], "Сериал")

    def test_empty_export_has_headers(self):
        dataset = ActiveCatalogResource().export(queryset=Movie.objects.none())
        self.assertEqual(len(dataset), 0)
        self.assertIn("Название", dataset.headers)

    def test_xlsx_file_opens(self):
        make_movie("Альфа")
        content = ActiveCatalogResource().export().export("xlsx")
        sheet = load_workbook(BytesIO(content)).active
        self.assertEqual(sheet.cell(row=2, column=2).value, "Альфа")

class RatingsReportExportTests(TestCase):
    def test_only_reviewed_movies_with_average(self):
        anna = User.objects.create_user("anna", password="x")
        boris = User.objects.create_user("boris", password="x")
        top = make_movie("Лучший")
        make_movie("Без отзывов")
        Review.objects.create(movie=top, owner=anna, rating=10)
        Review.objects.create(movie=top, owner=boris, rating=8)

        rows = RatingsReportResource().export().dict
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Отзывов"], 2)
        self.assertEqual(rows[0]["Средняя оценка"], 9.0)