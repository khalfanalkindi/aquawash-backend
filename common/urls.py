from django.urls import path

from .views import ListChildrenView, ListParentsView, LocalesView, PermissionRegistryView, ShopSettingsView

urlpatterns = [
    path('locales/', LocalesView.as_view(), name='locales'),
    path('permission-registry/', PermissionRegistryView.as_view(), name='permission-registry'),
    path('shop-settings/', ShopSettingsView.as_view(), name='shop-settings'),
    path('lists/parents/', ListParentsView.as_view(), name='list-parents'),
    path('lists/children/', ListChildrenView.as_view(), name='list-children'),
]
