"""Public catalog and order views."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import (
    AllowAny,
    DjangoModelPermissions,
    IsAdminUser,
    IsAuthenticated,
)
from rest_framework.response import Response

from .filters import BookFilter, BookTitleSearchFilter
from .models import Book, Order
from .serializers import BookEditionSerializer, BookOrderSerializer, BookSerializer, OrderSerializer


class BookPagination(PageNumberPagination):
    """Split the catalog into pages of ten books."""

    page_size = 10


class BookViewSet(mixins.UpdateModelMixin, viewsets.ReadOnlyModelViewSet):
    """Show the catalog and let authorized staff update edition data."""

    http_method_names = ["get", "patch", "post", "head", "options"]
    queryset = Book.objects.prefetch_related("authors").order_by("title", "pk")
    serializer_class = BookSerializer
    permission_classes = [AllowAny]
    pagination_class = BookPagination
    filter_backends = [DjangoFilterBackend, BookTitleSearchFilter]
    filterset_class = BookFilter
    search_fields = ("$title",)

    def get_permissions(self):
        if self.action == "partial_update":
            return [IsAdminUser(), DjangoModelPermissions()]
        return super().get_permissions()

    def get_serializer_class(self):
        if self.action == "partial_update":
            return BookEditionSerializer
        return super().get_serializer_class()

    @action(methods=["get"], detail=False, queryset=queryset.filter(available=True))
    def available(self, request, *args, **kwargs):
        """List books that can be ordered."""
        return self.list(request, *args, **kwargs)

    @action(
        methods=["post"],
        detail=True,
        url_path="create-orders",
        permission_classes=[IsAuthenticated],
        serializer_class=BookOrderSerializer,
    )
    def create_orders(self, request, *args, **kwargs):
        """Create an order for the book selected by the URL."""
        book = self.get_object()
        serializer = self.get_serializer(
            data=request.data,
            context={**self.get_serializer_context(), "book": book},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Create, list and delete orders for the signed-in customer."""

    permission_classes = [IsAuthenticated]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(owner=self.request.user).order_by("pk")
