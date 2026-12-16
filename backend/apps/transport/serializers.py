from rest_framework import serializers
from .models import Vehicle, Route, RouteStop, StudentTransportSubscription

class RouteStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = RouteStop
        fields = '__all__'

class VehicleSerializer(serializers.ModelSerializer):
    active_routes_count = serializers.SerializerMethodField()

    class Meta:
        model = Vehicle
        fields = '__all__'

    def get_active_routes_count(self, obj):
        return obj.routes.filter(is_active=True).count()

class RouteSerializer(serializers.ModelSerializer):
    vehicle_plate = serializers.ReadOnlyField(source='vehicle.plate_number')
    vehicle_model = serializers.ReadOnlyField(source='vehicle.model_name')
    driver_name = serializers.ReadOnlyField(source='vehicle.driver_name')
    driver_phone = serializers.ReadOnlyField(source='vehicle.driver_phone')
    stops = RouteStopSerializer(many=True, read_only=True)
    total_students = serializers.SerializerMethodField()

    class Meta:
        model = Route
        fields = [
            'id', 'name', 'description', 'vehicle', 'vehicle_plate',
            'vehicle_model', 'driver_name', 'driver_phone', 'monthly_fee',
            'is_active', 'stops', 'total_students'
        ]

    def get_total_students(self, obj):
        return obj.subscriptions.filter(is_active=True).count()

class StudentTransportSubscriptionSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.full_name')
    student_number = serializers.ReadOnlyField(source='student.student_number')
    parent_phone = serializers.ReadOnlyField(source='student.parent_phone')
    route_name = serializers.ReadOnlyField(source='route.name')
    stop_name = serializers.ReadOnlyField(source='stop.name')
    pickup_time = serializers.ReadOnlyField(source='stop.pickup_time')
    vehicle_plate = serializers.ReadOnlyField(source='route.vehicle.plate_number')
    driver_name = serializers.ReadOnlyField(source='route.vehicle.driver_name')
    driver_phone = serializers.ReadOnlyField(source='route.vehicle.driver_phone')

    class Meta:
        model = StudentTransportSubscription
        fields = '__all__'
