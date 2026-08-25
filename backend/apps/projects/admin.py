from django.contrib import admin

from .models import Project


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("key", "name", "workspace", "is_archived")
    list_filter = ("is_archived",)
    search_fields = ("name", "key")
