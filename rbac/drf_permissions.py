from rest_framework.permissions import BasePermission, IsAuthenticated

from rbac.services import get_user_permission_codes


class HasPermission(BasePermission):
    """Enforce permission codes from view.permission_map keyed by DRF action."""

    message = 'You do not have permission to perform this action.'

    def has_permission(self, request, view):
        perm_map = getattr(view, 'permission_map', None)
        if not perm_map:
            return True

        action = getattr(view, 'action', None)
        required = perm_map.get(action, getattr(view, 'default_permission', None))
        if required is None:
            return True
        if isinstance(required, str):
            required = [required]

        user_codes = set(get_user_permission_codes(request.user))
        return any(code in user_codes for code in required)


def crud_permission_map(prefix: str) -> dict[str, str]:
    return {
        'list': f'{prefix}.view',
        'retrieve': f'{prefix}.view',
        'create': f'{prefix}.create',
        'update': f'{prefix}.edit',
        'partial_update': f'{prefix}.edit',
        'destroy': f'{prefix}.delete',
    }
