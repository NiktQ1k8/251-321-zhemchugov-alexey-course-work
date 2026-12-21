"""Filters for the public book catalog."""

from django_filters import rest_framework as filters

from .models import Book


class BookFilter(filters.FilterSet):
    """Filter editions by author, year, price, binding and availability."""

    author = filters.NumberFilter(field_name="authors__id", decimal_places=0)
    year = filters.NumberFilter(decimal_places=0)
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")

    class Meta:
        model = Book
        fields = ("author", "year", "price_max", "hardcover", "available")
