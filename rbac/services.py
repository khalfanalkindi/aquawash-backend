from .models import Permission, RolePermission, UserPermission


def get_user_permission_codes(user) -> list[str]:
    if user is None or not user.is_active:
        return []

    if user.is_superuser:
        return list(
            Permission.objects.filter(is_active=True).values_list('code', flat=True)
        )

    role_ids = []
    if user.role_id:
        role_ids.append(user.role_id)

    role_permission_ids = RolePermission.objects.filter(
        role_id__in=role_ids,
        permission__is_active=True,
    ).values_list('permission__code', flat=True)

    direct_permission_ids = UserPermission.objects.filter(
        user=user,
        permission__is_active=True,
    ).values_list('permission__code', flat=True)

    return sorted(set(role_permission_ids) | set(direct_permission_ids))
