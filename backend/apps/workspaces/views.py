from django.db.models import Count
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.activity.emitters import (
    emit_member_joined,
    emit_member_removed,
    emit_member_role_changed,
    emit_workspace_created,
)
from .models import Workspace, WorkspaceMembership, WorkspaceRole
from .permissions import WorkspaceWritePermission
from .serializers import (
    MembershipCreateSerializer,
    MembershipSerializer,
    MembershipUpdateSerializer,
    WorkspaceCreateSerializer,
    WorkspaceSerializer,
    WorkspaceUpdateSerializer,
)
from .utils import assert_workspace_writable, get_workspace_for_user, require_membership


@extend_schema_view(
    list=extend_schema(tags=["Workspaces"]),
    create=extend_schema(tags=["Workspaces"]),
    retrieve=extend_schema(tags=["Workspaces"]),
    partial_update=extend_schema(tags=["Workspaces"]),
)
class WorkspaceViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated, WorkspaceWritePermission]
    http_method_names = ["get", "post", "patch", "head", "options"]

    def get_queryset(self):
        qs = (
            Workspace.objects.filter(memberships__user=self.request.user)
            .annotate(member_count=Count("memberships", distinct=True))
            .distinct()
            .order_by("-created_at")
            .prefetch_related("memberships")
        )
        if self.action == "list" and self.request.query_params.get("include_archived") != "true":
            qs = qs.filter(is_archived=False)
        return qs

    def get_serializer_class(self):
        if self.action == "create":
            return WorkspaceCreateSerializer
        if self.action in ("update", "partial_update"):
            return WorkspaceUpdateSerializer
        return WorkspaceSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if self.action == "list":
            memberships = WorkspaceMembership.objects.filter(user=self.request.user)
            context["membership_map"] = {m.workspace_id: m for m in memberships}
        return context

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        workspace = serializer.save()
        emit_workspace_created(workspace, request.user)
        output = WorkspaceSerializer(workspace, context=self.get_serializer_context()).data
        return Response(output, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        workspace = self.get_object()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace, WorkspaceRole.ADMIN)
        serializer = WorkspaceUpdateSerializer(workspace, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        output = WorkspaceSerializer(workspace, context=self.get_serializer_context()).data
        return Response(output)

    @extend_schema(tags=["Workspaces"], request=None, responses={200: WorkspaceSerializer})
    @action(detail=True, methods=["post"], url_path="archive")
    def archive(self, request, pk=None):
        workspace = self.get_object()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace, WorkspaceRole.OWNER)
        workspace.is_archived = True
        workspace.save(update_fields=["is_archived", "updated_at"])
        output = WorkspaceSerializer(workspace, context=self.get_serializer_context()).data
        return Response(output)


@extend_schema_view(
    list=extend_schema(tags=["Workspace Members"]),
    create=extend_schema(tags=["Workspace Members"]),
    retrieve=extend_schema(tags=["Workspace Members"]),
    partial_update=extend_schema(tags=["Workspace Members"]),
    destroy=extend_schema(tags=["Workspace Members"]),
)
class WorkspaceMemberViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def get_workspace(self) -> Workspace:
        if not hasattr(self, "_workspace"):
            self._workspace = get_workspace_for_user(
                self.request.user,
                self.kwargs["workspace_pk"],
            )
        return self._workspace

    def get_actor_membership(self) -> WorkspaceMembership:
        return require_membership(self.request.user, self.get_workspace())

    def get_queryset(self):
        workspace = self.get_workspace()
        return (
            WorkspaceMembership.objects.filter(workspace=workspace)
            .select_related("user")
            .order_by("joined_at")
        )

    def get_serializer_class(self):
        if self.action == "create":
            return MembershipCreateSerializer
        if self.action in ("update", "partial_update"):
            return MembershipUpdateSerializer
        return MembershipSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["workspace"] = self.get_workspace()
        if self.action in ("update", "partial_update"):
            context["actor_membership"] = self.get_actor_membership()
        return context

    def list(self, request, *args, **kwargs):
        self.get_workspace()
        return super().list(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        require_membership(request.user, workspace, WorkspaceRole.ADMIN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        membership = serializer.save()
        emit_member_joined(workspace, request.user, membership)
        output = MembershipSerializer(membership).data
        return Response(output, status=status.HTTP_201_CREATED)

    def partial_update(self, request, *args, **kwargs):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        actor = require_membership(request.user, workspace, WorkspaceRole.ADMIN)
        membership = self.get_object()
        old_role = membership.role
        serializer = MembershipUpdateSerializer(
            membership,
            data=request.data,
            partial=True,
            context={**self.get_serializer_context(), "actor_membership": actor},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        if old_role != membership.role:
            emit_member_role_changed(workspace, request.user, membership, old_role)
        return Response(MembershipSerializer(membership).data)

    def destroy(self, request, *args, **kwargs):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        actor = require_membership(request.user, workspace, WorkspaceRole.ADMIN)
        membership = self.get_object()

        if membership.role == WorkspaceRole.OWNER:
            raise ValidationError("Cannot remove the workspace owner.")

        if membership.user_id == request.user.id:
            raise ValidationError("Use the leave endpoint to remove yourself.")

        if actor.role == WorkspaceRole.ADMIN and membership.role == WorkspaceRole.ADMIN:
            raise PermissionDenied("You do not have permission to perform this action.")

        user_id = membership.user_id
        user_email = membership.user.email
        membership.delete()
        emit_member_removed(workspace, request.user, user_id, user_email)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(tags=["Workspace Members"], request=None, responses={204: None})
    @action(detail=False, methods=["post"], url_path="leave")
    def leave(self, request, workspace_pk=None):
        workspace = self.get_workspace()
        assert_workspace_writable(workspace)
        membership = require_membership(request.user, workspace)

        if membership.role == WorkspaceRole.OWNER:
            raise ValidationError("Workspace owner cannot leave. Transfer ownership first.")

        membership.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
