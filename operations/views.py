from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from rbac.mixins import PermissionMapMixin

from operations.models import UserBranch

from .models import Branch, Contract, Inventory, Stakeholder, StockItem
from .serializers import (
    BranchSerializer,
    ContractSerializer,
    ContractWriteSerializer,
    InventorySerializer,
    InventoryWriteSerializer,
    StakeholderSerializer,
    StockItemSerializer,
)


def _admin_ops_permission_map() -> dict[str, str]:
    """Back-office operations — admin/manager only (dashboard.view in seed)."""
    perm = 'dashboard.view'
    return {
        'list': perm,
        'retrieve': perm,
        'create': perm,
        'update': perm,
        'partial_update': perm,
        'destroy': perm,
    }


class BranchViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = _admin_ops_permission_map()
    queryset = Branch.objects.all().order_by('name')
    serializer_class = BranchSerializer

    @action(detail=False, methods=['get'], url_path='mine', permission_classes=[IsAuthenticated])
    def mine(self, request):
        """Branches assigned to the current user — for POS / branch switcher."""
        branch_ids = UserBranch.objects.filter(user=request.user).values_list('branch_id', flat=True)
        qs = self.get_queryset().filter(id__in=branch_ids, is_active=True)
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class StockItemViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = _admin_ops_permission_map()
    queryset = StockItem.objects.all().order_by('name')
    serializer_class = StockItemSerializer


class InventoryViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = _admin_ops_permission_map()
    queryset = Inventory.objects.select_related('branch', 'stock_item').all()

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return InventoryWriteSerializer
        return InventorySerializer

    def get_queryset(self):
        qs = super().get_queryset()
        branch_id = self.request.query_params.get('branch_id')
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        return qs


class StakeholderViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = _admin_ops_permission_map()
    queryset = Stakeholder.objects.all().order_by('name')
    serializer_class = StakeholderSerializer


class ContractViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = _admin_ops_permission_map()
    queryset = Contract.objects.select_related('branch', 'customer', 'stakeholder').all()

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ContractWriteSerializer
        return ContractSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        branch_id = self.request.query_params.get('branch_id')
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        return qs
