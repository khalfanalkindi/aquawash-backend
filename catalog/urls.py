from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import EntityViewSet, LaundryServiceViewSet, ProductViewSet

router = DefaultRouter()
router.register('entities', EntityViewSet, basename='entity')
router.register('services', LaundryServiceViewSet, basename='laundry-service')
router.register('products', ProductViewSet, basename='product')

urlpatterns = [
    path('', include(router.urls)),
]
