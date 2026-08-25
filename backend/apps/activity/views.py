from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated

from apps.workspaces.utils import get_workspace_for_user

from .models import Activity
from .serializers import ActivitySerializer


class WorkspaceActivityListView(ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = ActivitySerializer

    @extend_schema(
        tags=["Activity"],
        parameters=[
            OpenApiParameter("event_type", str, description="Filter by event type"),
        ],
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        workspace = get_workspace_for_user(self.request.user, self.kwargs["workspace_pk"])
        qs = Activity.objects.filter(workspace=workspace).select_related("actor")
        event_type = self.request.query_params.get("event_type")
        if event_type:
            qs = qs.filter(event_type=event_type)
        return qs
