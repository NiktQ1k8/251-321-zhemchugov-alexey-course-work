"""Combined ORM queries for catalog selections."""

from django.db.models import Q

from .models import Book


def new_or_hardcover_by_author(author_id, min_year):
    """Find an author's available editions by publication year or binding."""
    return Book.objects.filter(
        Q(authors__id=author_id)
        & (Q(year__gte=min_year) | Q(hardcover=True))
        & ~Q(available=False)
    ).order_by("title", "pk")


def paperback_offers(max_price, min_year):
    """Find available paperback editions by price or publication year."""
    return Book.objects.filter(
        (Q(price__lte=max_price) | Q(year__gte=min_year))
        & Q(available=True)
        & ~Q(hardcover=True)
    ).order_by("title", "pk")
