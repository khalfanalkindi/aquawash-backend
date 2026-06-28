from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from rbac.permission_registry import get_permission_definitions

from .i18n import SUPPORTED_LOCALES
from .models import ListChild, ListParent, ShopSettings
from .serializers import ListChildSerializer, ListParentSerializer, ShopSettingsSerializer


class PermissionRegistryView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({'permissions': get_permission_definitions()})


class LocalesView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            'supported': list(SUPPORTED_LOCALES),
            'current': getattr(request, 'LANGUAGE_CODE', 'en'),
        })


class ShopSettingsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        settings_obj = ShopSettings.objects.first()
        if not settings_obj:
            from django.utils.translation import gettext as _
            return Response({'detail': _('Shop settings not configured')}, status=404)
        return Response(ShopSettingsSerializer(settings_obj, context={'request': request}).data)


class ListChildrenView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        parent_code = request.query_params.get('parent')
        qs = ListChild.objects.filter(is_active=True).select_related('parent')
        if parent_code:
            qs = qs.filter(parent__code=parent_code, parent__is_active=True)
        return Response(ListChildSerializer(qs, many=True, context={'request': request}).data)


class ListParentsView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        qs = ListParent.objects.filter(is_active=True)
        return Response(ListParentSerializer(qs, many=True, context={'request': request}).data)
