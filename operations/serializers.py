from rest_framework import serializers

from common.serializers import LocalizedModelSerializer

from .models import Branch, Contract, Inventory, Stakeholder, StockItem


class BranchSerializer(LocalizedModelSerializer):
    class Meta:
        model = Branch
        fields = (
            'id', 'name', 'name_ar', 'display_name', 'code',
            'address', 'phone', 'is_active', 'created_at',
        )


class StockItemSerializer(LocalizedModelSerializer):
    class Meta:
        model = StockItem
        fields = (
            'id', 'name', 'name_ar', 'display_name', 'sku',
            'category', 'unit', 'min_quantity', 'is_active',
        )


class InventorySerializer(serializers.ModelSerializer):
    branch_id = serializers.IntegerField(source='branch.id', read_only=True)
    stock_item_id = serializers.IntegerField(source='stock_item.id', read_only=True)
    stock_item = StockItemSerializer(read_only=True)

    class Meta:
        model = Inventory
        fields = ('id', 'branch_id', 'stock_item_id', 'stock_item', 'quantity', 'updated_at')


class InventoryWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Inventory
        fields = ('id', 'branch', 'stock_item', 'quantity')


class StakeholderSerializer(LocalizedModelSerializer):
    class Meta:
        model = Stakeholder
        fields = (
            'id', 'type', 'name', 'name_ar', 'display_name', 'phone', 'email',
            'contact_person', 'address', 'tax_id', 'notes', 'is_active', 'created_at',
        )


class ContractSerializer(serializers.ModelSerializer):
    branch_id = serializers.IntegerField(source='branch.id', read_only=True)
    party_id = serializers.SerializerMethodField()

    class Meta:
        model = Contract
        fields = (
            'id', 'contract_number', 'party_type', 'party_id', 'branch_id',
            'purpose', 'title', 'start_date', 'end_date', 'status',
            'monthly_value', 'terms', 'notes', 'created_at',
        )

    def get_party_id(self, obj):
        if obj.party_type == 'customer' and obj.customer_id:
            return obj.customer_id
        if obj.party_type == 'stakeholder' and obj.stakeholder_id:
            return obj.stakeholder_id
        return None


class ContractWriteSerializer(serializers.ModelSerializer):
    party_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Contract
        fields = (
            'id', 'contract_number', 'party_type', 'party_id', 'branch',
            'purpose', 'title', 'start_date', 'end_date', 'status',
            'monthly_value', 'terms', 'notes',
        )

    def _apply_party(self, validated_data, party_id):
        party_type = validated_data.get('party_type')
        validated_data['customer'] = None
        validated_data['stakeholder'] = None
        if party_type == 'customer':
            validated_data['customer_id'] = party_id
        elif party_type == 'stakeholder':
            validated_data['stakeholder_id'] = party_id
        return validated_data

    def create(self, validated_data):
        party_id = validated_data.pop('party_id')
        validated_data = self._apply_party(validated_data, party_id)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        party_id = validated_data.pop('party_id', None)
        if party_id is not None:
            validated_data = self._apply_party(validated_data, party_id)
        return super().update(instance, validated_data)
