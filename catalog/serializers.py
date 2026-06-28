from rest_framework import serializers

from common.serializers import LocalizedModelSerializer

from .models import Entity, LaundryService, Product


class EntitySerializer(LocalizedModelSerializer):
    category = serializers.CharField(source='category.code', read_only=True, allow_null=True)

    class Meta:
        model = Entity
        fields = (
            'id', 'name', 'name_ar', 'display_name', 'category',
            'description', 'icon', 'is_active',
        )


class EntityWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entity
        fields = ('id', 'name', 'name_ar', 'category', 'description', 'icon', 'is_active')


class LaundryServiceSerializer(LocalizedModelSerializer):
    duration_minutes = serializers.IntegerField(required=False, allow_null=True)

    class Meta:
        model = LaundryService
        fields = (
            'id', 'name', 'name_ar', 'display_name', 'description',
            'duration_minutes', 'icon', 'is_active',
        )


class ProductSerializer(LocalizedModelSerializer):
    entity_id = serializers.IntegerField(source='entity.id', read_only=True)
    service_id = serializers.IntegerField(source='service.id', read_only=True)

    class Meta:
        model = Product
        fields = (
            'id', 'entity_id', 'service_id', 'name', 'name_ar', 'display_name',
            'price', 'icon', 'is_active',
        )


class ProductWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ('id', 'entity', 'service', 'name', 'name_ar', 'price', 'icon', 'is_active')
