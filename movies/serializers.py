from rest_framework import serializers

from .models import Genre, Movie, Review, validate_release_year


class MovieSerializer(serializers.ModelSerializer):
    """Каталог (п. 1.2). Правила года и длительности — п. 12."""

    year = serializers.IntegerField(validators=[validate_release_year])
    duration_min = serializers.IntegerField(
        min_value=1,
        error_messages={"min_value": "Продолжительность должна быть положительной."},
    )
    genres = serializers.PrimaryKeyRelatedField(
        many=True, queryset=Genre.objects.all(), required=False
    )
    genre_names = serializers.SerializerMethodField()

    class Meta:
        model = Movie
        fields = (
            "id", "title", "genres", "genre_names", "year",
            "duration_min", "is_series", "archived",
        )

    def get_genre_names(self, obj):
        return [genre.name for genre in obj.genres.all()]


class ReviewSerializer(serializers.ModelSerializer):
    """Личные отзывы (п. 1.3). Оценка 1–10 — п. 2.1."""

    rating = serializers.IntegerField(
        min_value=1,
        max_value=10,
        error_messages={
            "min_value": "Оценка должна быть целым числом от 1 до 10.",
            "max_value": "Оценка должна быть целым числом от 1 до 10.",
            "invalid": "Оценка должна быть целым числом от 1 до 10.",
        },
    )
    owner = serializers.ReadOnlyField(source="owner.username")

    class Meta:
        model = Review
        fields = ("id", "movie", "owner", "rating", "text", "created_at")