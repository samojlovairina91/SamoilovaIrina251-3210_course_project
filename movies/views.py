from datetime import date
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import filters, mixins, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer
from .filters import apply_catalog_filters


class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог: читать может любой (п. 1.2)."""
    
    serializer_class = MovieSerializer
    queryset = Movie.objects.prefetch_related("genres").order_by("title", "id")
    
    # п. 5: поиск по названию
    filter_backends = [filters.SearchFilter]
    search_fields = ["title"]
    
    permission_classes = [AllowAny]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            queryset = apply_catalog_filters(queryset, self.request.query_params) # п. 4
        return queryset

    @action(methods=["GET"], detail=False)
    def recent(self, request):
        """Фильмы текущего года"""
        queryset = self.get_queryset().filter(year=date.today().year)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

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