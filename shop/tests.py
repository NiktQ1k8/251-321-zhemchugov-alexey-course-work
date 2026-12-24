"""API checks for order validation and ownership."""

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Book, Order


class OrderAPITests(APITestCase):
    """Exercise order requests through Django's session authentication."""

    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.buyer = users.create_user(username="buyer")
        cls.other_buyer = users.create_user(username="other-buyer")
        cls.book = Book.objects.create(
            title="Мастер и Маргарита",
            year=1967,
            price="750.00",
        )
        cls.url = reverse("order-list")

    def test_create_order_assigns_session_user(self):
        """Create an order for the caller even when the payload names another user."""
        self.client.force_login(self.buyer)

        response = self.client.post(
            self.url,
            {"book": self.book.pk, "quantity": 1, "owner": self.other_buyer.pk},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        order = Order.objects.get()
        self.assertEqual(response.data["id"], order.pk)
        self.assertEqual(order.owner, self.buyer)
        self.assertEqual(order.book, self.book)
        self.assertEqual(order.quantity, 1)

    def test_invalid_order_keeps_existing_orders(self):
        """Reject unavailable books and invalid quantities without changing saved orders."""
        self.client.force_login(self.buyer)
        existing = Order.objects.create(book=self.book, owner=self.buyer, quantity=1)
        unavailable = Book.objects.create(
            title="Собачье сердце",
            year=1987,
            price="620.00",
            available=False,
        )

        cases = [
            (unavailable.pk, 1, "book"),
            (self.book.pk, 0, "quantity"),
            (self.book.pk, -1, "quantity"),
            (self.book.pk, 1.5, "quantity"),
        ]
        for book_id, quantity, error_field in cases:
            with self.subTest(book_id=book_id, quantity=quantity):
                response = self.client.post(
                    self.url,
                    {"book": book_id, "quantity": quantity},
                    format="json",
                )

                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(error_field, response.data)
                self.assertEqual(Order.objects.get(), existing)
                existing.refresh_from_db()
                self.assertEqual(existing.quantity, 1)
                self.assertEqual(existing.book, self.book)
                self.assertEqual(existing.owner, self.buyer)

    def test_guest_cannot_create_order(self):
        """Keep the database empty when a guest tries to place an order."""
        response = self.client.post(
            self.url,
            {"book": self.book.pk, "quantity": 1},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertFalse(Order.objects.exists())

    def test_list_contains_only_session_users_orders(self):
        """Return the caller's orders while retaining both customers' records."""
        own_order = Order.objects.create(book=self.book, owner=self.buyer, quantity=1)
        other_order = Order.objects.create(book=self.book, owner=self.other_buyer, quantity=2)
        self.client.force_login(self.buyer)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual([order["id"] for order in response.data], [own_order.pk])
        self.assertCountEqual(
            Order.objects.values_list("pk", flat=True),
            [own_order.pk, other_order.pk],
        )
