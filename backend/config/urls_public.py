from django.conf import settings
from django.contrib import admin
from django.urls import path, include
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from django_tenants.utils import schema_context
from apps.customers.models import Client
from apps.academic.models import OfficialDocument

@api_view(['GET'])
@permission_classes([AllowAny])
def public_verify_document(request):
    """
    Public QR-code verification endpoint accessible globally across any school tenant.
    """
    code = request.query_params.get('code')
    if not code:
        return Response({'error': 'Código do documento é obrigatório'}, status=400)

    # Search in all active school tenants
    tenants = Client.objects.filter(is_active=True).exclude(schema_name='public')
    for tenant in tenants:
        with schema_context(tenant.schema_name):
            doc = OfficialDocument.objects.filter(document_code__iexact=code.strip()).select_related(
                'student', 'enrollment__classroom__grade_level', 'academic_year'
            ).first()
            if doc:
                return Response({
                    'is_valid': doc.is_valid,
                    'document_code': doc.document_code,
                    'document_type': doc.document_type,
                    'document_type_display': doc.get_document_type_display(),
                    'student_name': doc.student.full_name,
                    'student_number': doc.student.student_number,
                    'bi_number': doc.student.bi_number or 'Não informado',
                    'naturalidade': doc.student.naturalidade or 'Luanda',
                    'classroom_name': doc.enrollment.classroom.name,
                    'grade_level': doc.enrollment.classroom.grade_level.name,
                    'academic_year': doc.academic_year.name,
                    'issue_date': doc.issue_date,
                    'purpose': doc.purpose,
                    'signatory_title': doc.signatory_title,
                    'school_name': tenant.name,
                    'school_address': tenant.address or 'Luanda, Angola',
                    'school_phone': tenant.phone or '',
                    'message': 'Documento Autêntico e Válido emitido pelo Sistema Integrado de Gestão Escolar (Certificado Digital).'
                })
    return Response({'is_valid': False, 'message': 'Documento não localizado no registo oficial.'}, status=404)

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path('api/saas/', include('apps.customers.urls')),
    path('api/auth/', include('apps.authentication.urls')),
    path('api/academic/documents/verify/', public_verify_document, name='public-verify-document'),
]
