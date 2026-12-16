from django.db import models
from django.conf import settings

class AcademicYear(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Ano Letivo (ex: 2026)")
    start_date = models.DateField(verbose_name="Data de Início")
    end_date = models.DateField(verbose_name="Data de Término")
    is_current = models.BooleanField(default=False, verbose_name="Ano Letivo Atual")

    def save(self, *args, **kwargs):
        if self.is_current:
            AcademicYear.objects.filter(is_current=True).exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} {'(Atual)' if self.is_current else ''}"


class Term(models.Model):
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='terms', verbose_name="Ano Letivo")
    name = models.CharField(max_length=100, verbose_name="Nome do Período (ex: 1º Trimestre)")
    order = models.PositiveSmallIntegerField(default=1, verbose_name="Ordem / Sequência")
    start_date = models.DateField(verbose_name="Início")
    end_date = models.DateField(verbose_name="Término")
    is_closed = models.BooleanField(default=False, verbose_name="Encerrado")

    class Meta:
        ordering = ['order']
        unique_together = ('academic_year', 'order')

    def __str__(self):
        return f"{self.name} - {self.academic_year.name}"


class Course(models.Model):
    name = models.CharField(max_length=150, verbose_name="Nome do Curso / Nível de Ensino")
    code = models.CharField(max_length=30, blank=True, null=True, verbose_name="Código")
    description = models.TextField(blank=True, null=True, verbose_name="Descrição")

    def __str__(self):
        return self.name


class GradeLevel(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='grade_levels', verbose_name="Curso")
    name = models.CharField(max_length=100, verbose_name="Classe / Nível (ex: 10ª Classe)")
    order = models.PositiveSmallIntegerField(default=1, verbose_name="Ordem Curricular")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} ({self.course.name})"


class Subject(models.Model):
    name = models.CharField(max_length=150, verbose_name="Nome da Disciplina")
    code = models.CharField(max_length=30, blank=True, null=True, verbose_name="Sigla")
    is_active = models.BooleanField(default=True, verbose_name="Ativa")

    def __str__(self):
        return self.name


class Classroom(models.Model):
    SHIFT_CHOICES = [
        ('MANHA', 'Manhã / Matutino'),
        ('TARDE', 'Tarde / Vespertino'),
        ('NOITE', 'Noite / Noturno'),
    ]

    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='classrooms', verbose_name="Ano Letivo")
    grade_level = models.ForeignKey(GradeLevel, on_delete=models.CASCADE, related_name='classrooms', verbose_name="Classe")
    name = models.CharField(max_length=100, verbose_name="Nome da Turma (ex: Turma A, 10ª A)")
    shift = models.CharField(max_length=20, choices=SHIFT_CHOICES, default='MANHA', verbose_name="Turno")
    room_number = models.CharField(max_length=50, blank=True, null=True, verbose_name="Sala de Aula")
    capacity = models.PositiveIntegerField(default=45, verbose_name="Capacidade Máxima")
    head_teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='coordinated_classrooms',
        verbose_name="Diretor de Turma"
    )

    def __str__(self):
        return f"{self.grade_level.name} - {self.name} ({self.get_shift_display()})"


class ClassroomSubject(models.Model):
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='subjects', verbose_name="Turma")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='classrooms', verbose_name="Disciplina")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='teaching_subjects',
        verbose_name="Professor"
    )
    workload_hours = models.PositiveIntegerField(default=4, verbose_name="Carga Horária Semanal")

    class Meta:
        unique_together = ('classroom', 'subject')

    def __str__(self):
        teacher_name = self.teacher.full_name if self.teacher else 'Sem Professor'
        return f"{self.subject.name} - {self.classroom.name} ({teacher_name})"


class Student(models.Model):
    GENDER_CHOICES = [
        ('M', 'Masculino'),
        ('F', 'Feminino'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='student_profile',
        verbose_name="Utilizador do Sistema"
    )
    student_number = models.CharField(max_length=50, unique=True, verbose_name="Nº de Processo / Matrícula")
    full_name = models.CharField(max_length=200, verbose_name="Nome Completo do Aluno")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, verbose_name="Gênero")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Data de Nascimento")
    bi_number = models.CharField(max_length=50, blank=True, null=True, verbose_name="Nº de BI / Certidão")
    parent_name = models.CharField(max_length=200, blank=True, null=True, verbose_name="Nome do Encarregado")
    parent_phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone do Encarregado")
    parent_email = models.EmailField(blank=True, null=True, verbose_name="Email do Encarregado")
    address = models.CharField(max_length=300, blank=True, null=True, verbose_name="Endereço Residencial")
    naturalidade = models.CharField(max_length=150, blank=True, null=True, default="Luanda", verbose_name="Naturalidade / Província")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"[{self.student_number}] {self.full_name}"


class Enrollment(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', 'Ativo / Matriculado'),
        ('TRANSFERRED', 'Transferido'),
        ('DROPPED', 'Desistente'),
        ('COMPLETED', 'Concluído'),
    ]

    FINAL_RESULT_CHOICES = [
        ('PENDING', 'Em Avaliação'),
        ('APPROVED', 'Aprovado / Transita'),
        ('FAILED', 'Não Aprovado / Retido'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments', verbose_name="Aluno")
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='enrollments', verbose_name="Turma")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, related_name='enrollments', verbose_name="Ano Letivo")
    enrollment_date = models.DateField(auto_now_add=True, verbose_name="Data da Matrícula")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE', verbose_name="Estado da Matrícula")
    final_result = models.CharField(max_length=20, choices=FINAL_RESULT_CHOICES, default='PENDING', verbose_name="Resultado Final")

    class Meta:
        unique_together = ('student', 'academic_year')

    def __str__(self):
        return f"{self.student.full_name} -> {self.classroom.name} ({self.academic_year.name})"


class OfficialDocument(models.Model):
    DOCUMENT_TYPES = [
        ('DECLARACAO_MATRICULA', 'Declaração de Matrícula e Frequência'),
        ('DECLARACAO_NOTAS', 'Declaração com Notas / Histórico'),
        ('TERMO_APROVEITAMENTO', 'Termo de Aproveitamento Escolar'),
    ]

    document_code = models.CharField(max_length=60, unique=True, verbose_name="Código de Validação Digital")
    document_type = models.CharField(max_length=40, choices=DOCUMENT_TYPES, default='DECLARACAO_MATRICULA')
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='official_documents')
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='official_documents')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    issue_date = models.DateField(auto_now_add=True, verbose_name="Data de Emissão")
    purpose = models.CharField(max_length=250, default="Efeitos legais e administrativos", verbose_name="Para Fins de")
    signatory_title = models.CharField(max_length=150, default="O Diretor Geral", verbose_name="Cargo do Signatário")
    is_valid = models.BooleanField(default=True, verbose_name="Válido / Ativo")
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.document_code:
            import uuid
            self.document_code = f"MED-AO-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.document_code} - {self.student.full_name}"


class ScheduleSlot(models.Model):
    DAY_OF_WEEK_CHOICES = [
        (1, 'Segunda-feira'),
        (2, 'Terça-feira'),
        (3, 'Quarta-feira'),
        (4, 'Quinta-feira'),
        (5, 'Sexta-feira'),
        (6, 'Sábado'),
    ]

    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, related_name='schedule_slots', verbose_name="Turma")
    day_of_week = models.PositiveSmallIntegerField(choices=DAY_OF_WEEK_CHOICES, verbose_name="Dia da Semana")
    start_time = models.TimeField(verbose_name="Hora Início")
    end_time = models.TimeField(verbose_name="Hora Fim")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='schedule_slots', verbose_name="Disciplina")
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='schedule_slots',
        verbose_name="Professor"
    )
    room = models.CharField(max_length=50, blank=True, null=True, verbose_name="Sala / Laboratório")

    class Meta:
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.classroom.name} | {self.get_day_of_week_display()} {self.start_time}-{self.end_time}: {self.subject.name}"

