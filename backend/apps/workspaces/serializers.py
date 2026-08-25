from django.contrib.auth import get_user_model
from django.db import transaction
from rest_framework import serializers

from apps.users.serializers import UserPublicSerializer

from .models import Workspace, WorkspaceMembership, WorkspaceRole

User = get_user_model()


class WorkspaceSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField()
    current_user_role = serializers.SerializerMethodField()

    class Meta:
        model = Workspace
        fields = (
            "id",
            "name",
            "description",
            "is_archived",
            "member_count",
            "current_user_role",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "is_archived", "member_count", "current_user_role", "created_at", "updated_at")

    def get_member_count(self, obj: Workspace) -> int:
        if hasattr(obj, "member_count"):
            return obj.member_count
        return obj.memberships.count()

    def get_current_user_role(self, obj: Workspace) -> str | None:
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        membership_map = self.context.get("membership_map", {})
        membership = membership_map.get(obj.id)
        if membership:
            return membership.role
        membership = obj.memberships.filter(user=request.user).first()
        return membership.role if membership else None


class WorkspaceCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = ("name", "description")

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name is required.")
        if len(value) > 255:
            raise serializers.ValidationError("Name must be at most 255 characters.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        user = self.context["request"].user
        workspace = Workspace.objects.create(**validated_data)
        WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=WorkspaceRole.OWNER,
        )
        return workspace


class WorkspaceUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workspace
        fields = ("name", "description")

    def validate_name(self, value: str) -> str:
        value = value.strip()
        if not value:
            raise serializers.ValidationError("Name is required.")
        return value


class MembershipSerializer(serializers.ModelSerializer):
    user = UserPublicSerializer(read_only=True)

    class Meta:
        model = WorkspaceMembership
        fields = ("id", "user", "role", "joined_at")
        read_only_fields = ("id", "user", "joined_at")


class MembershipCreateSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(
        choices=WorkspaceRole.choices,
        default=WorkspaceRole.MEMBER,
    )

    def validate_email(self, value: str) -> str:
        email = User.objects.normalize_email(value.strip().lower())
        if not User.objects.filter(email=email, is_active=True).exists():
            raise serializers.ValidationError("No active user found with this email.")
        return email

    def validate_role(self, value: str) -> str:
        if value == WorkspaceRole.OWNER:
            raise serializers.ValidationError("Cannot assign OWNER role when adding a member.")
        return value

    def validate(self, attrs):
        workspace = self.context["workspace"]
        email = attrs["email"]
        if WorkspaceMembership.objects.filter(workspace=workspace, user__email=email).exists():
            raise serializers.ValidationError({"email": "User is already a member of this workspace."})
        return attrs

    def create(self, validated_data):
        workspace = self.context["workspace"]
        user = User.objects.get(email=validated_data["email"])
        return WorkspaceMembership.objects.create(
            workspace=workspace,
            user=user,
            role=validated_data["role"],
        )


class MembershipUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkspaceMembership
        fields = ("role",)

    def validate_role(self, value: str) -> str:
        instance = self.instance
        actor_membership = self.context["actor_membership"]

        if instance.role == WorkspaceRole.OWNER:
            raise serializers.ValidationError("Cannot change the workspace owner's role.")

        if value == WorkspaceRole.OWNER:
            raise serializers.ValidationError("Cannot assign OWNER role.")

        if actor_membership.role == WorkspaceRole.ADMIN:
            if instance.role != WorkspaceRole.MEMBER:
                raise serializers.ValidationError("Admins can only change roles for members.")
            if value not in (WorkspaceRole.MEMBER, WorkspaceRole.ADMIN):
                raise serializers.ValidationError("Invalid role assignment.")

        return value
