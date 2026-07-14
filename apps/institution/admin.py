from django.contrib import admin
from .models import Decret, HistoryEntry, GovernanceMember, InstitutionalDocument


@admin.register(Decret)
class DecretAdmin(admin.ModelAdmin):
    list_display = ("reference", "title", "date_signature", "order")
    list_filter = ("date_signature",)
    search_fields = ("reference", "title")


@admin.register(HistoryEntry)
class HistoryEntryAdmin(admin.ModelAdmin):
    list_display = ("year", "title", "icon")
    list_filter = ("year",)
    search_fields = ("title", "description")


@admin.register(GovernanceMember)
class GovernanceMemberAdmin(admin.ModelAdmin):
    list_display = ("full_name", "role", "body", "is_active")
    list_filter = ("body", "is_active")
    search_fields = ("full_name", "role")


@admin.register(InstitutionalDocument)
class InstitutionalDocumentAdmin(admin.ModelAdmin):
    list_display = ("title", "doc_type", "year", "order")
    list_filter = ("doc_type", "year")
    search_fields = ("title",)
