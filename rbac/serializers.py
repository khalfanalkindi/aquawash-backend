from rest_framework import serializers

from operations.models import UserBranch
from rbac.services import get_user_permission_codes

from .models import Permission, Role, RolePermission, User, UserPermission


class UserSerializer(serializers.ModelSerializer):
    role_name = serializers.CharField(source='role.name', read_only=True)
    role_code = serializers.CharField(source='role.code', read_only=True, allow_null=True)
    role_id = serializers.IntegerField(source='role.id', read_only=True, allow_null=True)
    role = serializers.SerializerMethodField()
    branch_ids = serializers.SerializerMethodField()
    default_branch_id = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            'id', 'username', 'full_name', 'role', 'role_id', 'role_name', 'role_code',
            'is_active', 'last_login', 'branch_ids', 'default_branch_id', 'permissions',
        )

    def get_role(self, obj):
        if obj.role and obj.role.code:
            # Manager portal access matches admin in the frontend
            if obj.role.code == 'manager':
                return 'admin'
            return obj.role.code
        return 'admin'

    def get_branch_ids(self, obj):
        return list(
            UserBranch.objects.filter(user=obj).values_list('branch_id', flat=True)
        )

    def get_default_branch_id(self, obj):
        default = UserBranch.objects.filter(user=obj, is_default=True).first()
        if default:
            return default.branch_id
        first = UserBranch.objects.filter(user=obj).first()
        return first.branch_id if first else None

    def get_permissions(self, obj):
        return get_user_permission_codes(obj)


class UserWriteSerializer(serializers.ModelSerializer):
    branch_ids = serializers.ListField(
        child=serializers.IntegerField(),
        write_only=True,
        required=False,
        default=list,
    )
    default_branch_id = serializers.IntegerField(write_only=True, required=False, allow_null=True)
    password = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = User
        fields = (
            'id', 'username', 'full_name', 'role', 'is_active',
            'branch_ids', 'default_branch_id', 'password',
        )

    def _sync_branches(self, user, branch_ids, default_branch_id):
        UserBranch.objects.filter(user=user).delete()
        if not branch_ids:
            return
        default_id = default_branch_id or branch_ids[0]
        for branch_id in branch_ids:
            UserBranch.objects.create(
                user=user,
                branch_id=branch_id,
                is_default=(branch_id == default_id),
            )

    def create(self, validated_data):
        branch_ids = validated_data.pop('branch_ids', [])
        default_branch_id = validated_data.pop('default_branch_id', None)
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_password(validated_data['username'])
        user.save()
        self._sync_branches(user, branch_ids, default_branch_id)
        return user

    def update(self, instance, validated_data):
        branch_ids = validated_data.pop('branch_ids', None)
        default_branch_id = validated_data.pop('default_branch_id', None)
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        if branch_ids is not None:
            self._sync_branches(instance, branch_ids, default_branch_id)
        return instance


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=6)


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ('id', 'code', 'name', 'module', 'description', 'is_active')


class RoleSerializer(serializers.ModelSerializer):
    permission_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ('id', 'code', 'name', 'description', 'is_active', 'created_at', 'permission_count')

    def get_permission_count(self, obj):
        return obj.role_permissions.count()


class RolePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RolePermission
        fields = ('id', 'role', 'permission')


class UserPermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPermission
        fields = ('id', 'user', 'permission')
