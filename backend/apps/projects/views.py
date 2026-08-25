from django.db.models import Count
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.activity.emitters import (
    emit_project_archived,
    emit_project_created,
    emit_project_updated,
)
from apps.workspaces.models import WorkspaceRole
from apps.workspaces.utils import assert_workspace_writable, get_workspace_for_user, require_membership

from .models import Project
from .serializers import ProjectCreateSerializer, ProjectSerializer, ProjectUpdateSerializer


@extend_schema_view(
    list=extend_schema(tags=["Projects"]),
    create=extend_schema(tags=["Projects"]),
    retrieve=extend_schema(tags=["Projects"]),
    partial_update=extend_schema(tags=["Projects"]),
)
class ProjectViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_workspace(self):
        if not hasattr(self, "_workspace"):
            self._workspace = get_workspace_for_user(
                self.request.user,
                self.kwargs["workspace_pk"],
            )
        return self._workspace

    def get_queryset(self):
        workspace = self.get_workspace()
        qs = Project.objects.filter(workspace=workspace).annotate(task_count=Count("tasks")).order_by("name")
        if self.action == "list" and self.request.query_params.get("include_archived") != "true":
            qs = qs.filter(is_archived=False)
        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return ProjectCreateSerializer
        if self.action in ("update", "partial_update"):
            return ProjectUpdateSerializer
        return ProjectSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["workspace"] = self.get_workspace()
        return context

    def list(self, request, *args, **kwargs):
        self.get_workspace()
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        project = serializer.save()
        emit_project_created(project, request.user)
        return Response(ProjectSerializer(project).data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        self.get_workspace()
        return super().retrieve(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace)
        project = self.get_object()
        if project.is_archived:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Archived projects cannot be modified.")
        serializer = ProjectUpdateSerializer(project, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        emit_project_updated(project, request.user)
        return Response(ProjectSerializer(project).data)

    @extend_schema(tags=["Projects"], request=None, responses={200: ProjectSerializer})
    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, workspace_pk=None, pk=None):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace, WorkspaceRole.ADMIN)
        project = self.get_object()
        project.is_archived = True
        project.save(update_fields=["is_archived", "updated_at"])
        emit_project_archived(project, request.user)
        return Response(ProjectSerializer(project).data)
