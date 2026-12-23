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

    def validate(self, attrs):
        if not attrs["book"].available:
            raise serializers.ValidationError({"book": "Книга недоступна для заказа."})
        return attrs

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)


class BookOrderSerializer(OrderSerializer):
    """Take the ordered book from the detail route."""

    book = serializers.PrimaryKeyRelatedField(read_only=True)

    def validate(self, attrs):
        attrs["book"] = self.context["book"]
        return super().validate(attrs)
