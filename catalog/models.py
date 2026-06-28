from django.db import models

from common.models import ListChild


class Entity(models.Model):
    name = models.CharField(max_length=150)
    name_ar = models.CharField(max_length=150, blank=True)
    category = models.ForeignKey(
        ListChild,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='entities',
    )
    description = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'entities'
        verbose_name_plural = 'entities'

    def __str__(self):
        return self.name


class LaundryService(models.Model):
    name = models.CharField(max_length=150)
    name_ar = models.CharField(max_length=150, blank=True)
    description = models.CharField(max_length=255, blank=True)
    duration_minutes = models.PositiveIntegerField(null=True, blank=True)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'laundry_services'

    def __str__(self):
        return self.name


class Product(models.Model):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name='products')
    service = models.ForeignKey(LaundryService, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=3)
    icon = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        unique_together = ('entity', 'service')

    def __str__(self):
        return self.name
