"""Filtering and title search for the public catalog."""

import re

from django_filters import rest_framework as filters
from rest_framework.filters import SearchFilter

from .models import Book


class BookFilter(filters.FilterSet):
    """Filter editions by author, year, price, binding and availability."""

    author = filters.NumberFilter(field_name="authors__id", decimal_places=0)
    year = filters.NumberFilter(decimal_places=0)
    price_max = filters.NumberFilter(field_name="price", lookup_expr="lte")

    class Meta:
        model = Book
        fields = ("author", "year", "price_max", "hardcover", "available")


class BookTitleSearchFilter(SearchFilter):
    """Search literal text using the Unicode-aware regex lookup on SQLite."""

    def get_search_terms(self, request):
        return [re.escape(term) for term in super().get_search_terms(request)]
