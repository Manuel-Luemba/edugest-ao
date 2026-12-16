from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import AnnouncementViewSet, DisciplinaryOccurrenceViewSet

router = DefaultRouter()
router.register(r'announcements', AnnouncementViewSet)
router.register(r'disciplinary', DisciplinaryOccurrenceViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
