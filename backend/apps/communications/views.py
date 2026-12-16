from rest_framework import viewsets, permissions
from .models import Announcement, DisciplinaryOccurrence
from .serializers import AnnouncementSerializer, DisciplinaryOccurrenceSerializer

class AnnouncementViewSet(viewsets.ModelViewSet):
    queryset = Announcement.objects.all().select_related('author')
    serializer_class = AnnouncementSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def get_queryset(self):
        user = self.request.user
        qs = self.queryset
        if user.is_authenticated and not user.is_school_admin:
            # Filter announcements meant for this role or ALL
            return qs.filter(target_role__in=['ALL', user.role])
        return qs

class DisciplinaryOccurrenceViewSet(viewsets.ModelViewSet):
    queryset = DisciplinaryOccurrence.objects.all().select_related('student', 'reported_by')
    serializer_class = DisciplinaryOccurrenceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(reported_by=self.request.user)

    def get_queryset(self):
        qs = self.queryset
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        return qs
