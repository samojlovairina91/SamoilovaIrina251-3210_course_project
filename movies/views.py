from rest_framework import viewsets
from rest_framework.permissions import AllowAny

from .models import Movie
from .serializers import MovieSerializer


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: читать может любой (п. 1.2)."""
    serializer_class = MovieSerializer
    queryset = Movie.objects.prefetch_related("genres")
    permission_classes = [AllowAny]