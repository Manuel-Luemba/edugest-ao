from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import EvaluationTypeViewSet, GradeViewSet, AttendanceViewSet

router = DefaultRouter()
router.register(r'types', EvaluationTypeViewSet)
router.register(r'grades', GradeViewSet)
router.register(r'attendances', AttendanceViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
