from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Application
from .serializers import ApplicationSerializer

class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all().select_related('desired_grade_level', 'academic_year').order_by('-created_at')
    serializer_class = ApplicationSerializer

    def get_permissions(self):
        # Permite submissão pública (candidatura online aberta)
        if self.action in ['create', 'check_status']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    @action(detail=False, methods=['get'])
    def check_status(self, request):
        code = request.query_params.get('code')
        if not code:
            return Response({'error': 'Código é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)
        app = Application.objects.filter(code__iexact=code.strip()).first()
        if not app:
            return Response({'error': 'Candidatura não localizada'}, status=status.HTTP_404_NOT_FOUND)
        serializer = self.get_serializer(app)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def approve(self, request, pk=None):
        app = self.get_object()
        app.status = 'APPROVED'
        app.save()
        return Response({'message': f'Candidatura de {app.candidate_name} aprovada com sucesso.'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def reject(self, request, pk=None):
        app = self.get_object()
        app.status = 'REJECTED'
        app.save()
        return Response({'message': f'Candidatura de {app.candidate_name} rejeitada.'})
