from django.db import models
from django.conf import settings
from decimal import Decimal
from apps.academic.models import Student, AcademicYear

class Vehicle(models.Model):
    plate_number = models.CharField(max_length=30, unique=True, verbose_name="Matrícula da Carrinha / Autocarro")
    model_name = models.CharField(max_length=100, verbose_name="Marca / Modelo (ex: Toyota Hiace, Coaster)")
    capacity = models.PositiveIntegerField(default=15, verbose_name="Capacidade de Lugares")
    driver_name = models.CharField(max_length=150, verbose_name="Nome do Motorista")
    driver_phone = models.CharField(max_length=50, verbose_name="Contacto do Motorista")
    assistant_name = models.CharField(max_length=150, blank=True, null=True, verbose_name="Acompanhante / Monitor")
    is_active = models.BooleanField(default=True, verbose_name="Veículo Ativo")

    def __str__(self):
        return f"{self.plate_number} - {self.model_name} (Motorista: {self.driver_name})"


class Route(models.Model):
    name = models.CharField(max_length=150, verbose_name="Nome da Rota (ex: Rota 1 - Kilamba / Talatona)")
    description = models.TextField(blank=True, null=True, verbose_name="Itinerário / Bairros Cobertos")
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True, blank=True, related_name='routes')
    monthly_fee = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('25000.00'), verbose_name="Preço Mensal (Kz)")
    is_active = models.BooleanField(default=True, verbose_name="Rota Ativa")

    def __str__(self):
        return f"{self.name} ({self.monthly_fee:,.0f} Kz)"


class RouteStop(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='stops')
    name = models.CharField(max_length=150, verbose_name="Nome da Paragem / Ponto de Referência")
    order = models.PositiveSmallIntegerField(default=1, verbose_name="Sequência / Ordem")
    pickup_time = models.TimeField(verbose_name="Hora Prevista de Recolha (Manhã)")
    dropoff_time = models.TimeField(blank=True, null=True, verbose_name="Hora Prevista de Larga (Tarde)")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.route.name} - #{self.order} {self.name} ({self.pickup_time})"


class StudentTransportSubscription(models.Model):
    SHIFT_CHOICES = [
        ('BOTH', 'Ida e Volta (Completo)'),
        ('MORNING', 'Apenas Ida (Manhã)'),
        ('AFTERNOON', 'Apenas Volta (Tarde)'),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='transport_subscriptions')
    academic_year = models.ForeignKey(AcademicYear, on_delete=models.CASCADE)
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='subscriptions')
    stop = models.ForeignKey(RouteStop, on_delete=models.SET_NULL, null=True, blank=True)
    shift_mode = models.CharField(max_length=20, choices=SHIFT_CHOICES, default='BOTH', verbose_name="Modalidade")
    start_date = models.DateField(auto_now_add=True)
    is_active = models.BooleanField(default=True, verbose_name="Subscrição Ativa")
    emergency_contact = models.CharField(max_length=100, blank=True, null=True, verbose_name="Contacto Alternativo")

    class Meta:
        unique_together = ('student', 'academic_year')

    def __str__(self):
        return f"{self.student.full_name} -> {self.route.name} ({self.get_shift_mode_display()})"
