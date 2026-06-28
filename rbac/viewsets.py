from rest_framework import viewsets

from rbac.mixins import PermissionMapMixin
from rbac.drf_permissions import crud_permission_map

from .models import Permission, Role, RolePermission, User, UserPermission
from .serializers import (
    PermissionSerializer,
    RolePermissionSerializer,
    RoleSerializer,
    UserPermissionSerializer,
    UserSerializer,
    UserWriteSerializer,
)


class UserViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = crud_permission_map('users')
    queryset = User.objects.select_related('role').all().order_by('username')

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return UserWriteSerializer
        return UserSerializer


class RoleViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = {
        'list': 'roles.view',
        'retrieve': 'roles.view',
        'create': 'roles.manage',
        'update': 'roles.manage',
        'partial_update': 'roles.manage',
        'destroy': 'roles.manage',
    }
    queryset = Role.objects.all().order_by('name')
    serializer_class = RoleSerializer


class PermissionViewSet(PermissionMapMixin, viewsets.ReadOnlyModelViewSet):
    permission_map = {
        'list': 'permissions.view',
        'retrieve': 'permissions.view',
    }
    queryset = Permission.objects.filter(is_active=True).order_by('module', 'code')
    serializer_class = PermissionSerializer


class RolePermissionViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = {
        'list': 'permissions.assign',
        'retrieve': 'permissions.assign',
        'create': 'permissions.assign',
        'update': 'permissions.assign',
        'partial_update': 'permissions.assign',
        'destroy': 'permissions.assign',
    }
    queryset = RolePermission.objects.select_related('role', 'permission').all()
    serializer_class = RolePermissionSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        role_id = self.request.query_params.get('role_id')
        if role_id:
            qs = qs.filter(role_id=role_id)
        return qs


class UserPermissionViewSet(PermissionMapMixin, viewsets.ModelViewSet):
    permission_map = {
        'list': 'permissions.assign',
        'retrieve': 'permissions.assign',
        'create': 'permissions.assign',
        'update': 'permissions.assign',
        'partial_update': 'permissions.assign',
        'destroy': 'permissions.assign',
    }
    queryset = UserPermission.objects.select_related('user', 'permission').all()
    serializer_class = UserPermissionSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        user_id = self.request.query_params.get('user_id')
        if user_id:
            qs = qs.filter(user_id=user_id)
        return qs
