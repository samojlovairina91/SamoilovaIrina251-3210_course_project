from rest_framework import serializers

from .models import Movie


class MovieSerializer(serializers.ModelSerializer):
    genre_names = serializers.SerializerMethodField()

    class Meta:
        model = Movie
        fields = ("id", "title", "genres", "genre_names", "year",
                  "duration_min", "is_series", "archived")

    def get_genre_names(self, obj):
        return [genre.name for genre in obj.genres.all()]