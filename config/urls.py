from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("movies.urls")),
    # Страницы входа/выхода для SessionAuthentication (форма DRF).
    path("api-auth/", include("rest_framework.urls")),
]
