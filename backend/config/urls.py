"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.users.urls")),
    path("api/v1/workspaces/", include("apps.workspaces.urls")),
    path("api/v1/workspaces/", include("apps.projects.urls")),
    path("api/v1/workspaces/", include("apps.activity.urls")),
    path("api/v1/", include("apps.tasks.urls")),
    path("api/v1/", include("apps.comments.urls")),
    path("api/v1/", include("apps.notifications.urls")),
    # API documentation
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
