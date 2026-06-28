from rest_framework.permissions import IsAuthenticated

from rbac.drf_permissions import HasPermission


class PermissionMapMixin:
    permission_classes = [IsAuthenticated, HasPermission]
    permission_map: dict[str, str | list[str]] = {}
