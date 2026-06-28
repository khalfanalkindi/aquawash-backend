from django.conf import settings
from django.db import models

from catalog.models import Product
from common.models import ListChild


class Customer(models.Model):
    TYPE_CHOICES = [
        ('individual', 'Individual'),
        ('company', 'Company'),
    ]

    type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='individual')
    custom_id = models.CharField(max_length=50, blank=True, db_index=True)
    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    contact_person = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'customers'

    def __str__(self):
        return self.name


class Invoice(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('card', 'Card'),
        ('transfer', 'Transfer'),
    ]

    invoice_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(
        'operations.Branch',
        on_delete=models.PROTECT,
        related_name='invoices',
        null=True,
        blank=True,
    )
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices',
    )
    customer_name = models.CharField(max_length=255, blank=True)
    customer_phone = models.CharField(max_length=30, blank=True)
    order_tag = models.CharField(max_length=50, blank=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=3)
    discount = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=3)
    status = models.ForeignKey(
        ListChild,
        on_delete=models.PROTECT,
        related_name='invoices_by_status',
    )
    payment_status = models.ForeignKey(
        ListChild,
        on_delete=models.PROTECT,
        related_name='invoices_by_payment_status',
    )
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='cash')
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='invoices',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'invoices'
        ordering = ['-created_at']

    def __str__(self):
        return self.invoice_number


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoice_items',
    )
    product_name = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=3)
    line_discount = models.DecimalField(max_digits=10, decimal_places=3, default=0)
    total_price = models.DecimalField(max_digits=10, decimal_places=3)

    class Meta:
        db_table = 'invoice_items'

    def __str__(self):
        return f'{self.invoice.invoice_number} - {self.product_name}'


class Payment(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=3)
    method = models.ForeignKey(
        ListChild,
        on_delete=models.PROTECT,
        related_name='payments_by_method',
    )
    status = models.ForeignKey(
        ListChild,
        on_delete=models.PROTECT,
        related_name='payments_by_status',
    )
    reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='payments',
    )
    paid_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'payments'
        ordering = ['-paid_at']

    def __str__(self):
        return f'{self.invoice.invoice_number} - {self.amount}'
