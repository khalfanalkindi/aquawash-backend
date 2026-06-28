from django.contrib import admin

from .models import Permission, Role, RolePermission, User, UserPermission


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'is_active', 'created_at')


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'module', 'is_active')
    search_fields = ('code', 'name')


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'full_name', 'role', 'is_active', 'is_staff')
    search_fields = ('username', 'full_name')


admin.site.register(RolePermission)
admin.site.register(UserPermission)
