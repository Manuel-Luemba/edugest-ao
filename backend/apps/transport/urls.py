from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    VehicleViewSet, RouteViewSet, RouteStopViewSet,
    StudentTransportSubscriptionViewSet
)

router = DefaultRouter()
router.register(r'vehicles', VehicleViewSet)
router.register(r'routes', RouteViewSet)
router.register(r'stops', RouteStopViewSet)
router.register(r'subscriptions', StudentTransportSubscriptionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
