from rest_framework import serializers
from .models import (
    AcademicYear, Term, Course, GradeLevel,
    Subject, Classroom, ClassroomSubject, Student, Enrollment,
    OfficialDocument, ScheduleSlot
)

from apps.authentication.serializers import UserSerializer

class TermSerializer(serializers.ModelSerializer):
    class Meta:
        model = Term
        fields = '__all__'

class AcademicYearSerializer(serializers.ModelSerializer):
    terms = TermSerializer(many=True, read_only=True)

    class Meta:
        model = AcademicYear
        fields = '__all__'

class CourseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = '__all__'

class GradeLevelSerializer(serializers.ModelSerializer):
    course_name = serializers.ReadOnlyField(source='course.name')

    class Meta:
        model = GradeLevel
        fields = ['id', 'course', 'course_name', 'name', 'order']

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = '__all__'

class ClassroomSubjectSerializer(serializers.ModelSerializer):
    subject_name = serializers.ReadOnlyField(source='subject.name')
    subject_code = serializers.ReadOnlyField(source='subject.code')
    teacher_name = serializers.ReadOnlyField(source='teacher.full_name')

    class Meta:
        model = ClassroomSubject
        fields = ['id', 'classroom', 'subject', 'subject_name', 'subject_code', 'teacher', 'teacher_name', 'workload_hours']

class ClassroomSerializer(serializers.ModelSerializer):
    academic_year_name = serializers.ReadOnlyField(source='academic_year.name')
    grade_level_name = serializers.ReadOnlyField(source='grade_level.name')
    head_teacher_name = serializers.ReadOnlyField(source='head_teacher.full_name')
    subjects = ClassroomSubjectSerializer(many=True, read_only=True)
    total_students = serializers.SerializerMethodField()

    class Meta:
        model = Classroom
        fields = [
            'id', 'academic_year', 'academic_year_name', 'grade_level',
            'grade_level_name', 'name', 'shift', 'room_number',
            'capacity', 'head_teacher', 'head_teacher_name',
            'subjects', 'total_students'
        ]

    def get_total_students(self, obj):
        return obj.enrollments.filter(status='ACTIVE').count()

class StudentSerializer(serializers.ModelSerializer):
    current_classroom = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            'id', 'user', 'student_number', 'full_name', 'gender',
            'birth_date', 'bi_number', 'parent_name', 'parent_phone',
            'parent_email', 'address', 'naturalidade', 'created_at', 'current_classroom'
        ]

    def get_current_classroom(self, obj):
        latest_enrollment = obj.enrollments.order_by('-id').first()
        if latest_enrollment:
            return {
                'id': latest_enrollment.classroom.id,
                'name': latest_enrollment.classroom.name,
                'grade_level': latest_enrollment.classroom.grade_level.name,
                'status': latest_enrollment.status
            }
        return None

class EnrollmentSerializer(serializers.ModelSerializer):
    student_details = StudentSerializer(source='student', read_only=True)
    classroom_name = serializers.ReadOnlyField(source='classroom.name')
    grade_level_name = serializers.ReadOnlyField(source='classroom.grade_level.name')
    academic_year_name = serializers.ReadOnlyField(source='academic_year.name')

    class Meta:
        model = Enrollment
        fields = [
            'id', 'student', 'student_details', 'classroom', 'classroom_name',
            'grade_level_name', 'academic_year', 'academic_year_name',
            'enrollment_date', 'status', 'final_result'
        ]


class OfficialDocumentSerializer(serializers.ModelSerializer):
    student_name = serializers.ReadOnlyField(source='student.full_name')
    student_number = serializers.ReadOnlyField(source='student.student_number')
    classroom_name = serializers.ReadOnlyField(source='enrollment.classroom.name')
    grade_level_name = serializers.ReadOnlyField(source='enrollment.classroom.grade_level.name')
    academic_year_name = serializers.ReadOnlyField(source='academic_year.name')

    class Meta:
        model = OfficialDocument
        fields = [
            'id', 'document_code', 'document_type', 'enrollment', 'student',
            'student_name', 'student_number', 'classroom_name', 'grade_level_name',
            'academic_year', 'academic_year_name', 'issue_date', 'purpose',
            'signatory_title', 'is_valid', 'created_at'
        ]
        read_only_fields = ['document_code', 'issue_date', 'created_at']


class ScheduleSlotSerializer(serializers.ModelSerializer):
    subject_name = serializers.ReadOnlyField(source='subject.name')
    subject_code = serializers.ReadOnlyField(source='subject.code')
    teacher_name = serializers.ReadOnlyField(source='teacher.full_name')
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = ScheduleSlot
        fields = [
            'id', 'classroom', 'day_of_week', 'day_name',
            'start_time', 'end_time', 'subject', 'subject_name',
            'subject_code', 'teacher', 'teacher_name', 'room'
        ]

