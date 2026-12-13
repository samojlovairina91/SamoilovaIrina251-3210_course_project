from rest_framework import mixins, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: читать может любой (п. 1.2)."""
    serializer_class = MovieSerializer
    queryset = Movie.objects.prefetch_related("genres").order_by("title", "id")
    permission_classes = [AllowAny]

class ReviewViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Личные отзывы: видны и удаляются только владельцем (п. 1.3)."""

    serializer_class = ReviewSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Пользователь берётся из request.user. Чужие отзывы в выборку не попадают.
        return Review.objects.filter(owner=self.request.user).select_related("movie", "owner")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)