from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AcademicYearViewSet, TermViewSet, CourseViewSet,
    GradeLevelViewSet, SubjectViewSet, ClassroomViewSet,
    ClassroomSubjectViewSet, StudentViewSet, EnrollmentViewSet,
    OfficialDocumentViewSet, ScheduleSlotViewSet
)

router = DefaultRouter()
router.register(r'academic-years', AcademicYearViewSet)
router.register(r'terms', TermViewSet)
router.register(r'courses', CourseViewSet)
router.register(r'grade-levels', GradeLevelViewSet)
router.register(r'subjects', SubjectViewSet)
router.register(r'classrooms', ClassroomViewSet)
router.register(r'classroom-subjects', ClassroomSubjectViewSet)
router.register(r'students', StudentViewSet)
router.register(r'enrollments', EnrollmentViewSet)
router.register(r'documents', OfficialDocumentViewSet)
router.register(r'schedules', ScheduleSlotViewSet)

urlpatterns = [
    path('', include(router.urls)),
]

