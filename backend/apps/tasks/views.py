from django.db.models import Q
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.activity.emitters import (
    emit_task_archived,
    emit_task_assigned,
    emit_task_created,
    emit_task_priority_changed,
    emit_task_reordered,
    emit_task_status_changed,
    emit_task_unassigned,
    emit_task_updated,
)
from apps.workspaces.models import WorkspaceMembership, WorkspaceRole
from apps.workspaces.utils import assert_workspace_writable, require_membership

from .models import Task, TaskPriority, TaskStatus
from .serializers import (
    ALLOWED_ORDERING_FIELDS,
    TaskCreateSerializer,
    TaskReorderSerializer,
    TaskSerializer,
    TaskUpdateSerializer,
)


@extend_schema_view(
    list=extend_schema(
        tags=["Tasks"],
        parameters=[
            OpenApiParameter("workspace", int, description="Filter by workspace ID"),
            OpenApiParameter("project", int, description="Filter by project ID"),
            OpenApiParameter("status", str, description="Filter by status"),
            OpenApiParameter("priority", str, description="Filter by priority"),
            OpenApiParameter("assignee", int, description="Filter by assignee user ID"),
            OpenApiParameter("search", str, description="Search title and description"),
            OpenApiParameter("ordering", str, description="Order by field (e.g. -created_at)"),
            OpenApiParameter("include_archived", str, description="Include archived tasks (true/false)"),
        ],
    ),
    create=extend_schema(tags=["Tasks"]),
    retrieve=extend_schema(tags=["Tasks"]),
    partial_update=extend_schema(tags=["Tasks"]),
    destroy=extend_schema(tags=["Tasks"]),
)
class TaskViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        member_workspace_ids = WorkspaceMembership.objects.filter(user=user).values_list(
            "workspace_id", flat=True
        )
        qs = (
            Task.objects.filter(project__workspace_id__in=member_workspace_ids)
            .select_related("project", "project__workspace", "reporter", "assignee")
        )

        params = self.request.query_params

        workspace_id = params.get("workspace")
        if workspace_id:
            qs = qs.filter(project__workspace_id=workspace_id)

        project_id = params.get("project")
        if project_id:
            qs = qs.filter(project_id=project_id)

        status_filter = params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)

        priority_filter = params.get("priority")
        if priority_filter:
            qs = qs.filter(priority=priority_filter)

        assignee_id = params.get("assignee")
        if assignee_id:
            qs = qs.filter(assignee_id=assignee_id)

        search = params.get("search", "").strip()
        if search:
            qs = qs.filter(Q(title__icontains=search) | Q(description__icontains=search))

        if params.get("include_archived") != "true":
            qs = qs.filter(is_archived=False, project__is_archived=False, project__workspace__is_archived=False)

        ordering = params.get("ordering", "position")
        if ordering not in ALLOWED_ORDERING_FIELDS:
            ordering = "position"
        qs = qs.order_by(ordering, "-created_at")

        return qs

    def get_object(self):
        obj = super().get_object()
        user = self.request.user
        if not WorkspaceMembership.objects.filter(
            workspace_id=obj.project.workspace_id,
            user=user,
        ).exists():
            raise NotFound("Resource not found.")
        return obj

    def get_serializer_class(self):
        if self.action == "create":
            return TaskCreateSerializer
        if self.action in ("update", "partial_update"):
            return TaskUpdateSerializer
        if self.action == "reorder":
            return TaskReorderSerializer
        return TaskSerializer

    def _ensure_writable(self, task: Task) -> None:
        workspace = task.project.workspace
        assert_workspace_writable(workspace)
        if task.project.is_archived:
            raise PermissionDenied("Archived projects cannot be modified.")
        if task.is_archived:
            raise PermissionDenied("Archived tasks cannot be modified.")

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        task = serializer.save()
        task = self.get_queryset().get(pk=task.pk)
        emit_task_created(task, request.user)
        if task.assignee_id:
            emit_task_assigned(task, request.user, task.assignee_id)
        return Response(TaskSerializer(task).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        task = self.get_object()
        self._ensure_writable(task)
        require_membership(request.user, task.project.workspace)
        old_status = task.status
        old_priority = task.priority
        old_assignee_id = task.assignee_id
        serializer = TaskUpdateSerializer(task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        task.refresh_from_db()

        changed = False
        if old_status != task.status:
            emit_task_status_changed(task, request.user, old_status)
            changed = True
        if old_priority != task.priority:
            emit_task_priority_changed(task, request.user, old_priority)
            changed = True
        if old_assignee_id != task.assignee_id:
            if task.assignee_id:
                emit_task_assigned(task, request.user, task.assignee_id)
            else:
                emit_task_unassigned(task, request.user, old_assignee_id)
            changed = True
        if not changed:
            emit_task_updated(task, request.user)

        return Response(TaskSerializer(task).data)

    def destroy(self, request, *args, **kwargs):
        task = self.get_object()
        workspace = task.project.workspace
        assert_workspace_writable(workspace)
        membership = require_membership(request.user, workspace)
        if membership.role == WorkspaceRole.MEMBER and task.reporter_id != request.user.id:
            raise PermissionDenied("You do not have permission to perform this action.")
        task.is_archived = True
        task.save(update_fields=["is_archived", "updated_at"])
        emit_task_archived(task, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(tags=["Tasks"], request=TaskReorderSerializer, responses={200: TaskSerializer})
    @action(detail=True, methods=["post"], url_path="reorder")
    def reorder(self, request, pk=None):
        task = self.get_object()
        self._ensure_writable(task)
        require_membership(request.user, task.project.workspace)
        serializer = TaskReorderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_position = serializer.validated_data["position"]

        project_tasks = Task.objects.filter(project=task.project, is_archived=False).exclude(pk=task.pk)
        task.position = new_position
        task.save(update_fields=["position", "updated_at"])

        for index, other in enumerate(project_tasks.order_by("position", "created_at")):
            pos = index + 1 if index + 1 < new_position else index + 2
            if other.position != pos:
                other.position = pos
                other.save(update_fields=["position", "updated_at"])

        task.refresh_from_db()
        emit_task_reordered(task, request.user, new_position)
        return Response(TaskSerializer(task).data)
