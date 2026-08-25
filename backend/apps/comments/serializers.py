from rest_framework import serializers

from apps.users.serializers import UserPublicSerializer
from apps.workspaces.utils import assert_workspace_writable

from .models import Comment


class CommentSerializer(serializers.ModelSerializer):
    author = UserPublicSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "task", "author", "content", "created_at", "updated_at")
        read_only_fields = ("id", "task", "author", "created_at", "updated_at")


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("content",)

    def validate_content(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Comment content cannot be empty.")
        if len(value) > 5000:
            raise serializers.ValidationError("Comment must be at most 5000 characters.")
        return value

    def create(self, validated_data):
        task = self.context["task"]
        workspace = task.project.workspace
        assert_workspace_writable(workspace)
        if task.project.is_archived or task.is_archived:
            raise serializers.ValidationError("Cannot comment on archived tasks.")
        return Comment.objects.create(
            task=task,
            author=self.context["request"].user,
            **validated_data,
        )


class CommentUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("content",)

    def validate_content(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Comment content cannot be empty.")
        if len(value) > 5000:
            raise serializers.ValidationError("Comment must be at most 5000 characters.")
        return value
