from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = [
        ('SUPERADMIN', 'Super Administrador SaaS'),
        ('ADMIN', 'Diretor / Administrador Escolar'),
        ('SECRETARY', 'Secretaria / Coordenação'),
        ('TEACHER', 'Professor'),
        ('STUDENT', 'Aluno'),
        ('PARENT', 'Encarregado de Educação / Responsável'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='ADMIN', verbose_name="Perfil")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone")
    national_id = models.CharField(max_length=50, blank=True, null=True, verbose_name="Nº de BI / CPF")
    avatar_url = models.URLField(blank=True, null=True, verbose_name="Foto de Perfil")
    address = models.CharField(max_length=300, blank=True, null=True, verbose_name="Endereço")

    @property
    def is_school_admin(self):
        return self.role in ['SUPERADMIN', 'ADMIN']

    @property
    def is_staff_member(self):
        return self.role in ['SUPERADMIN', 'ADMIN', 'SECRETARY', 'TEACHER']

    @property
    def full_name(self):
        name = f"{self.first_name} {self.last_name}".strip()
        return name if name else self.username

    def __str__(self):
        return f"{self.full_name} ({self.get_role_display()})"
