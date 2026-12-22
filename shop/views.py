"""Public catalog and order views."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny

from .filters import BookFilter, BookTitleSearchFilter
from .models import Book, Order
from .serializers import BookSerializer, OrderSerializer


class BookPagination(PageNumberPagination):
    """Split the catalog into pages of ten books."""

    page_size = 10


class BookViewSet(viewsets.ReadOnlyModelViewSet):
    """List books and retrieve a book by ID."""

    queryset = Book.objects.prefetch_related("authors").order_by("title", "pk")
    serializer_class = BookSerializer
    permission_classes = [AllowAny]
    pagination_class = BookPagination
    filter_backends = [DjangoFilterBackend, BookTitleSearchFilter]
    filterset_class = BookFilter
    search_fields = ("$title",)

    @action(methods=["get"], detail=False, queryset=queryset.filter(available=True))
    def available(self, request, *args, **kwargs):
        """List books that can be ordered."""
        return self.list(request, *args, **kwargs)


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Create, list and delete orders for the signed-in customer."""

    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(owner=self.request.user).order_by("pk")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
