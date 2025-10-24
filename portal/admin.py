from django.contrib import admin

from .models import CharacterSheet, EventReport


@admin.register(CharacterSheet)
class CharacterSheetAdmin(admin.ModelAdmin):
    list_display = ("roleplay_name", "user", "status", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("roleplay_name", "mechanical_name", "user__username")
    readonly_fields = ("created_at", "updated_at")


@admin.register(EventReport)
class EventReportAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "status", "event_date", "created_at")
    list_filter = ("status", "event_date")
    search_fields = ("title", "user__username")
    readonly_fields = ("created_at", "updated_at")
