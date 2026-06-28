from django.db.models import Q
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from common.models import ListChild
from rbac.drf_permissions import crud_permission_map
from rbac.mixins import PermissionMapMixin

from .models import Customer, Invoice
from .serializers import (
    CustomerSerializer,
    InvoiceSerializer,
    InvoiceWriteSerializer,
)


class CustomerViewSet(viewsets.ModelViewSet):
    """Customers are shared with POS — any authenticated user may access."""
    permission_classes = [IsAuthenticated]
    queryset = Customer.objects.all().order_by('-created_at')
    serializer_class = CustomerSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        search = self.request.query_params.get('search', '').strip()
        if search:
            qs = qs.filter(
                Q(name__icontains=search)
                | Q(phone__icontains=search)
                | Q(custom_id__icontains=search)
            )
        return qs


class InvoiceViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = crud_permission_map('invoices')
    queryset = Invoice.objects.select_related('branch', 'status', 'created_by').prefetch_related('items')

    def get_serializer_class(self):
        if self.action == 'create':
            return InvoiceWriteSerializer
        return InvoiceSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        branch_id = self.request.query_params.get('branch_id')
        if branch_id:
            qs = qs.filter(branch_id=branch_id)
        status = self.request.query_params.get('status')
        if status:
            qs = qs.filter(status__code=status)
        return qs

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        invoice = serializer.save()
        output = InvoiceSerializer(invoice, context={'request': request})
        return Response(output.data, status=201)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        status_code = request.data.get('status')
        if status_code:
            instance.status = ListChild.objects.get(parent__code='invoice_status', code=status_code)
            instance.save(update_fields=['status', 'updated_at'])
        serializer = InvoiceSerializer(instance, context={'request': request})
        return Response(serializer.data)
