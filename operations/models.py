from django.conf import settings
from django.db import models


class Branch(models.Model):
    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255, blank=True)
    code = models.CharField(max_length=50, unique=True)
    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'branches'
        ordering = ['name']

    def __str__(self):
        return self.name


class UserBranch(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='user_branches',
    )
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='user_branches')
    is_default = models.BooleanField(default=False)

    class Meta:
        db_table = 'user_branches'
        unique_together = ('user', 'branch')

    def __str__(self):
        return f'{self.user.username} @ {self.branch.code}'


class StockItem(models.Model):
    CATEGORY_CHOICES = [
        ('equipment', 'Equipment'),
        ('consumable', 'Consumable'),
        ('spare_part', 'Spare Part'),
    ]

    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255, blank=True)
    sku = models.CharField(max_length=50, unique=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    unit = models.CharField(max_length=30)
    min_quantity = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'stock_items'
        ordering = ['name']

    def __str__(self):
        return self.name


class Inventory(models.Model):
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='inventory')
    stock_item = models.ForeignKey(StockItem, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'
        unique_together = ('branch', 'stock_item')

    def __str__(self):
        return f'{self.branch.code} / {self.stock_item.sku}: {self.quantity}'


class Stakeholder(models.Model):
    TYPE_CHOICES = [
        ('supplier', 'Supplier'),
        ('driver', 'Driver'),
        ('partner', 'Partner'),
        ('other', 'Other'),
    ]

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    name = models.CharField(max_length=255)
    name_ar = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    contact_person = models.CharField(max_length=255, blank=True)
    address = models.CharField(max_length=255, blank=True)
    tax_id = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stakeholders'
        ordering = ['name']

    def __str__(self):
        return self.name


class Contract(models.Model):
    PARTY_TYPE_CHOICES = [
        ('customer', 'Customer'),
        ('stakeholder', 'Stakeholder'),
    ]
    PURPOSE_CHOICES = [
        ('laundry', 'Laundry Service'),
        ('supply', 'Supply'),
        ('maintenance', 'Maintenance'),
        ('logistics', 'Logistics'),
        ('other', 'Other'),
    ]
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('terminated', 'Terminated'),
    ]

    contract_number = models.CharField(max_length=50, unique=True)
    party_type = models.CharField(max_length=20, choices=PARTY_TYPE_CHOICES)
    customer = models.ForeignKey(
        'sales.Customer',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='contracts',
    )
    stakeholder = models.ForeignKey(
        Stakeholder,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='contracts',
    )
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='contracts')
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES)
    title = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    monthly_value = models.DecimalField(max_digits=10, decimal_places=3, null=True, blank=True)
    terms = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'contracts'
        ordering = ['-created_at']

    def __str__(self):
        return self.contract_number
