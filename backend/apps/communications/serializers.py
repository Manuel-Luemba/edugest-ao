from rest_framework import serializers
from .models import Announcement, DisciplinaryOccurrence

class AnnouncementSerializer(serializers.ModelSerializer):
    author_name = serializers.ReadOnlyField(source='author.full_name')

    class Meta:
        model = Announcement
        fields = ['id', 'title', 'content', 'target_role', 'is_urgent', 'published_at', 'author', 'author_name']

class DisciplinaryOccurrenceSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.full_name')
    student_number = serializers.ReadOnlyField(source='student.student_number')
    reported_by_name = serializers.ReadOnlyField(source='reported_by.full_name')

    class Meta:
        model = DisciplinaryOccurrence
        fields = [
            'id', 'student', 'student_name', 'student_number', 'incident_date',
            'title', 'description', 'severity', 'action_taken',
            'reported_by', 'reported_by_name', 'created_at'
        ]
