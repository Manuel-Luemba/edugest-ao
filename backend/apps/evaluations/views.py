from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from decimal import Decimal
from django.db.models import Avg
from .models import EvaluationType, Grade, Attendance
from .serializers import EvaluationTypeSerializer, GradeSerializer, AttendanceSerializer
from apps.academic.models import Enrollment, ClassroomSubject, Term, Classroom

class EvaluationTypeViewSet(viewsets.ModelViewSet):
    queryset = EvaluationType.objects.all().order_by('order')
    serializer_class = EvaluationTypeSerializer
    permission_classes = [permissions.IsAuthenticated]

class GradeViewSet(viewsets.ModelViewSet):
    queryset = Grade.objects.all().select_related('enrollment__student', 'classroom_subject__subject', 'evaluation_type')
    serializer_class = GradeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        enrollment_id = self.request.query_params.get('enrollment')
        if enrollment_id:
            qs = qs.filter(enrollment_id=enrollment_id)
        cs_id = self.request.query_params.get('classroom_subject')
        if cs_id:
            qs = qs.filter(classroom_subject_id=cs_id)
        term_id = self.request.query_params.get('term')
        if term_id:
            qs = qs.filter(term_id=term_id)
        return qs

    @action(detail=False, methods=['post'])
    def bulk_save(self, request):
        """
        Expects:
        {
            "classroom_subject": 1,
            "term": 1,
            "grades": [
                {"enrollment": 1, "evaluation_type": 1, "score": 15.5},
                ...
            ]
        }
        """
        data = request.data
        cs_id = data.get('classroom_subject')
        term_id = data.get('term')
        grades_list = data.get('grades', [])

        if not cs_id or not term_id:
            return Response({'error': 'classroom_subject and term are required'}, status=status.HTTP_400_BAD_REQUEST)

        # Verificar se o trimestre está encerrado (bloqueio administrativo)
        term_obj = Term.objects.filter(id=term_id).first()
        if term_obj and term_obj.is_closed:
            # Permitir edição apenas se o utilizador for ADMIN/SUPERADMIN
            user_role = getattr(request.user, 'role', '')
            if user_role not in ['ADMIN', 'SUPERADMIN']:
                return Response({
                    'error': f'O {term_obj.name} já se encontra homologado e encerrado pela Direção. O lançamento de notas está bloqueado.'
                }, status=status.HTTP_403_FORBIDDEN)

        updated_count = 0
        for item in grades_list:
            enrollment_id = item.get('enrollment')
            eval_type_id = item.get('evaluation_type')
            score = item.get('score')

            if score is None or score == '':
                # If cleared, delete
                Grade.objects.filter(
                    enrollment_id=enrollment_id,
                    classroom_subject_id=cs_id,
                    term_id=term_id,
                    evaluation_type_id=eval_type_id
                ).delete()
            else:
                Grade.objects.update_or_create(
                    enrollment_id=enrollment_id,
                    classroom_subject_id=cs_id,
                    term_id=term_id,
                    evaluation_type_id=eval_type_id,
                    defaults={'score': Decimal(str(score)), 'recorded_by': request.user}
                )
                updated_count += 1

        # Registo no Rasto Central de Auditoria
        try:
            from apps.audit.utils import log_event
            cs_obj = ClassroomSubject.objects.select_related('classroom', 'subject').get(id=cs_id)
            log_event(
                request=request,
                action='UPDATE',
                module='EVALUATION',
                description=f"Lançamento/atualização de {updated_count} notas na Minipauta de {cs_obj.subject.name} ({cs_obj.classroom.name}).",
                target_entity='Minipauta Escolar',
                target_id=str(cs_id)
            )
        except Exception:
            pass

        return Response({'message': f'{updated_count} notas atualizadas com sucesso.'})

    @action(detail=False, methods=['get'])
    def minipauta(self, request):
        """
        Retorna a grelha completa de notas (minipauta) segundo as normas do MED Angola.
        Fórmula Trimestral: MT = (MAC + NPP + NPT) / 3
        Escala: 0 a 20 valores (com classificação qualitativa oficial).
        """
        cs_id = request.query_params.get('classroom_subject')
        term_id = request.query_params.get('term')

        if not cs_id:
            return Response({'error': 'classroom_subject é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)

        cs = ClassroomSubject.objects.select_related('classroom', 'subject', 'teacher').get(id=cs_id)
        eval_types = EvaluationType.objects.all().order_by('order')
        enrollments = Enrollment.objects.filter(classroom=cs.classroom, status='ACTIVE').select_related('student').order_by('student__full_name')

        grades_filter = {'classroom_subject_id': cs_id}
        if term_id:
            grades_filter['term_id'] = term_id

        all_grades = Grade.objects.filter(**grades_filter)
        grades_map = {}
        for g in all_grades:
            key = f"{g.enrollment_id}_{g.term_id}_{g.evaluation_type_id}"
            grades_map[key] = float(g.score)

        students_matrix = []
        for enr in enrollments:
            student_grades = {}
            scores_for_avg = []
            for et in eval_types:
                k = f"{enr.id}_{term_id}_{et.id}" if term_id else None
                score = grades_map.get(k)
                student_grades[et.code] = score
                if score is not None:
                    scores_for_avg.append(score)

            # MED Angola official formula: MT = (MAC + NPP + NPT) / 3
            term_average = round(sum(scores_for_avg) / len(scores_for_avg), 1) if scores_for_avg else None

            # Qualitative scale according to MED Angola:
            # 0.0 - 4.4: Mau | 4.5 - 9.4: Medíocre | 9.5 - 13.4: Suficiente | 13.5 - 16.4: Bom | 16.5 - 20.0: Muito Bom
            qualitative = 'Pendente'
            status_text = 'Pendente'
            if term_average is not None:
                if term_average < 4.5:
                    qualitative = 'Mau'
                    status_text = 'Não Apto'
                elif term_average < 9.5:
                    qualitative = 'Medíocre'
                    status_text = 'Não Apto'
                elif term_average < 13.5:
                    qualitative = 'Suficiente'
                    status_text = 'Apto'
                elif term_average < 16.5:
                    qualitative = 'Bom'
                    status_text = 'Apto'
                else:
                    qualitative = 'Muito Bom'
                    status_text = 'Apto'

            students_matrix.append({
                'enrollment_id': enr.id,
                'student_id': enr.student.id,
                'student_number': enr.student.student_number,
                'full_name': enr.student.full_name,
                'grades': student_grades,
                'term_average': term_average,
                'qualitative': qualitative,
                'status': status_text
            })

        term_is_closed = False
        if term_id:
            t_obj = Term.objects.filter(id=term_id).first()
            if t_obj:
                term_is_closed = t_obj.is_closed

        return Response({
            'classroom_id': cs.classroom.id,
            'classroom_name': cs.classroom.name,
            'subject_name': cs.subject.name,
            'subject_code': cs.subject.code,
            'teacher_name': cs.teacher.full_name if cs.teacher else 'Não atribuído',
            'is_term_closed': term_is_closed,
            'evaluation_types': [{'id': et.id, 'name': et.name, 'code': et.code} for et in eval_types],
            'students': students_matrix
        })

    @action(detail=False, methods=['get'])
    def report_card(self, request):
        """
        Retorna o Boletim Escolar Oficial do Aluno conforme as normas do MED Angola.
        Calcula:
        - Médias Trimestrais: MT1, MT2, MT3
        - Classificação Anual Pedagógica: CAP = (MT1 + MT2 + MT3) / 3
        - Classificação Final da Disciplina (CFD)
        - Apreciação Qualitativa e Decisão de Transição de Classe (Aprovado, Recurso, Retido)
        """
        enrollment_id = request.query_params.get('enrollment')
        if not enrollment_id:
            return Response({'error': 'enrollment é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)

        enrollment = Enrollment.objects.select_related('student', 'classroom__grade_level', 'academic_year').get(id=enrollment_id)
        terms = Term.objects.filter(academic_year=enrollment.academic_year).order_by('order')
        classroom_subjects = ClassroomSubject.objects.filter(classroom=enrollment.classroom).select_related('subject')
        eval_types = EvaluationType.objects.all().order_by('order')
        grades = Grade.objects.filter(enrollment=enrollment)

        grades_map = {}
        for g in grades:
            key = f"{g.classroom_subject_id}_{g.term_id}_{g.evaluation_type_id}"
            grades_map[key] = float(g.score)

        subjects_data = []
        overall_scores = []
        deficiency_count = 0
        critical_deficiencies = []

        for cs in classroom_subjects:
            terms_data = []
            annual_scores = []
            for t in terms:
                t_scores = []
                for et in eval_types:
                    k = f"{cs.id}_{t.id}_{et.id}"
                    if k in grades_map:
                        t_scores.append(grades_map[k])
                term_avg = round(sum(t_scores) / len(t_scores), 1) if t_scores else None
                if term_avg is not None:
                    annual_scores.append(term_avg)
                terms_data.append({
                    'term_id': t.id,
                    'term_name': t.name,
                    'average': term_avg
                })

            # CAP = (MT1 + MT2 + MT3) / 3
            cap = round(sum(annual_scores) / len(annual_scores), 1) if annual_scores else None
            if cap is not None:
                overall_scores.append(cap)
                if cap < 9.5:
                    deficiency_count += 1
                    # Check if critical discipline (Língua Portuguesa ou Matemática)
                    sub_code = (cs.subject.code or '').upper()
                    if 'PORT' in sub_code or 'MAT' in sub_code:
                        critical_deficiencies.append(cs.subject.name)

            # Qualitative evaluation in MED Angola
            if cap is not None:
                if cap < 4.5:
                    qualitative = 'Mau'
                    subj_status = 'NÃO APROVADO'
                elif cap < 9.5:
                    qualitative = 'Medíocre'
                    subj_status = 'DEFICIÊNCIA'
                elif cap < 13.5:
                    qualitative = 'Suficiente'
                    subj_status = 'APROVADO'
                elif cap < 16.5:
                    qualitative = 'Bom'
                    subj_status = 'APROVADO'
                else:
                    qualitative = 'Muito Bom'
                    subj_status = 'APROVADO'
            else:
                qualitative = 'Em Curso'
                subj_status = 'EM CURSO'

            subjects_data.append({
                'subject_id': cs.subject.id,
                'subject_name': cs.subject.name,
                'subject_code': cs.subject.code,
                'terms': terms_data,
                'annual_average': cap,
                'qualitative': qualitative,
                'status': subj_status
            })

        final_gpa = round(sum(overall_scores) / len(overall_scores), 1) if overall_scores else None

        # MED Angola Transition Criteria
        if final_gpa is not None and len(overall_scores) == len(classroom_subjects):
            if deficiency_count == 0:
                overall_decision = 'APROVADO / TRANSITA DE CLASSE'
                if final_gpa >= 16.5:
                    qualitative_gpa = 'Muito Bom'
                elif final_gpa >= 13.5:
                    qualitative_gpa = 'Bom'
                else:
                    qualitative_gpa = 'Suficiente'
            elif deficiency_count <= 2 and not critical_deficiencies:
                overall_decision = 'ADMITIDO A EXAME DE RECURSO'
                qualitative_gpa = 'Condicionado a Recurso'
            else:
                overall_decision = 'NÃO APROVADO / RETIDO'
                qualitative_gpa = 'Medíocre'
        else:
            overall_decision = 'EM AVALIAÇÃO / ANO EM CURSO'
            qualitative_gpa = 'Em Avaliação'

        return Response({
            'student_name': enrollment.student.full_name,
            'student_number': enrollment.student.student_number,
            'bi_number': enrollment.student.bi_number or 'Não informado',
            'naturalidade': enrollment.student.naturalidade or 'Luanda',
            'classroom_name': enrollment.classroom.name,
            'grade_level': enrollment.classroom.grade_level.name,
            'academic_year': enrollment.academic_year.name,
            'terms': [{'id': t.id, 'name': t.name} for t in terms],
            'subjects': subjects_data,
            'final_gpa': final_gpa,
            'deficiency_count': deficiency_count,
            'qualitative_gpa': qualitative_gpa,
            'overall_status': overall_decision
        })

    @action(detail=False, methods=['get'])
    def pauta_geral(self, request):
        """
        Retorna a Pauta Geral Oficial da Turma (Conselho de Turma do MED Angola).
        Gera a matriz 2D: Linhas = Alunos, Colunas = Todas as Disciplinas da Turma.
        Calcula as médias por disciplina, número total de deficiências,
        média global da pauta e decisão de transição de classe.
        Query params: classroom (obrigatório), term (opcional)
        """
        classroom_id = request.query_params.get('classroom')
        term_id = request.query_params.get('term')

        if not classroom_id:
            return Response({'error': 'classroom é obrigatório'}, status=status.HTTP_400_BAD_REQUEST)

        classroom = Classroom.objects.select_related('academic_year', 'grade_level', 'head_teacher').get(id=classroom_id)
        classroom_subjects = ClassroomSubject.objects.filter(classroom=classroom).select_related('subject', 'teacher')
        enrollments = Enrollment.objects.filter(classroom=classroom, status='ACTIVE').select_related('student').order_by('student__full_name')
        eval_types = EvaluationType.objects.all().order_by('order')

        grades = Grade.objects.filter(classroom_subject__classroom=classroom)
        if term_id:
            grades = grades.filter(term_id=term_id)

        grades_map = {}
        for g in grades:
            key = f"{g.enrollment_id}_{g.classroom_subject_id}_{g.term_id}_{g.evaluation_type_id}"
            grades_map[key] = float(g.score)

        students_matrix = []
        for enr in enrollments:
            subject_results = {}
            scores_for_gpa = []
            deficiency_count = 0
            critical_deficiency = False

            for cs in classroom_subjects:
                if term_id:
                    term_scores = []
                    for et in eval_types:
                        k = f"{enr.id}_{cs.id}_{term_id}_{et.id}"
                        if k in grades_map:
                            term_scores.append(grades_map[k])
                    subj_avg = round(sum(term_scores) / len(term_scores), 1) if term_scores else None
                else:
                    all_term_scores = []
                    for t_order in (1, 2, 3):
                        t_scores = []
                        for et in eval_types:
                            if et.code == 'REC':
                                continue
                            for g in grades:
                                if g.enrollment_id == enr.id and g.classroom_subject_id == cs.id and g.term.order == t_order and g.evaluation_type_id == et.id:
                                    t_scores.append(float(g.score))
                        if t_scores:
                            all_term_scores.append(sum(t_scores) / len(t_scores))
                    cap = round(sum(all_term_scores) / len(all_term_scores), 1) if all_term_scores else None

                    # Check for Exame de Recurso (REC)
                    rec_grade = None
                    for g in grades:
                        if g.enrollment_id == enr.id and g.classroom_subject_id == cs.id and g.evaluation_type.code == 'REC':
                            rec_grade = float(g.score)
                            break

                    if rec_grade is not None and cap is not None and cap < 9.5:
                        # CFD = (CAP + REC) / 2 ou substituição conforme norma
                        cfd = round((cap + rec_grade) / 2, 1)
                        subj_avg = cfd
                    else:
                        subj_avg = cap

                if subj_avg is not None:
                    scores_for_gpa.append(subj_avg)
                    if subj_avg < 9.5:
                        deficiency_count += 1
                        code = (cs.subject.code or '').upper()
                        if 'PORT' in code or 'MAT' in code:
                            critical_deficiency = True

                subject_results[cs.subject.id] = {
                    'score': subj_avg,
                    'status': 'APTO' if (subj_avg and subj_avg >= 9.5) else ('DEFICIÊNCIA' if subj_avg else '-')
                }

            student_gpa = round(sum(scores_for_gpa) / len(scores_for_gpa), 1) if scores_for_gpa else None

            if student_gpa is not None:
                if deficiency_count == 0:
                    decision = 'APROVADO'
                elif deficiency_count <= 2 and not critical_deficiency:
                    decision = 'RECURSO'
                else:
                    decision = 'RETIDO'
            else:
                decision = 'EM CURSO'

            students_matrix.append({
                'enrollment_id': enr.id,
                'student_number': enr.student.student_number,
                'full_name': enr.student.full_name,
                'subjects': subject_results,
                'gpa': student_gpa,
                'deficiency_count': deficiency_count,
                'decision': decision
            })

        return Response({
            'classroom_id': classroom.id,
            'classroom_name': classroom.name,
            'grade_level': classroom.grade_level.name,
            'academic_year': classroom.academic_year.name,
            'head_teacher_name': classroom.head_teacher.full_name if classroom.head_teacher else 'Não atribuído',
            'subjects': [
                {'id': cs.subject.id, 'name': cs.subject.name, 'code': cs.subject.code}
                for cs in classroom_subjects
            ],
            'students': students_matrix
        })




class AttendanceViewSet(viewsets.ModelViewSet):
    queryset = Attendance.objects.all().select_related('enrollment__student', 'classroom_subject')
    serializer_class = AttendanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = self.queryset
        cs_id = self.request.query_params.get('classroom_subject')
        if cs_id:
            qs = qs.filter(classroom_subject_id=cs_id)
        date = self.request.query_params.get('date')
        if date:
            qs = qs.filter(date=date)
        return qs

    @action(detail=False, methods=['post'])
    def bulk_save(self, request):
        """
        Lança presenças em lote para uma aula:
        {
            "classroom_subject": 1,
            "date": "2026-10-18",
            "attendances": [
                {"enrollment": 1, "status": "PRESENT", "notes": ""},
                {"enrollment": 2, "status": "ABSENT", "notes": "Falta sem justificar"}
            ]
        }
        """
        data = request.data
        cs_id = data.get('classroom_subject')
        date_str = data.get('date')
        items = data.get('attendances', [])

        for item in items:
            Attendance.objects.update_or_create(
                classroom_subject_id=cs_id,
                enrollment_id=item.get('enrollment'),
                date=date_str,
                defaults={
                    'status': item.get('status', 'PRESENT'),
                    'notes': item.get('notes', ''),
                    'recorded_by': request.user
                }
            )
        return Response({'message': f'{len(items)} presenças registadas com sucesso.'})
