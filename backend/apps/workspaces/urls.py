from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import WorkspaceMemberViewSet, WorkspaceViewSet

router = DefaultRouter()
router.register(r"", WorkspaceViewSet, basename="workspace")

member_list = WorkspaceMemberViewSet.as_view({"get": "list", "post": "create"})
member_detail = WorkspaceMemberViewSet.as_view(
    {"get": "retrieve", "patch": "partial_update", "delete": "destroy"}
)
member_leave = WorkspaceMemberViewSet.as_view({"post": "leave"})

urlpatterns = [
    path("", include(router.urls)),
    path(
        "<int:workspace_pk>/members/",
        member_list,
        name="workspace-members-list",
    ),
    path(
        "<int:workspace_pk>/members/leave/",
        member_leave,
        name="workspace-members-leave",
    ),
    path(
        "<int:workspace_pk>/members/<int:pk>/",
        member_detail,
        name="workspace-members-detail",
    ),
]
