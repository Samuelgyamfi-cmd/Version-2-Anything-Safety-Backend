from django.contrib import admin
from .models import Incident

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category_type",
        "location",
        "severity",
        "reported_by",
        "created_at",
    )
    search_fields = (
        "title",
        "description",
        "category_type",
        "location",
        "severity",
        "reported_by__username",
    )
    list_filter = ("severity", "category_type", "created_at")

    fieldsets = (
        ("Basic Information", {
            "fields": ("title", "description", "category_type", "location", "severity")
        }),
        ("Actions Taken", {
            "fields": ("immediate_action", "follow_up_action"),
            "classes": ("collapse",),
        }),
        ("Reporting Details", {
            "fields": ("reported_by", "created_at"),
        }),
    )

    readonly_fields = ("reported_by", "created_at")