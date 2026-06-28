from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from catalog.models import Product
from common.models import ListChild
from operations.models import Branch

from .models import Customer, Invoice, InvoiceItem, Payment


class CustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customer
        fields = (
            'id', 'type', 'custom_id', 'name', 'name_ar', 'phone', 'email',
            'contact_person', 'address', 'tax_id', 'notes', 'created_at',
        )


class InvoiceItemSerializer(serializers.ModelSerializer):
    product_id = serializers.IntegerField(source='product.id', read_only=True, allow_null=True)

    class Meta:
        model = InvoiceItem
        fields = (
            'id', 'product_id', 'product_name', 'quantity',
            'unit_price', 'line_discount', 'total_price',
        )


class InvoiceSerializer(serializers.ModelSerializer):
    branch_id = serializers.IntegerField(source='branch.id', read_only=True, allow_null=True)
    branch_name = serializers.CharField(source='branch.name', read_only=True, allow_null=True)
    branch_name_ar = serializers.CharField(source='branch.name_ar', read_only=True, allow_null=True)
    branch_code = serializers.CharField(source='branch.code', read_only=True, allow_null=True)
    items = InvoiceItemSerializer(many=True, read_only=True)
    created_by = serializers.IntegerField(source='created_by.id', read_only=True)
    status = serializers.CharField(source='status.code', read_only=True)

    class Meta:
        model = Invoice
        fields = (
            'id', 'invoice_number', 'branch_id', 'branch_name', 'branch_name_ar', 'branch_code',
            'customer_phone', 'customer_name',
            'order_tag', 'items', 'subtotal', 'discount', 'total', 'status',
            'payment_method', 'notes', 'created_by', 'created_at',
        )


class InvoiceItemWriteSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    line_discount = serializers.DecimalField(max_digits=10, decimal_places=3, required=False, default=0)


class InvoiceWriteSerializer(serializers.Serializer):
    branch_id = serializers.IntegerField()
    customer_phone = serializers.CharField(required=False, allow_blank=True)
    customer_name = serializers.CharField(required=False, allow_blank=True)
    order_tag = serializers.CharField(required=False, allow_blank=True)
    items = InvoiceItemWriteSerializer(many=True)
    discount = serializers.DecimalField(max_digits=10, decimal_places=3, default=0)
    payment_method = serializers.ChoiceField(choices=['cash', 'card', 'transfer'])
    notes = serializers.CharField(required=False, allow_blank=True)
    status = serializers.ChoiceField(
        choices=['pending', 'completed', 'cancelled'],
        default='completed',
    )

    def _get_list_child(self, parent_code, child_code):
        return ListChild.objects.get(parent__code=parent_code, code=child_code)

    def _generate_invoice_number(self):
        prefix = 'INV'
        year = timezone.now().year
        last = Invoice.objects.filter(invoice_number__startswith=f'{prefix}-{year}').order_by('-id').first()
        if last:
            try:
                seq = int(last.invoice_number.split('-')[-1]) + 1
            except ValueError:
                seq = 1
        else:
            seq = 1
        return f'{prefix}-{year}-{seq:03d}'

    @transaction.atomic
    def create(self, validated_data):
        request = self.context['request']
        user = request.user
        branch = Branch.objects.get(pk=validated_data['branch_id'])
        status = self._get_list_child('invoice_status', validated_data.get('status', 'completed'))
        payment_status = self._get_list_child('payment_status', 'paid')
        payment_method_child = self._get_list_child('payment_method', validated_data['payment_method'])

        items_data = validated_data['items']
        subtotal = 0
        for item_data in items_data:
            product = Product.objects.get(pk=item_data['product_id'])
            subtotal += product.price * item_data['quantity']

        discount = validated_data.get('discount', 0)
        total = subtotal - discount

        invoice = Invoice.objects.create(
            invoice_number=self._generate_invoice_number(),
            branch=branch,
            customer_phone=validated_data.get('customer_phone', ''),
            customer_name=validated_data.get('customer_name', ''),
            order_tag=validated_data.get('order_tag', ''),
            subtotal=subtotal,
            discount=discount,
            total=total,
            status=status,
            payment_status=payment_status,
            payment_method=validated_data['payment_method'],
            notes=validated_data.get('notes', ''),
            created_by=user,
        )

        for item_data in items_data:
            product = Product.objects.get(pk=item_data['product_id'])
            line_discount = item_data.get('line_discount', 0)
            line_subtotal = product.price * item_data['quantity']
            InvoiceItem.objects.create(
                invoice=invoice,
                product=product,
                product_name=product.name,
                quantity=item_data['quantity'],
                unit_price=product.price,
                line_discount=line_discount,
                total_price=line_subtotal - line_discount,
            )

        Payment.objects.create(
            invoice=invoice,
            amount=total,
            method=payment_method_child,
            status=payment_status,
            created_by=user,
            paid_at=timezone.now(),
        )

        return invoice
