from rest_framework import serializers

from apps.users.serializers import UserPublicSerializer

from .models import Activity


class ActivitySerializer(serializers.ModelSerializer):
    actor = UserPublicSerializer(read_only=True)

    class Meta:
        model = Activity
        fields = (
            "id",
            "workspace",
            "actor",
            "event_type",
            "target_type",
            "target_id",
            "metadata",
            "created_at",
        )
        read_only_fields = fields
