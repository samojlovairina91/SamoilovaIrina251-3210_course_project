from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from import_export.formats import base_formats
from simple_history.admin import SimpleHistoryAdmin

from .models import Genre, Movie, Review
from .resources import ActiveCatalogResource, RatingsReportResource


class ReviewInline(admin.TabularInline):
    """Сценарий 5: правка отзывов прямо на странице фильма."""
    model = Review
    extra = 0
    fields = ("owner", "rating", "text", "created_at")
    readonly_fields = ("created_at",)
    raw_id_fields = ("owner",)


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name", "movies_total")
    search_fields = ("name",)

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(movies_total_db=Count("movies"))

    @admin.display(description="Фильмов", ordering="movies_total_db")
    def movies_total(self, obj):
        return obj.movies_total_db


@admin.register(Movie)
class MovieAdmin(ExportMixin, SimpleHistoryAdmin):
    # Сценарий 1: увидеть в таблице главное, не открывая карточку
    list_display = ("title", "year", "kind_label", "duration_min", "reviews_total", "archived")
    # Сценарий 2: найти фильм по части названия
    search_fields = ("title",)
    # Сценарий 3: отфильтровать по типу, статусу, жанру, году
    list_filter = ("is_series", "archived", "genres", "year")
    # Сценарий 4: поля карточки сгруппированы по смыслу
    fieldsets = (
        ("Основное", {"fields": ("title", "genres")}),
        ("Параметры", {"fields": ("year", "duration_min", "is_series")}),
        ("Статус в каталоге", {"fields": ("archived",)}),
    )
    filter_horizontal = ("genres",)
    # Сценарий 5: связанные записи на странице объекта
    inlines = [ReviewInline]
    actions = ["send_to_archive"]

    # п. 7: какие поля показывать в таблице истории
    history_list_display = ["year", "duration_min", "archived"]

    # п. 8: настройки экспорта
    resource_classes = [ActiveCatalogResource, RatingsReportResource]
    formats = [base_formats.XLSX]
    export_formats = [base_formats.XLSX]

    def get_queryset(self, request):
        queryset = super().get_queryset(request)
        return queryset.annotate(reviews_total_db=Count("reviews", distinct=True))

    def get_export_queryset(self, request):
        # п. 8: выгружаются строки, отобранные поиском и фильтрами списка;
        # жанры подгружаются заранее, чтобы не делать запрос на каждую строку
        return super().get_export_queryset(request).prefetch_related("genres")

    @admin.display(description="Отзывов", ordering="reviews_total_db")
    def reviews_total(self, obj):
        return obj.reviews_total_db

    @admin.display(description="Тип", ordering="is_series")
    def kind_label(self, obj):
        return "Сериал" if obj.is_series else "Фильм"

    @admin.action(description="Отправить выбранные записи в архив")
    def send_to_archive(self, request, queryset):
        updated = 0
        for movie in queryset:
            movie.archived = True
            movie.save()
            updated += 1
        self.message_user(request, f"В архив отправлено записей: {updated}.")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("movie", "owner", "rating", "created_at")
    list_filter = ("rating",)
    search_fields = ("movie__title", "owner__username")
    raw_id_fields = ("movie", "owner")