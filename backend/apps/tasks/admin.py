from django.contrib import admin

from .models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "project", "status", "priority", "assignee", "is_archived")
    list_filter = ("status", "priority", "is_archived")
    search_fields = ("title",)
