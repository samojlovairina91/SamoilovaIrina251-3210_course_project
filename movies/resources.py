"""п. 8 и п. 14: выгрузка каталога в Excel через django-import-export."""
from import_export import fields, resources

from .models import Movie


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