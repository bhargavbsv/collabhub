from django.contrib.auth import get_user_model
from django.db.models import Max, Q
from rest_framework import serializers

from apps.projects.models import Project
from apps.users.serializers import UserPublicSerializer
from apps.workspaces.models import WorkspaceMembership
from apps.workspaces.utils import assert_workspace_writable, get_workspace_for_user

from .models import VALID_STATUS_TRANSITIONS, Task, TaskPriority, TaskStatus

User = get_user_model()

ALLOWED_ORDERING_FIELDS = {
    "created_at",
    "-created_at",
    "updated_at",
    "-updated_at",
    "due_date",
    "-due_date",
    "priority",
    "-priority",
    "position",
    "-position",
}


class TaskSerializer(serializers.ModelSerializer):
    reporter = UserPublicSerializer(read_only=True)
    assignee = UserPublicSerializer(read_only=True)
    project_id = serializers.IntegerField(source="project.id", read_only=True)
    workspace_id = serializers.IntegerField(source="project.workspace_id", read_only=True)

    class Meta:
        model = Task
        fields = (
            "id",
            "project_id",
            "workspace_id",
            "title",
            "description",
            "status",
            "priority",
            "reporter",
            "assignee",
            "due_date",
            "position",
            "is_archived",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class TaskCreateSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(queryset=Project.objects.all())

    class Meta:
        model = Task
        fields = (
            "project",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "due_date",
            "position",
        )

    def validate_title(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Title is required.")
        if len(value) > 255:
            raise serializers.ValidationError("Title must be at most 255 characters.")
        return value

    def validate_project(self, project: Project) -> Project:
        user = self.context["request"].user
        workspace = project.workspace
        get_workspace_for_user(user, workspace.id)
        assert_workspace_writable(workspace)
        if project.is_archived:
            raise serializers.ValidationError("Cannot create tasks in an archived project.")
        return project

    def validate_status(self, value: str) -> str:
        if value not in TaskStatus.values:
            raise serializers.ValidationError("Invalid status.")
        return value

    def validate_priority(self, value: str) -> str:
        if value not in TaskPriority.values:
            raise serializers.ValidationError("Invalid priority.")
        return value

    def validate_assignee(self, assignee):
        if assignee is None:
            return assignee
        project = self.initial_data.get("project")
        if project is None:
            return assignee
        try:
            project_obj = Project.objects.select_related("workspace").get(pk=project)
        except Project.DoesNotExist as exc:
            raise serializers.ValidationError("Invalid project.") from exc

        if not WorkspaceMembership.objects.filter(
            workspace=project_obj.workspace,
            user=assignee,
        ).exists():
            raise serializers.ValidationError("Assignee must be a member of the workspace.")
        if not assignee.is_active:
            raise serializers.ValidationError("Assignee must be an active user.")
        return assignee

    def create(self, validated_data):
        request = self.context["request"]
        project = validated_data["project"]
        if "position" not in validated_data or validated_data["position"] == 0:
            max_position = Task.objects.filter(project=project).aggregate(
                max_pos=Max("position")
            )["max_pos"]
            validated_data["position"] = (max_position or 0) + 1
        validated_data["reporter"] = request.user
        return Task.objects.create(**validated_data)


class TaskUpdateSerializer(serializers.ModelSerializer):
    assignee = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(is_active=True),
        allow_null=True,
        required=False,
    )

    class Meta:
        model = Task
        fields = (
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "due_date",
            "position",
        )

    def validate_title(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Title is required.")
        return value

    def validate_status(self, value: str) -> str:
        instance = self.instance
        if instance and value != instance.status:
            allowed = VALID_STATUS_TRANSITIONS.get(instance.status, set())
            if value not in allowed:
                raise serializers.ValidationError(
                    f"Cannot transition from {instance.status} to {value}."
                )
        return value

    def validate_assignee(self, assignee):
        if assignee is None:
            return assignee
        instance = self.instance
        workspace = instance.project.workspace
        if not WorkspaceMembership.objects.filter(workspace=workspace, user=assignee).exists():
            raise serializers.ValidationError("Assignee must be a member of the workspace.")
        return assignee


class TaskReorderSerializer(serializers.Serializer):
    position = serializers.IntegerField(min_value=0)

    def validate_position(self, value: int) -> int:
        return value
