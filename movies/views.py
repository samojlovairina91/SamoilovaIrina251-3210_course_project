from datetime import date

from rest_framework import filters, mixins, status, viewsets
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
    filter_backends = [filters.SearchFilter]  # п. 5
    search_fields = ["title"]
    # Удаление из каталога — только через админку.
    http_method_names = ["get", "post", "put", "patch", "head", "options"]

    def get_permissions(self):
        if self.action in ("list", "retrieve", "recent"):
            return [AllowAny()]
        if self.action == "create_reviews":
            return [IsAuthenticated()] # <--- Права для нового действия
        return [IsAdminUser()]

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.action == "list":
            queryset = apply_catalog_filters(queryset, self.request.query_params)  # п. 4
        return queryset

    # п. 6: GET /api/movies/recent/ — фильмы текущего года
    @action(methods=["GET"], detail=False)
    def recent(self, request):
        """Фильмы текущего года"""
        queryset = self.get_queryset().filter(year=date.today().year)
        page = self.paginate_queryset(queryset)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    # п. 13: POST /api/movies/7/create-reviews/ — отзыв о фильме с id из адреса
    @action(methods=["POST"], detail=True, url_path="create-reviews")
    def create_reviews(self, request, pk=None):
        """Создать отзыв о фильме (movie берётся из URL)"""
        movie = self.get_object()  # неизвестный id даёт 404
        payload = dict(request.data.items()) if isinstance(request.data, dict) else {}
        payload["movie"] = movie.pk  # movie из тела запроса игнорируется
        # Тот же сериализатор и те же права, что и у POST /api/reviews/
        serializer = ReviewSerializer(data=payload, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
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