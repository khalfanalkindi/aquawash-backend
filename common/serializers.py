from rest_framework import serializers

from .models import ListChild, ListParent, ShopSettings


class LocalizedModelSerializer(serializers.ModelSerializer):
    """Adds `display_name` based on request locale (?lang= or Accept-Language)."""

    display_name = serializers.SerializerMethodField()

    def get_locale(self) -> str:
        request = self.context.get('request')
        if request is None:
            return 'en'
        return getattr(request, 'LANGUAGE_CODE', 'en')

    def get_display_name(self, obj):
        locale = self.get_locale()
        if locale == 'ar' and getattr(obj, 'name_ar', None):
            return obj.name_ar
        return obj.name


class ListParentSerializer(LocalizedModelSerializer):
    class Meta:
        model = ListParent
        fields = ('id', 'code', 'name', 'display_name', 'description', 'is_active')


class ListChildSerializer(LocalizedModelSerializer):
    parent_code = serializers.CharField(source='parent.code', read_only=True)

    class Meta:
        model = ListChild
        fields = (
            'id', 'parent_id', 'parent_code', 'code', 'name', 'name_ar',
            'display_name', 'sort_order', 'is_active',
        )


class ShopSettingsSerializer(serializers.ModelSerializer):
    display_shop_name = serializers.SerializerMethodField()
    display_tagline = serializers.SerializerMethodField()

    class Meta:
        model = ShopSettings
        fields = (
            'id', 'shop_name', 'shop_name_ar', 'display_shop_name',
            'tagline', 'display_tagline', 'phone', 'address',
            'currency', 'invoice_prefix', 'receipt_footer', 'updated_at',
        )

    def _locale(self):
        request = self.context.get('request')
        return getattr(request, 'LANGUAGE_CODE', 'en') if request else 'en'

    def get_display_shop_name(self, obj):
        if self._locale() == 'ar' and obj.shop_name_ar:
            return obj.shop_name_ar
        return obj.shop_name

    def get_display_tagline(self, obj):
        # tagline could be extended with tagline_ar later
        return obj.tagline
