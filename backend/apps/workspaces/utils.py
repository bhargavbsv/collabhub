from rest_framework.exceptions import NotFound, PermissionDenied

from .models import ROLE_RANK, Workspace, WorkspaceMembership, WorkspaceRole


def get_membership(user, workspace: Workspace) -> WorkspaceMembership | None:
    if not user or not user.is_authenticated:
        return None
    return WorkspaceMembership.objects.filter(workspace=workspace, user=user).first()


def require_membership(user, workspace: Workspace, min_role: str = WorkspaceRole.MEMBER) -> WorkspaceMembership:
    membership = get_membership(user, workspace)
    if membership is None:
        raise PermissionDenied("You do not have access to this workspace.")
    if ROLE_RANK[membership.role] < ROLE_RANK[min_role]:
        raise PermissionDenied("You do not have permission to perform this action.")
    return membership


def get_workspace_for_user(user, workspace_id: int) -> Workspace:
    try:
        workspace = Workspace.objects.get(pk=workspace_id)
    except Workspace.DoesNotExist as exc:
        raise NotFound("Resource not found.") from exc

    if get_membership(user, workspace) is None:
        raise NotFound("Resource not found.")

    return workspace


def assert_workspace_writable(workspace: Workspace) -> None:
    if workspace.is_archived:
        raise PermissionDenied("This workspace is archived and cannot be modified.")
