from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import mixins, status, viewsets
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.activity.emitters import (
    emit_comment_created,
    emit_comment_deleted,
    emit_comment_updated,
)
from apps.tasks.models import Task
from apps.workspaces.models import WorkspaceMembership, WorkspaceRole
from apps.workspaces.utils import assert_workspace_writable, require_membership

from .models import Comment
from .serializers import CommentCreateSerializer, CommentSerializer, CommentUpdateSerializer


def get_task_for_user(user, task_id: int) -> Task:
    try:
        task = Task.objects.select_related("project", "project__workspace").get(pk=task_id)
    except Task.DoesNotExist as exc:
        raise NotFound("Resource not found.") from exc

    if not WorkspaceMembership.objects.filter(
        workspace_id=task.project.workspace_id,
        user=user,
    ).exists():
        raise NotFound("Resource not found.")

    return task


@extend_schema_view(
    list=extend_schema(tags=["Comments"]),
    create=extend_schema(tags=["Comments"]),
    retrieve=extend_schema(tags=["Comments"]),
    partial_update=extend_schema(tags=["Comments"]),
    destroy=extend_schema(tags=["Comments"]),
)
class CommentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_task(self) -> Task:
        if not hasattr(self, "_task"):
            self._task = get_task_for_user(self.request.user, self.kwargs["task_pk"])
        return self._task

    def get_queryset(self):
        task = self.get_task()
        return Comment.objects.filter(task=task).select_related("author")

    def get_serializer_class(self):
        if self.action == "create":
            return CommentCreateSerializer
        if self.action in ("update", "partial_update"):
            return CommentUpdateSerializer
        return CommentSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["task"] = self.get_task()
        return context

    def list(self, request, *args, **kwargs):
        self.get_task()
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        task = self.get_task()
        require_membership(request.user, task.project.workspace)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = serializer.save()
        emit_comment_created(comment, request.user)
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        task = self.get_task()
        workspace = task.project.workspace
        assert_workspace_writable(workspace)
        membership = require_membership(request.user, workspace)
        comment = self.get_object()

        is_author = comment.author_id == request.user.id
        is_moderator = membership.role in (WorkspaceRole.ADMIN, WorkspaceRole.OWNER)

        if not is_author and not is_moderator:
            raise PermissionDenied("You do not have permission to perform this action.")

        serializer = CommentUpdateSerializer(comment, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        emit_comment_updated(comment, request.user)
        return Response(CommentSerializer(comment).data)

    def destroy(self, request, *args, **kwargs):
        task = self.get_task()
        workspace = task.project.workspace
        assert_workspace_writable(workspace)
        membership = require_membership(request.user, workspace)
        comment = self.get_object()

        is_author = comment.author_id == request.user.id
        is_moderator = membership.role in (WorkspaceRole.ADMIN, WorkspaceRole.OWNER)

        if not is_author and not is_moderator:
            raise PermissionDenied("You do not have permission to perform this action.")

        comment_id = comment.id
        comment.delete()
        emit_comment_deleted(comment_id, task, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
