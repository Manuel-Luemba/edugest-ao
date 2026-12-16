from django.db import models
from apps.academic.models import GradeLevel, AcademicYear
import uuid

class Application(models.Model):
    STATUS_CHOICES = [
        ('SUBMITTED', 'Submetida / Em Análise'),
        ('APPROVED', 'Aprovada / Elegível para Matrícula'),
        ('REJECTED', 'Não Admitida'),
        ('ENROLLED', 'Matrícula Concluída'),
    ]

    code = models.CharField(max_length=50, unique=True, verbose_name="Código da Candidatura")
    candidate_name = models.CharField(max_length=200, verbose_name="Nome Completo do Candidato")
    birth_date = models.DateField(blank=True, null=True, verbose_name="Data de Nascimento")
    gender = models.CharField(max_length=1, choices=[('M', 'Masculino'), ('F', 'Feminino')], default='M')
    desired_grade_level = models.ForeignKey(GradeLevel, on_delete=models.CASCADE, verbose_name="Classe Pretendida")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Ano Letivo")
    parent_name = models.CharField(max_length=200, verbose_name="Nome do Encarregado")
    parent_phone = models.CharField(max_length=50, verbose_name="Telefone do Encarregado")
    parent_email = models.EmailField(blank=True, null=True, verbose_name="Email")
    previous_school = models.CharField(max_length=200, blank=True, null=True, verbose_name="Escola de Origem")
    notes = models.TextField(blank=True, null=True, verbose_name="Observações / Justificativo")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='SUBMITTED')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = f"CAND-{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.code}] {self.candidate_name} ({self.desired_grade_level.name})"
