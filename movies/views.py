from datetime import date

from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response

from .filters import apply_catalog_filters
from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer
class MovieViewSet(viewsets.ModelViewSet):
    """Каталог: читать может любой, создавать/менять — только сотрудник (п. 12)."""

    serializer_class = MovieSerializer
    queryset = Movie.objects.prefetch_related("genres").order_by("title", "id")
    filter_backends = [filters.SearchFilter]
    search_fields = ["title"]
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "recent"):
            return [AllowAny()]
        return [IsAdminUser()]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            queryset = apply_catalog_filters(queryset, self.request.query_params)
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
        return Review.objects.filter(owner=self.request.user).select_related("movie", "owner")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)