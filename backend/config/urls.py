from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django_tenants.utils import get_tenant

@api_view(['GET'])
@permission_classes([AllowAny])
def current_school_info(request):
    """Returns basic settings and branding for the current tenant school"""
    tenant = getattr(request, 'tenant', None)
    if not tenant:
        return Response({'name': 'EduGest Multitenant', 'schema_name': 'public'})
    return Response({
        'id': tenant.id,
        'name': tenant.name,
        'slug': tenant.slug,
        'schema_name': tenant.schema_name,
        'academic_system': tenant.academic_system,
        'currency': tenant.currency,
        'logo_url': tenant.logo_url,
        'plan': tenant.plan,
        'enabled_modules': getattr(tenant, 'enabled_modules', {}),
        'phone': tenant.phone,
        'email': tenant.email,
        'address': tenant.address,
    })

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path('api/school/info/', current_school_info, name='school-info'),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/academic/', include('apps.academic.urls')),
    path('api/evaluations/', include('apps.evaluations.urls')),
    path('api/finance/', include('apps.finance.urls')),
    path('api/communications/', include('apps.communications.urls')),
    path('api/audit/', include('apps.audit.urls')),
    path('api/transport/', include('apps.transport.urls')),
    path('api/library/', include('apps.library.urls')),
    path('api/admissions/', include('apps.admissions.urls')),
]
