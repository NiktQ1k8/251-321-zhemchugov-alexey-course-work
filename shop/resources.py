"""Spreadsheet columns for the book catalog."""

from import_export import fields, resources, widgets

from .models import Book


class BookResource(resources.ModelResource):
    """Export book details as readable columns and numeric prices."""

    id = fields.Field(
        attribute="id",
        column_name="ID",
        widget=widgets.IntegerWidget(coerce_to_string=False),
    )
    title = fields.Field(attribute="title", column_name="Название")
    authors = fields.Field(column_name="Авторы")
    year = fields.Field(
        attribute="year",
        column_name="Год издания",
        widget=widgets.IntegerWidget(coerce_to_string=False),
    )
    hardcover = fields.Field(column_name="Переплёт")
    price = fields.Field(
        attribute="price",
        column_name="Цена",
        widget=widgets.DecimalWidget(coerce_to_string=False),
    )
    available = fields.Field(column_name="Доступность")

    # django-import-export reads this class as configuration.
    # pylint: disable-next=too-few-public-methods
    class Meta:
        """Select the exported model and column order."""

        model = Book
        fields = ("id", "title", "authors", "year", "hardcover", "price", "available")
        export_order = fields

    def dehydrate_authors(self, book):
        """Join author names in a single cell."""
        return ", ".join(sorted(author.name for author in book.authors.all()))

    def dehydrate_available(self, book):
        """Convert the availability flag to a label."""
        return "Доступна" if book.available else "Недоступна"

    def dehydrate_hardcover(self, book):
        """Name the binding used for this edition."""
        return "Твёрдый" if book.hardcover else "Мягкий"
