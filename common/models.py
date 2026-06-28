from django.conf import settings
from django.db import models


class ListParent(models.Model):
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=150)
    description = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'list_parents'

    def __str__(self):
        return self.code


class ListChild(models.Model):
    parent = models.ForeignKey(ListParent, on_delete=models.CASCADE, related_name='children')
    code = models.CharField(max_length=100)
    name = models.CharField(max_length=150)
    name_ar = models.CharField(max_length=150, blank=True)
    sort_order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'list_children'
        unique_together = ('parent', 'code')
        ordering = ['sort_order', 'name']

    def __str__(self):
        return f'{self.parent.code}:{self.code}'


class ShopSettings(models.Model):
    shop_name = models.CharField(max_length=150)
    shop_name_ar = models.CharField(max_length=150, blank=True)
    tagline = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    address = models.CharField(max_length=255, blank=True)
    currency = models.CharField(max_length=10, default='OMR')
    invoice_prefix = models.CharField(max_length=20, default='INV')
    receipt_footer = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'shop_settings'
        verbose_name_plural = 'shop settings'

    def __str__(self):
        return self.shop_name


class AuditLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=50)
    entity_type = models.CharField(max_length=100)
    entity_id = models.BigIntegerField(null=True, blank=True)
    old_values = models.JSONField(null=True, blank=True)
    new_values = models.JSONField(null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_log'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.action} {self.entity_type}'
