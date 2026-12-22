"""Administration for the book catalog."""

from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Book


@admin.register(Book)
class BookAdmin(SimpleHistoryAdmin):
    """Manage catalog entries and inspect their price history."""

    history_list_display = ("price",)
