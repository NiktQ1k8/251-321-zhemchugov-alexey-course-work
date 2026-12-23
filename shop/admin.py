"""Administration for the book catalog."""

from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Author, Book
from .resources import BookResource


@admin.register(Book)
class BookAdmin(ExportMixin, SimpleHistoryAdmin):
    """Manage catalog entries and inspect their price history."""

    list_display = ("title", "year", "price", "available", "order_count")
    search_fields = ("title", "authors__name")
    list_filter = ("available", "hardcover", "year")
    fieldsets = (
        ("Издание", {"fields": ("title", "authors", "year", "hardcover")}),
        ("Продажа", {"fields": ("price", "available")}),
    )
    filter_horizontal = ("authors",)
    history_list_display = ("price",)
    resource_classes = [BookResource]
    formats = [XLSX]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(order_count=Count("orders", distinct=True))

    @admin.display(description="Заказы", ordering="order_count")
    def order_count(self, book):
        """Show the number of orders for this book."""
        return book.order_count

    def has_export_permission(self, request):
        return self.has_view_permission(request)

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return queryset.order_by("title", "pk").prefetch_related("authors")


admin.site.register(Author)
