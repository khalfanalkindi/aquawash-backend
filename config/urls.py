from django.contrib import admin
from django.urls import include, path

from .views import health_check

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health-check'),
    path('api/auth/', include('rbac.urls')),
    path('api/common/', include('common.urls')),
    path('api/catalog/', include('catalog.urls')),
    path('api/sales/', include('sales.urls')),
    path('api/', include('operations.urls')),
]
