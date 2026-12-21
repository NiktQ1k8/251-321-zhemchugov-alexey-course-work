"""Routes for administration, sessions and the bookshop API."""

from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from shop.views import BookViewSet, OrderViewSet


router = DefaultRouter()
router.register("books", BookViewSet)
router.register("orders", OrderViewSet, basename="order")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
