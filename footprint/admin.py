from django.contrib import admin
from .models import FootprintEntry
import json

@admin.register(FootprintEntry)
class FootprintEntryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "get_sex",
        "get_diet",
        "get_transport",
        "co2_kg",
        "timestamp",
    )
    list_filter = ("timestamp",)
    search_fields = ("metadata", "raw_text")
    readonly_fields = ("raw_text", "timestamp")

    # Methods to extract info from metadata JSON
    def get_sex(self, obj):
        return obj.metadata.get("Sex", "N/A")
    get_sex.short_description = "Sex"

    def get_diet(self, obj):
        return obj.metadata.get("Diet", "N/A")
    get_diet.short_description = "Diet"

    def get_transport(self, obj):
        return obj.metadata.get("Transport", "N/A")
    get_transport.short_description = "Transport"

    # Optional: display more metadata fields if needed
