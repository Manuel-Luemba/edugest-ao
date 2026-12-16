from rest_framework import serializers
from .models import Application

class ApplicationSerializer(serializers.ModelSerializer):
    grade_level_name = serializers.ReadOnlyField(source='desired_grade_level.name')
    academic_year_name = serializers.ReadOnlyField(source='academic_year.name')
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Application
        fields = [
            'id', 'code', 'candidate_name', 'birth_date', 'gender',
            'desired_grade_level', 'grade_level_name', 'academic_year',
            'academic_year_name', 'parent_name', 'parent_phone',
            'parent_email', 'previous_school', 'notes', 'status',
            'status_display', 'created_at'
        ]
        read_only_fields = ['code', 'status', 'created_at']
