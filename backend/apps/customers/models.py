from django.db import models
from django_tenants.models import TenantMixin, DomainMixin

class Client(TenantMixin):
    name = models.CharField(max_length=200, verbose_name="Nome da Escola")
    slug = models.SlugField(max_length=100, unique=True, verbose_name="Subdomínio / Identificador")
    email = models.EmailField(blank=True, null=True, verbose_name="Email Institucional")
    phone = models.CharField(max_length=50, blank=True, null=True, verbose_name="Telefone")
    address = models.CharField(max_length=300, blank=True, null=True, verbose_name="Endereço")
    academic_system = models.CharField(
        max_length=20,
        choices=[
            ('TRIMESTRAL', 'Trimestral (1º, 2º e 3º Trimestre)'),
            ('BIMESTRAL', 'Bimestral (1º ao 4º Bimestre)'),
            ('SEMESTRAL', 'Semestral (1º e 2º Semestre)'),
        ],
        default='TRIMESTRAL',
        verbose_name="Regime Letivo"
    )
    currency = models.CharField(max_length=10, default='AOA', verbose_name="Moeda Padrão")
    logo_url = models.URLField(blank=True, null=True, verbose_name="Logotipo")
    is_active = models.BooleanField(default=True, verbose_name="Ativo")
    plan = models.CharField(
        max_length=50,
        choices=[
            ('TRIAL', 'Período Experimental'),
            ('BASIC', 'Plano Básico'),
            ('PRO', 'Plano Profissional'),
            ('ENTERPRISE', 'Plano Enterprise'),
        ],
        default='PRO',
        verbose_name="Plano de Assinatura"
    )
    enabled_modules = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="Módulos Habilitados",
        help_text="Configuração granular de módulos ativos para a escola (finance, evaluations, timetables, cards, etc.)"
    )
    created_on = models.DateField(auto_now_add=True)

    # Default True: django-tenants creates schema and runs migrations on save
    auto_create_schema = True

    def __str__(self):
        return f"{self.name} ({self.schema_name})"


class Domain(DomainMixin):
    pass
