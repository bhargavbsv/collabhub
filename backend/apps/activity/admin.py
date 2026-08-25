from django.contrib import admin

from .models import Activity


@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ("event_type", "workspace", "actor", "target_type", "target_id", "created_at")
    list_filter = ("event_type", "target_type")
    readonly_fields = (
        "workspace",
        "actor",
        "event_type",
        "target_type",
        "target_id",
        "metadata",
        "created_at",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser
