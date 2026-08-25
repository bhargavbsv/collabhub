from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import WorkspaceRole
from .utils import get_membership, require_membership


class IsWorkspaceMember(BasePermission):
    """Any workspace member."""

    def has_object_permission(self, request, view, obj):
        membership = get_membership(request.user, obj)
        return membership is not None


class IsWorkspaceAdmin(BasePermission):
    """Admin or owner."""

    min_role = WorkspaceRole.ADMIN

    def has_object_permission(self, request, view, obj):
        try:
            require_membership(request.user, obj, self.min_role)
            return True
        except Exception:
            return False


class IsWorkspaceOwner(BasePermission):
    """Owner only."""

    def has_object_permission(self, request, view, obj):
        try:
            require_membership(request.user, obj, WorkspaceRole.OWNER)
            return True
        except Exception:
            return False


class WorkspaceWritePermission(BasePermission):
    """Members can read; admin+ can update workspace metadata."""

    def has_object_permission(self, request, view, obj):
        membership = get_membership(request.user, obj)
        if membership is None:
            return False
        if request.method in SAFE_METHODS:
            return True
        from .utils import assert_workspace_writable

        try:
            assert_workspace_writable(obj)
        except Exception:
            return False
        if view.action == "archive":
            return membership.role == WorkspaceRole.OWNER
        if request.method in ("PUT", "PATCH"):
            from .models import ROLE_RANK

            return ROLE_RANK[membership.role] >= ROLE_RANK[WorkspaceRole.ADMIN]
        return False
