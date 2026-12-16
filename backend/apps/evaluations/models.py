from django.db import models
from django.conf import settings
from decimal import Decimal
from apps.academic.models import Enrollment, ClassroomSubject, Term

class EvaluationType(models.Model):
    name = models.CharField(max_length=100, verbose_name="Tipo de Avaliação (ex: Prova 1, MAC, Trabalho)")
    code = models.CharField(max_length=30, unique=True, verbose_name="Código (ex: MAC, PP, PT, EXAM)")
    weight = models.DecimalField(max_digits=4, decimal_places=2, default=Decimal('1.00'), verbose_name="Peso")
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.name} ({self.code})"


class Grade(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='grades', verbose_name="Matrícula / Aluno")
    classroom_subject = models.ForeignKey(ClassroomSubject, on_delete=models.CASCADE, related_name='grades', verbose_name="Disciplina na Turma")
    term = models.ForeignKey(Term, on_delete=models.CASCADE, related_name='grades', verbose_name="Período / Trimestre")
    evaluation_type = models.ForeignKey(EvaluationType, on_delete=models.CASCADE, verbose_name="Tipo de Avaliação")
    score = models.DecimalField(max_digits=5, decimal_places=2, verbose_name="Nota Obtida")
    date_recorded = models.DateField(auto_now_add=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Lançado por"
    )

    class Meta:
        unique_together = ('enrollment', 'classroom_subject', 'term', 'evaluation_type')

    def __str__(self):
        return f"{self.enrollment.student.full_name} - {self.classroom_subject.subject.code}: {self.score}"


class Attendance(models.Model):
    STATUS_CHOICES = [
        ('PRESENT', 'Presente'),
        ('ABSENT', 'Falta Não Justificada'),
        ('JUSTIFIED', 'Falta Justificada'),
    ]

    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='attendances', verbose_name="Aluno")
    classroom_subject = models.ForeignKey(ClassroomSubject, on_delete=models.CASCADE, related_name='attendances', verbose_name="Disciplina na Turma")
    date = models.DateField(verbose_name="Data da Aula")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PRESENT', verbose_name="Status de Presença")
    notes = models.CharField(max_length=255, blank=True, null=True, verbose_name="Observações / Justificativa")
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Registado por"
    )

    class Meta:
        unique_together = ('enrollment', 'classroom_subject', 'date')

    def __str__(self):
        return f"{self.enrollment.student.full_name} - {self.date}: {self.get_status_display()}"
