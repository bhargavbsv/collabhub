import re

from rest_framework import serializers

from apps.workspaces.utils import assert_workspace_writable

from .models import Project


class ProjectSerializer(serializers.ModelSerializer):
    task_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = Project
        fields = (
            "id",
            "workspace",
            "name",
            "key",
            "description",
            "is_archived",
            "task_count",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "workspace", "is_archived", "task_count", "created_at", "updated_at")


class ProjectCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ("name", "key", "description")

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name is required.")
        return value

    def validate_key(self, value: str) -> str:
        value = value.strip().upper()
        if not value:
            raise serializers.ValidationError("Key is required.")
        if not re.match(r"^[A-Z0-9]+$", value):
            raise serializers.ValidationError("Key must contain only uppercase letters and numbers.")
        if len(value) > 20:
            raise serializers.ValidationError("Key must be at most 20 characters.")
        return value

    def validate(self, attrs):
        workspace = self.context["workspace"]
        assert_workspace_writable(workspace)
        key = attrs.get("key", "")
        if Project.objects.filter(workspace=workspace, key=key).exists():
            raise serializers.ValidationError({"key": "A project with this key already exists in the workspace."})
        return attrs

    def create(self, validated_data):
        workspace = self.context["workspace"]
        return Project.objects.create(workspace=workspace, **validated_data)


class ProjectUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ("name", "description")

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name is required.")
        return value
