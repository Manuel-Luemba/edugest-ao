from django.db import models
from django.conf import settings
from decimal import Decimal
import uuid
from apps.academic.models import Student, AcademicYear

class FeeCategory(models.Model):
    name = models.CharField(max_length=150, verbose_name="Nome da Taxa (ex: Propina 10ª Classe, Matrícula)")
    description = models.TextField(blank=True, null=True)
    default_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="Valor Padrão")
    is_recurring = models.BooleanField(default=True, verbose_name="É Mensal / Recorrente")

    def __str__(self):
        return f"{self.name} ({self.default_amount})"


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pendente / A Pagar'),
        ('PAID', 'Liquidado / Pago'),
        ('OVERDUE', 'Atrasado / Em Dívida'),
        ('CANCELLED', 'Cancelado'),
    ]

    MONTH_CHOICES = [
        (1, 'Janeiro'), (2, 'Fevereiro'), (3, 'Março'), (4, 'Abril'),
        (5, 'Maio'), (6, 'Junho'), (7, 'Julho'), (8, 'Agosto'),
        (9, 'Setembro'), (10, 'Outubro'), (11, 'Novembro'), (12, 'Dezembro'),
    ]

    invoice_number = models.CharField(max_length=50, unique=True, verbose_name="Nº da Fatura / Guia")
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='invoices', verbose_name="Aluno")
    fee_category = models.ForeignKey(FeeCategory, on_delete=models.CASCADE, verbose_name="Categoria")
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE, verbose_name="Ano Letivo")
    month = models.PositiveSmallIntegerField(choices=MONTH_CHOICES, null=True, blank=True, verbose_name="Mês de Referência")
    amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Valor Base")
    fine_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="Multa por Atraso")
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'), verbose_name="Desconto")
    due_date = models.DateField(verbose_name="Data de Vencimento")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING', verbose_name="Estado")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def total_due(self):
        return (self.amount + self.fine_amount) - self.discount_amount

    @property
    def amount_paid(self):
        return sum(p.amount_paid for p in self.payments.all())

    @property
    def balance(self):
        return self.total_due - self.amount_paid

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.invoice_number} - {self.student.full_name}: {self.total_due}"


class Payment(models.Model):
    METHOD_CHOICES = [
        ('TRANSFER', 'Transferência Bancária'),
        ('MULTICAIXA_EXPRESS', 'Multicaixa Express / Cartão'),
        ('PIX', 'PIX / Pagamento Instantâneo'),
        ('CASH', 'Numerário / Dinheiro Físico'),
        ('DEPOSIT', 'Depósito Direto em Conta'),
    ]

    receipt_number = models.CharField(max_length=50, unique=True, verbose_name="Nº do Recibo")
    invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name='payments', verbose_name="Fatura Relacionada")
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Valor Pago")
    payment_method = models.CharField(max_length=30, choices=METHOD_CHOICES, default='TRANSFER', verbose_name="Método de Pagamento")
    transaction_ref = models.CharField(max_length=100, blank=True, null=True, verbose_name="Nº de Talão / Comprovativo / RUPE")
    payment_date = models.DateField(auto_now_add=True, verbose_name="Data do Pagamento")
    notes = models.TextField(blank=True, null=True, verbose_name="Observações")
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="Operador / Caixa"
    )

    def save(self, *args, **kwargs):
        if not self.receipt_number:
            self.receipt_number = f"REC-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

        # Update invoice status
        inv = self.invoice
        if inv.amount_paid >= inv.total_due:
            inv.status = 'PAID'
            inv.save(update_fields=['status'])

    def __str__(self):
        return f"{self.receipt_number} - {self.amount_paid}"
