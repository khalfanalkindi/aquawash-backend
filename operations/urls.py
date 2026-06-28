from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BranchViewSet,
    ContractViewSet,
    InventoryViewSet,
    StakeholderViewSet,
    StockItemViewSet,
)

router = DefaultRouter()
router.register('branches', BranchViewSet, basename='branch')
router.register('inventory/items', StockItemViewSet, basename='stock-item')
router.register('inventory', InventoryViewSet, basename='inventory')
router.register('stakeholders', StakeholderViewSet, basename='stakeholder')
router.register('contracts', ContractViewSet, basename='contract')

urlpatterns = [
    path('', include(router.urls)),
]
