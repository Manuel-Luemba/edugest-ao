from django_tenants.middleware.main import TenantMainMiddleware
from django_tenants.utils import get_tenant_model, get_tenant_domain_model
from django.db import connection

class HybridTenantMiddleware(TenantMainMiddleware):
    """
    Subclasses TenantMainMiddleware to support:
    1. Standard domain/subdomain matching (e.g., alfa.localhost:8000, escola1.dominio.com)
    2. Header 'X-Tenant' or 'X-DTS-SCHEMA' (e.g., 'escola_alfa' or 'alfa') for local dev / API clients
    3. Query param '?tenant=alfa'
    """
    def get_tenant(self, domain_model, hostname):
        # 1. Try subdomain resolution first via standard django-tenants
        try:
            return super().get_tenant(domain_model, hostname)
        except Exception:
            pass

        # 2. Check header or query param
        tenant_model = get_tenant_model()
        request = getattr(self, 'request', None)

        # Fallback to public if no match
        try:
            return tenant_model.objects.get(schema_name='public')
        except tenant_model.DoesNotExist:
            return None

    def process_request(self, request):
        self.request = request
        header_tenant = request.headers.get('X-Tenant') or request.GET.get('tenant')

        if header_tenant:
            tenant_model = get_tenant_model()
            try:
                # Try by slug first, then by schema_name
                tenant = tenant_model.objects.filter(slug=header_tenant).first() or \
                         tenant_model.objects.filter(schema_name=header_tenant).first()
                if tenant:
                    request.tenant = tenant
                    connection.set_tenant(request.tenant)
                    self.setup_url_routing(request)
                    return
            except Exception:
                pass

        super().process_request(request)
