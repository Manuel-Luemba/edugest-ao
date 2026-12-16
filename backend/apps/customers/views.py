from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Client, Domain
from .serializers import ClientSerializer, DomainSerializer

class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all().order_by('-created_on')
    serializer_class = ClientSerializer
    permission_classes = [permissions.AllowAny] # In production set to IsAdminUser or custom SuperAdmin

    @action(detail=False, methods=['get'])
    def public_directory(self, request):
        """Returns list of active schools for selection or landing page"""
        clients = Client.objects.filter(is_active=True).exclude(schema_name='public')
        serializer = self.get_serializer(clients, many=True)
        return Response(serializer.data)
