"""Representations for the catalog and customer orders."""

from rest_framework import serializers

from .models import Author, Book, Order


class AuthorSerializer(serializers.ModelSerializer):
    """Represent an author inside a book."""

    class Meta:
        model = Author
        fields = ("id", "name")


class BookSerializer(serializers.ModelSerializer):
    """Show the edition and its authors in the public catalog."""

    authors = AuthorSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = ("id", "title", "authors", "available", "year", "price", "hardcover")


class BookEditionSerializer(serializers.ModelSerializer):
    """Allow catalog editors to change the price and publication year."""

    class Meta:
        model = Book
        fields = ("id", "price", "year")


class OrderSerializer(serializers.ModelSerializer):
    """Accept an order payload and show its server-assigned owner."""

    class Meta:
        model = Order
        fields = ("id", "book", "owner", "quantity")
        read_only_fields = ("owner",)
        extra_kwargs = {"quantity": {"min_value": 1}}

    def validate_book(self, book):
        """Only books that are available can be ordered."""
        if not book.available:
            raise serializers.ValidationError("Книга недоступна для заказа.")
        return book
