from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import (
    AcademicYear, Term, Course, GradeLevel,
    Subject, Classroom, ClassroomSubject, Student, Enrollment,
    OfficialDocument, ScheduleSlot
)
from .serializers import (
    AcademicYearSerializer, TermSerializer, CourseSerializer,
    GradeLevelSerializer, SubjectSerializer, ClassroomSerializer,
    ClassroomSubjectSerializer, StudentSerializer, EnrollmentSerializer,
    OfficialDocumentSerializer, ScheduleSlotSerializer
)


class AcademicYearViewSet(viewsets.ModelViewSet):
    queryset = AcademicYear.objects.all().order_by('-name')
    serializer_class = AcademicYearSerializer
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=['get'])
    def current(self, request):
        current_year = AcademicYear.objects.filter(is_current=True).first()
        if not current_year:
            current_year = AcademicYear.objects.first()
        if current_year:
            serializer = self.get_serializer(current_year)
            return Response(serializer.data)
        return Response({'detail': 'Nenhum ano letivo configurado'}, status=status.HTTP_404_NOT_FOUND)

class TermViewSet(viewsets.ModelViewSet):
    queryset = Term.objects.all().order_by('order')
    serializer_class = TermSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        year_id = self.request.query_params.get('academic_year')
        if year_id:
            return self.queryset.filter(academic_year_id=year_id)
        return self.queryset

class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all().order_by('name')
    serializer_class = CourseSerializer
    permission_classes = [permissions.IsAuthenticated]

class GradeLevelViewSet(viewsets.ModelViewSet):
    queryset = GradeLevel.objects.all().order_by('order')
    serializer_class = GradeLevelSerializer
    permission_classes = [permissions.IsAuthenticated]

class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all().order_by('name')
    serializer_class = SubjectSerializer
    permission_classes = [permissions.IsAuthenticated]

class ClassroomViewSet(viewsets.ModelViewSet):
    queryset = Classroom.objects.all().order_by('grade_level__order', 'name')
    serializer_class = ClassroomSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        year_id = self.request.query_params.get('academic_year')
        if year_id:
            qs = qs.filter(academic_year_id=year_id)
        # If user is teacher, option to filter classes taught by teacher
        if self.request.user.role == 'TEACHER':
            is_my_classes = self.request.query_params.get('my_classes')
            if is_my_classes:
                qs = qs.filter(subjects__teacher=self.request.user).distinct()
        return qs

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        classroom = self.get_object()
        enrollments = classroom.enrollments.filter(status='ACTIVE').select_related('student')
        serializer = EnrollmentSerializer(enrollments, many=True)
        return Response(serializer.data)

class ClassroomSubjectViewSet(viewsets.ModelViewSet):
    queryset = ClassroomSubject.objects.all().select_related('subject', 'teacher', 'classroom')
    serializer_class = ClassroomSubjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        classroom_id = self.request.query_params.get('classroom')
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        teacher_id = self.request.query_params.get('teacher')
        if teacher_id:
            qs = qs.filter(teacher_id=teacher_id)
        return qs

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by('full_name')
    serializer_class = StudentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(full_name__icontains=search) | qs.filter(student_number__icontains=search)
        return qs

    @action(detail=False, methods=['get'])
    def download_template(self, request):
        """Returns a CSV template for batch student import"""
        import csv
        from django.http import HttpResponse

        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = 'attachment; filename="modelo_importacao_alunos.csv"'
        
        # BOM for Excel utf-8 recognition
        response.write('\ufeff')
        writer = csv.writer(response, delimiter=';')
        writer.writerow([
            'numero_processo', 'nome_completo', 'genero', 'data_nascimento',
            'bi_numero', 'naturalidade', 'nome_encarregado', 'telefone_encarregado', 'turma'
        ])
        writer.writerow([
            '2026101', 'Manuel António dos Santos', 'M', '2010-04-15',
            '002938120LA045', 'Luanda', 'António dos Santos', '923000111', 'Turma A'
        ])
        writer.writerow([
            '2026102', 'Esperança Maria Gonçalves', 'F', '2009-11-20',
            '003481923LA092', 'Benguela', 'Maria Gonçalves', '924111222', 'Turma A'
        ])
        return response

    @action(detail=False, methods=['post'])
    def import_file(self, request):
        """
        Imports students from an uploaded CSV or XLSX spreadsheet.
        Optionally links to classroom_id.
        """
        import csv
        import io
        import openpyxl
        from datetime import datetime, date

        uploaded_file = request.FILES.get('file')
        classroom_id = request.data.get('classroom')
        year_id = request.data.get('academic_year')

        if not uploaded_file:
            return Response({'error': 'Nenhum ficheiro enviado.'}, status=status.HTTP_400_BAD_REQUEST)

        # Get or resolve academic year
        academic_year = None
        if year_id:
            academic_year = AcademicYear.objects.filter(id=year_id).first()
        if not academic_year:
            academic_year = AcademicYear.objects.filter(is_current=True).first() or AcademicYear.objects.first()

        # Resolve fallback classroom if supplied
        fallback_classroom = None
        if classroom_id:
            fallback_classroom = Classroom.objects.filter(id=classroom_id).first()

        filename = uploaded_file.name.lower()
        rows = []

        if filename.endswith('.csv'):
            try:
                content = uploaded_file.read().decode('utf-8-sig')
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                content = uploaded_file.read().decode('latin-1')

            # Detect delimiter
            sample = content[:1024]
            delimiter = ';' if ';' in sample else (',' if ',' in sample else '\t')
            reader = csv.reader(io.StringIO(content), delimiter=delimiter)
            rows = list(reader)

        elif filename.endswith('.xlsx') or filename.endswith('.xls'):
            wb = openpyxl.load_workbook(uploaded_file, data_only=True)
            sheet = wb.active
            for row in sheet.iter_rows(values_only=True):
                # Convert values to strings
                rows.append([str(v) if v is not None else '' for v in row])
        else:
            return Response({'error': 'Formato inválido. Utilize ficheiros .csv ou .xlsx'}, status=status.HTTP_400_BAD_REQUEST)

        if not rows or len(rows) < 2:
            return Response({'error': 'O ficheiro não contém dados suficientes.'}, status=status.HTTP_400_BAD_REQUEST)

        # Normalize header keys
        header = [str(col).strip().lower().replace(' ', '_').replace('-', '_') for col in rows[0]]
        
        def find_index(keywords):
            for i, h in enumerate(header):
                for kw in keywords:
                    if kw in h:
                        return i
            return -1

        idx_proc = find_index(['numero_processo', 'processo', 'matricula', 'student_number', 'num'])
        idx_nome = find_index(['nome_completo', 'nome', 'aluno', 'full_name'])
        idx_gen = find_index(['genero', 'sexo', 'gender'])
        idx_nasc = find_index(['data_nascimento', 'nascimento', 'birth_date', 'data'])
        idx_bi = find_index(['bi_numero', 'bi', 'documento', 'identidade'])
        idx_nat = find_index(['naturalidade', 'provincia', 'cidade'])
        idx_pai = find_index(['nome_encarregado', 'encarregado', 'pai', 'mae', 'tutor'])
        idx_tel = find_index(['telefone_encarregado', 'telefone', 'contato', 'fone'])
        idx_turma = find_index(['turma', 'classroom', 'classe'])

        if idx_nome == -1:
            return Response({'error': 'A coluna com o Nome do Aluno não foi identificada no cabeçalho.'}, status=status.HTTP_400_BAD_REQUEST)

        created_count = 0
        updated_count = 0
        enrollments_created = 0
        errors = []

        import uuid

        for row_num, row in enumerate(rows[1:], start=2):
            if not any(row):
                continue
            try:
                nome = row[idx_nome].strip() if idx_nome < len(row) else ''
                if not nome:
                    continue

                proc = row[idx_proc].strip() if (idx_proc != -1 and idx_proc < len(row)) else ''
                if not proc:
                    proc = f"PROC-{uuid.uuid4().hex[:6].upper()}"

                genero = 'M'
                if idx_gen != -1 and idx_gen < len(row):
                    g_val = row[idx_gen].strip().upper()
                    if g_val.startswith('F'):
                        genero = 'F'

                data_nasc = None
                if idx_nasc != -1 and idx_nasc < len(row) and row[idx_nasc]:
                    val = str(row[idx_nasc]).strip().split(' ')[0]
                    for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
                        try:
                            data_nasc = datetime.strptime(val, fmt).date()
                            break
                        except ValueError:
                            pass

                bi = row[idx_bi].strip() if (idx_bi != -1 and idx_bi < len(row)) else ''
                nat = row[idx_nat].strip() if (idx_nat != -1 and idx_nat < len(row)) else 'Luanda'
                pai = row[idx_pai].strip() if (idx_pai != -1 and idx_pai < len(row)) else ''
                tel = row[idx_tel].strip() if (idx_tel != -1 and idx_tel < len(row)) else ''

                student, created = Student.objects.update_or_create(
                    student_number=proc,
                    defaults={
                        'full_name': nome,
                        'gender': genero,
                        'birth_date': data_nasc or date(2010, 1, 1),
                        'bi_number': bi,
                        'naturalidade': nat,
                        'parent_name': pai,
                        'parent_phone': tel,
                    }
                )

                if created:
                    created_count += 1
                else:
                    updated_count += 1

                # Classroom enrollment assignment
                target_classroom = fallback_classroom
                if idx_turma != -1 and idx_turma < len(row) and row[idx_turma]:
                    sheet_class_name = row[idx_turma].strip()
                    matched_class = Classroom.objects.filter(name__icontains=sheet_class_name).first()
                    if matched_class:
                        target_classroom = matched_class

                if target_classroom and academic_year:
                    enr, enr_created = Enrollment.objects.get_or_create(
                        student=student,
                        academic_year=academic_year,
                        defaults={
                            'classroom': target_classroom,
                            'status': 'ACTIVE'
                        }
                    )
                    if enr_created:
                        enrollments_created += 1

            except Exception as e:
                errors.append(f"Linha {row_num}: {str(e)}")

        return Response({
            'message': 'Importação concluída com sucesso.',
            'created_students': created_count,
            'updated_students': updated_count,
            'enrollments_created': enrollments_created,
            'errors': errors
        })


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all().select_related('student', 'classroom', 'academic_year')
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        classroom_id = self.request.query_params.get('classroom')
        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        year_id = self.request.query_params.get('academic_year')
        if year_id:
            qs = qs.filter(academic_year_id=year_id)
        return qs

    @action(detail=False, methods=['post'])
    def promote_approved(self, request):
        """
        Promove em lote alunos aprovados para o novo Ano Lectivo.
        {
            "from_academic_year": 1,
            "to_academic_year": 2,
            "target_classroom_mapping": {
                "1": 2 # id da turma anterior -> id da nova turma
            }
        }
        """
        from_year_id = request.data.get('from_academic_year')
        to_year_id = request.data.get('to_academic_year')
        mapping = request.data.get('target_classroom_mapping', {})

        if not from_year_id or not to_year_id:
            return Response({'error': 'from_academic_year e to_academic_year são obrigatórios'}, status=status.HTTP_400_BAD_REQUEST)

        # Buscar matrículas com resultado APROVADO no ano de origem
        approved_enrollments = Enrollment.objects.filter(
            academic_year_id=from_year_id,
            final_result='APPROVED'
        )

        promoted_count = 0
        skipped_count = 0

        for enr in approved_enrollments:
            target_class_id = mapping.get(str(enr.classroom_id)) or mapping.get(enr.classroom_id)
            if not target_class_id:
                # Se não houver mapeamento direto, manter na mesma turma (ou próxima turma resolvida)
                target_class_id = enr.classroom_id

            # Verificar se já existe matrícula no novo ano
            exists = Enrollment.objects.filter(
                student=enr.student,
                academic_year_id=to_year_id
            ).exists()

            if not exists:
                Enrollment.objects.create(
                    student=enr.student,
                    classroom_id=target_class_id,
                    academic_year_id=to_year_id,
                    status='ACTIVE',
                    final_result='PENDING'
                )
                promoted_count += 1
            else:
                skipped_count += 1

        # Registar no Rasto de Auditoria
        try:
            from apps.audit.utils import log_event
            log_event(
                request=request,
                action='CREATE',
                module='ACADEMIC',
                description=f"Promoção em lote: {promoted_count} alunos aprovados transitados para o Ano Lectivo ID {to_year_id}.",
                target_entity='Transição de Ano Lectivo',
                target_id=str(to_year_id)
            )
        except Exception:
            pass

        return Response({
            'message': f'{promoted_count} alunos promovidos com sucesso para o novo ano lectivo.',
            'promoted_count': promoted_count,
            'skipped_count': skipped_count
        })


class OfficialDocumentViewSet(viewsets.ModelViewSet):
    queryset = OfficialDocument.objects.all().select_related('student', 'enrollment__classroom', 'academic_year').order_by('-issue_date')
    serializer_class = OfficialDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        doc = serializer.save()
        try:
            from apps.audit.utils import log_event
            log_event(
                request=self.request,
                action='PRINT',
                module='DOCUMENT',
                description=f"Emissão oficial de {doc.get_document_type_display()} para o aluno {doc.student.full_name}. Código: {doc.document_code}.",
                target_entity='Documento Oficial',
                target_id=doc.document_code
            )
        except Exception:
            pass

    @action(detail=False, methods=['get'], permission_classes=[permissions.AllowAny])
    def verify(self, request):
        """
        Public verification endpoint for QR code validation.
        Accepts ?code=MED-AO-XXXX
        """
        code = request.query_params.get('code')
        if not code:
            return Response({'error': 'Código do documento é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)

        doc = OfficialDocument.objects.filter(document_code__iexact=code.strip()).select_related(
            'student', 'enrollment__classroom__grade_level', 'academic_year'
        ).first()

        if not doc:
            return Response({
                'is_valid': False,
                'message': 'Documento não localizado no registo oficial.'
            }, status=status.HTTP_404_NOT_FOUND)

        tenant = getattr(request, 'tenant', None)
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
            'school_name': tenant.name if tenant else 'Instituição de Ensino',
            'school_address': tenant.address if tenant else 'Luanda, Angola',
            'school_phone': tenant.phone if tenant else '',
            'message': 'Documento Autêntico e Válido emitido pelo Sistema Integrado de Gestão Escolar (Certificado Digital).'
        })


class ScheduleSlotViewSet(viewsets.ModelViewSet):
    queryset = ScheduleSlot.objects.select_related('classroom', 'subject', 'teacher').all()
    serializer_class = ScheduleSlotSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = super().get_queryset()
        classroom_id = self.request.query_params.get('classroom')
        teacher_id = self.request.query_params.get('teacher')
        day_of_week = self.request.query_params.get('day_of_week')

        if classroom_id:
            qs = qs.filter(classroom_id=classroom_id)
        if teacher_id:
            qs = qs.filter(teacher_id=teacher_id)
        if day_of_week:
            qs = qs.filter(day_of_week=day_of_week)
            
        # If user is a student, filter by enrolled classroom
        user = self.request.user
        if hasattr(user, 'role') and user.role == 'STUDENT':
            student_profile = getattr(user, 'student_profile', None)
            if student_profile:
                enrolled_classrooms = student_profile.enrollments.filter(status='ACTIVE').values_list('classroom_id', flat=True)
                qs = qs.filter(classroom_id__in=enrolled_classrooms)

        return qs

