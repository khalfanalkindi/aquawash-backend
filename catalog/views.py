from rest_framework import viewsets

from rbac.drf_permissions import crud_permission_map
from rbac.mixins import PermissionMapMixin

from .models import Entity, LaundryService, Product
from .serializers import (
    EntitySerializer,
    EntityWriteSerializer,
    LaundryServiceSerializer,
    ProductSerializer,
    ProductWriteSerializer,
)


class EntityViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = crud_permission_map('services')
    queryset = Entity.objects.all().order_by('name')

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return EntityWriteSerializer
        return EntitySerializer


class LaundryServiceViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = crud_permission_map('services')
    queryset = LaundryService.objects.all().order_by('name')
    serializer_class = LaundryServiceSerializer


class ProductViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = crud_permission_map('services')
    queryset = Product.objects.select_related('entity', 'service').all()

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return ProductWriteSerializer
        return ProductSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        entity_id = self.request.query_params.get('entity_id')
        if entity_id:
            qs = qs.filter(entity_id=entity_id)
        active = self.request.query_params.get('active')
        if active == 'true':
            qs = qs.filter(is_active=True, entity__is_active=True, service__is_active=True)
        return qs
