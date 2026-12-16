from django.db import models
from django.conf import settings

class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('CREATE', 'Criação / Inserção'),
        ('UPDATE', 'Atualização / Modificação'),
        ('DELETE', 'Eliminação'),
        ('LOGIN', 'Autenticação / Login'),
        ('EXPORT', 'Exportação de Dados'),
        ('PRINT', 'Impressão de Documento'),
    ]

    MODULE_CHOICES = [
        ('AUTH', 'Segurança & Utilizadores'),
        ('ACADEMIC', 'Gestão Académica & Matrículas'),
        ('EVALUATION', 'Notas & Avaliações'),
        ('FINANCE', 'Tesouraria & Propinas'),
        ('DOCUMENT', 'Emissão Documental & QR Code'),
    ]

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
        verbose_name="Utilizador Responsável"
    )
    actor_name = models.CharField(max_length=200, verbose_name="Nome do Operador")
    actor_role = models.CharField(max_length=50, verbose_name="Cargo / Perfil")
    action = models.CharField(max_length=20, choices=ACTION_CHOICES, verbose_name="Ação Executada")
    module = models.CharField(max_length=30, choices=MODULE_CHOICES, default='ACADEMIC', verbose_name="Módulo")
    description = models.TextField(verbose_name="Descrição Detalhada do Evento")
    target_entity = models.CharField(max_length=150, blank=True, null=True, verbose_name="Entidade Afetada")
    target_id = models.CharField(max_length=100, blank=True, null=True, verbose_name="ID da Entidade")
    ip_address = models.GenericIPAddressField(blank=True, null=True, verbose_name="Endereço IP")
    user_agent = models.CharField(max_length=300, blank=True, null=True, verbose_name="Navegador / Dispositivo")
    timestamp = models.DateTimeField(auto_now_add=True, verbose_name="Data e Hora")

    class Meta:
        ordering = ['-timestamp']
        verbose_name = 'Registo de Auditoria'
        verbose_name_plural = 'Registos de Auditoria'

    def __str__(self):
        return f"[{self.timestamp.strftime('%Y-%m-%d %H:%M')}] {self.actor_name} -> {self.action}: {self.description[:40]}"
