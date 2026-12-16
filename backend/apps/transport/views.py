from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Vehicle, Route, RouteStop, StudentTransportSubscription
from .serializers import (
    VehicleSerializer, RouteSerializer, RouteStopSerializer,
    StudentTransportSubscriptionSerializer
)

class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all().order_by('plate_number')
    serializer_class = VehicleSerializer
    permission_classes = [permissions.IsAuthenticated]

class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.all().select_related('vehicle').prefetch_related('stops', 'subscriptions').order_by('name')
    serializer_class = RouteSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=['get'])
    def passengers(self, request, pk=None):
        """Lista nominal de alunos inscritos na rota (Folha de bordo do motorista)"""
        route = self.get_object()
        subs = route.subscriptions.filter(is_active=True).select_related('student', 'stop')
        serializer = StudentTransportSubscriptionSerializer(subs, many=True)
        return Response({
            'route_name': route.name,
            'vehicle': f"{route.vehicle.model_name} ({route.vehicle.plate_number})" if route.vehicle else 'Não atribuído',
            'driver': f"{route.vehicle.driver_name} - Tel: {route.vehicle.driver_phone}" if route.vehicle else 'Não atribuído',
            'total_passengers': subs.count(),
            'passengers': serializer.data
        })

class RouteStopViewSet(viewsets.ModelViewSet):
    queryset = RouteStop.objects.all().order_by('route', 'order')
    serializer_class = RouteStopSerializer
    permission_classes = [permissions.IsAuthenticated]

class StudentTransportSubscriptionViewSet(viewsets.ModelViewSet):
    queryset = StudentTransportSubscription.objects.all().select_related(
        'student', 'route__vehicle', 'stop', 'academic_year'
    ).order_by('route', 'student__full_name')
    serializer_class = StudentTransportSubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        route_id = self.request.query_params.get('route')
        student_id = self.request.query_params.get('student')
        if route_id:
            qs = qs.filter(route_id=route_id)
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs
