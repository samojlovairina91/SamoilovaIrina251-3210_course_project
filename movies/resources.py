"""п. 8 и п. 14: выгрузка каталога в Excel через django-import-export."""
from import_export import fields, resources

from .models import Movie
from django.db.models import Avg, Count


class MovieColumnsMixin:
    """Общие методы dehydrate_<поле>: значения колонок «для людей»."""

    def dehydrate_genres(self, movie):
        # вместо списка id жанров — названия через запятую
        return ", ".join(genre.name for genre in movie.genres.all())

    def dehydrate_kind(self, movie):
        # вместо True/False — подпись словами
        return "Сериал" if movie.is_series else "Фильм"


class ActiveCatalogResource(MovieColumnsMixin, resources.ModelResource):
    id = fields.Field(attribute="id", column_name="ID")
    title = fields.Field(attribute="title", column_name="Название")
    kind = fields.Field(column_name="Тип")
    genres = fields.Field(column_name="Жанры")
    year = fields.Field(attribute="year", column_name="Год выпуска")
    duration_min = fields.Field(attribute="duration_min", column_name="Длительность, мин")

    class Meta:
        model = Movie
        fields = ("id", "title", "kind", "genres", "year", "duration_min")
        export_order = ("id", "title", "kind", "genres", "year", "duration_min")

    def export(self, queryset=None, *args, **kwargs):
        if queryset is None:
            queryset = self.get_queryset()
        # Какие строки попадают в файл: только неархивные
        queryset = (
            queryset.filter(archived=False).prefetch_related("genres").order_by("title", "id")
        )
        return super().export(queryset, *args, **kwargs)

class RatingsReportResource(MovieColumnsMixin, resources.ModelResource):
    id = fields.Field(attribute="id", column_name="ID")
    title = fields.Field(attribute="title", column_name="Название")
    kind = fields.Field(column_name="Тип")
    year = fields.Field(attribute="year", column_name="Год выпуска")
    reviews_count = fields.Field(column_name="Отзывов")
    avg_rating = fields.Field(column_name="Средняя оценка")

    class Meta:
        model = Movie
        fields = ("id", "title", "kind", "year", "reviews_count", "avg_rating")
        export_order = ("id", "title", "kind", "year", "reviews_count", "avg_rating")

    def dehydrate_reviews_count(self, movie):
        return movie.export_reviews

    def dehydrate_avg_rating(self, movie):
        # вычисляемая колонка: среднее, округлённое до сотых
        return round(movie.export_avg, 2) if movie.export_avg is not None else ""

    def export(self, queryset=None, *args, **kwargs):
        if queryset is None:
            queryset = self.get_queryset()
        # Только неархивные записи, у которых есть хотя бы один отзыв
        queryset = (
            queryset.filter(archived=False)
            .annotate(
                export_reviews=Count("reviews", distinct=True),
                export_avg=Avg("reviews__rating"),
            )
            .filter(export_reviews__gt=0)
            .order_by("-export_avg", "title", "id")
        )
        return super().export(queryset, *args, **kwargs)