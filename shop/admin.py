"""Administration for the book catalog."""

from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Book
from .resources import BookResource


@admin.register(Book)
class BookAdmin(ExportMixin, SimpleHistoryAdmin):
    """Manage catalog entries and inspect their price history."""

    history_list_display = ("price",)
    resource_classes = [BookResource]
    formats = [XLSX]

    def has_export_permission(self, request):
        return self.has_view_permission(request)

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.order_by("title", "pk").prefetch_related("authors")
