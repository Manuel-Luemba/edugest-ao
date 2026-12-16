from django.db import models
from django.conf import settings
from apps.academic.models import Student

class Announcement(models.Model):
    TARGET_CHOICES = [
        ('ALL', 'Toda a Comunidade Escolar'),
        ('TEACHERS', 'Apenas Professores'),
        ('STUDENTS', 'Apenas Alunos'),
        ('PARENTS', 'Apenas Pais e Encarregados'),
    ]

    title = models.CharField(max_length=200, verbose_name="Título do Comunicado")
    content = models.TextField(verbose_name="Conteúdo da Circular / Mensagem")
    target_role = models.CharField(max_length=20, choices=TARGET_CHOICES, default='ALL', verbose_name="Destinatários")
    is_urgent = models.BooleanField(default=False, verbose_name="Urgente / Destaque")
    published_at = models.DateTimeField(auto_now_add=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Autor / Publicador"
    )

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title


class DisciplinaryOccurrence(models.Model):
    SEVERITY_CHOICES = [
        ('LOW', 'Leve (Advertência Verbal)'),
        ('MEDIUM', 'Média (Advertência Registada)'),
        ('HIGH', 'Grave (Suspensão / Convocação dos Pais)'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='disciplinary_records', verbose_name="Aluno")
    incident_date = models.DateField(verbose_name="Data da Ocorrência")
    title = models.CharField(max_length=200, verbose_name="Assunto / Motivo")
    description = models.TextField(verbose_name="Descrição Detalhada do Fato")
    severity = models.CharField(max_length=20, choices=SEVERITY_CHOICES, default='LOW', verbose_name="Gravidade")
    action_taken = models.CharField(max_length=250, blank=True, null=True, verbose_name="Medida Disciplinar Adotada")
    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Registado por"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-incident_date']

    def __str__(self):
        return f"{self.student.full_name} - {self.title} ({self.get_severity_display()})"
