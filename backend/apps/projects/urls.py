from django.urls import path

from .views import ProjectViewSet

project_list = ProjectViewSet.as_view({"get": "list", "post": "create"})
project_detail = ProjectViewSet.as_view({"get": "retrieve", "patch": "partial_update"})
project_archive = ProjectViewSet.as_view({"post": "archive"})

urlpatterns = [
    path("<int:workspace_pk>/projects/", project_list, name="project-list"),
    path("<int:workspace_pk>/projects/<int:pk>/", project_detail, name="project-detail"),
    path(
        "<int:workspace_pk>/projects/<int:pk>/archive/",
        project_archive,
        name="project-archive",
    ),
]
