from django.urls import path

from .views import WorkspaceActivityListView

urlpatterns = [
    path(
        "<int:workspace_pk>/activity/",
        WorkspaceActivityListView.as_view(),
        name="workspace-activity-list",
    ),
]
