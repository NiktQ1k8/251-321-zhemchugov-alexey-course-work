"""Bookshop catalog and customer orders."""

from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords


class Author(models.Model):
    """Author of one or more books."""

    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Book(models.Model):
    """Printed edition listed in the catalog."""

    title = models.CharField(max_length=255)
    authors = models.ManyToManyField(Author, related_name="books")
    available = models.BooleanField(default=True)
    year = models.PositiveSmallIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    hardcover = models.BooleanField(default=False)
    history = HistoricalRecords()

    def __str__(self):
        return self.title


class Order(models.Model):
    """Customer's order for copies of a book."""

    book = models.ForeignKey(Book, on_delete=models.PROTECT, related_name="orders")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.book} × {self.quantity}"
