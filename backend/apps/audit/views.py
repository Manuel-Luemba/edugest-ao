from rest_framework import viewsets, permissions, filters
from .models import AuditLog
from .serializers import AuditLogSerializer

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Endpoint somente leitura para visualização do rasto de auditoria.
    Apenas administradores e diretores escolares têm permissão.
    """
    queryset = AuditLog.objects.all().order_by('-timestamp')
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['actor_name', 'description', 'target_entity', 'ip_address']

    def get_queryset(self):
        qs = super().get_queryset()
        module = self.request.query_params.get('module')
        action = self.request.query_params.get('action')
        if module:
            qs = qs.filter(module=module)
        if action:
            qs = qs.filter(action=action)
        return qs
