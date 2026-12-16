from rest_framework import serializers
from .models import EvaluationType, Grade, Attendance

class EvaluationTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = EvaluationType
        fields = '__all__'

class GradeSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='enrollment.student.full_name')
    student_number = serializers.ReadOnlyField(source='enrollment.student.student_number')
    subject_name = serializers.ReadOnlyField(source='classroom_subject.subject.name')
    evaluation_type_name = serializers.ReadOnlyField(source='evaluation_type.name')
    evaluation_type_code = serializers.ReadOnlyField(source='evaluation_type.code')

    class Meta:
        model = Grade
        fields = [
            'id', 'enrollment', 'student_name', 'student_number',
            'classroom_subject', 'subject_name', 'term', 'evaluation_type',
            'evaluation_type_name', 'evaluation_type_code', 'score',
            'date_recorded', 'recorded_by'
        ]

class AttendanceSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='enrollment.student.full_name')
    student_number = serializers.ReadOnlyField(source='enrollment.student.student_number')
    subject_name = serializers.ReadOnlyField(source='classroom_subject.subject.name')

    class Meta:
        model = Attendance
        fields = [
            'id', 'enrollment', 'student_name', 'student_number',
            'classroom_subject', 'subject_name', 'date', 'status',
            'notes', 'recorded_by'
        ]
