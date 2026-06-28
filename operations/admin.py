from django.contrib import admin

from .models import Branch, Contract, Inventory, Stakeholder, StockItem, UserBranch


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'phone', 'is_active')
    search_fields = ('code', 'name')


@admin.register(UserBranch)
class UserBranchAdmin(admin.ModelAdmin):
    list_display = ('user', 'branch', 'is_default')


@admin.register(StockItem)
class StockItemAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'category', 'is_active')


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('branch', 'stock_item', 'quantity', 'updated_at')


@admin.register(Stakeholder)
class StakeholderAdmin(admin.ModelAdmin):
    list_display = ('name', 'type', 'phone', 'is_active')


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    list_display = ('contract_number', 'title', 'party_type', 'branch', 'status')
