from django.db import models
from django.db.models import Sum
from django.core.exceptions import ValidationError
from decimal import Decimal


class Empleado(models.Model):
    cedula = models.CharField(max_length=20, unique=True, verbose_name="Cédula")
    nombre = models.CharField(max_length=150, verbose_name="Nombre")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")
    cargo = models.CharField(max_length=100, blank=True, null=True, verbose_name="Cargo")
    salario_base_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Salario Base (USD)")
    fecha_ingreso = models.DateField(verbose_name="Fecha de Ingreso")
    activo = models.BooleanField(default=True, verbose_name="Activo")

    class Meta:
        verbose_name = "Empleado"
        verbose_name_plural = "Empleados"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.cedula})"


class PeriodoNomina(models.Model):
    fecha_inicio = models.DateField(verbose_name="Inicio del Período")
    fecha_fin = models.DateField(verbose_name="Fin del Período")
    fecha_pago = models.DateField(verbose_name="Fecha de Pago")
    cerrado = models.BooleanField(default=False, verbose_name="Cerrado")
    usuario = models.ForeignKey('auth.User', on_delete=models.PROTECT, verbose_name="Creado por")
    creado_el = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Período de Nómina"
        verbose_name_plural = "Períodos de Nómina"
        ordering = ['-fecha_inicio']

    @property
    def total_nomina(self):
        return self.pagos.aggregate(total=Sum('total_usd'))['total'] or 0

    def __str__(self):
        return f"Nómina {self.fecha_inicio} al {self.fecha_fin}"

    def clean(self):
        super().clean()
        if self.fecha_fin and self.fecha_inicio and self.fecha_fin <= self.fecha_inicio:
            raise ValidationError('La fecha de fin debe ser posterior a la fecha de inicio.')


class PagoNomina(models.Model):
    periodo = models.ForeignKey(PeriodoNomina, on_delete=models.CASCADE, related_name='pagos', verbose_name="Período")
    empleado = models.ForeignKey(Empleado, on_delete=models.PROTECT, related_name='pagos', verbose_name="Empleado")
    salario_base_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Salario Base")
    dias_trabajados = models.IntegerField(default=0, verbose_name="Días Trabajados")
    bonos_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Bonos")
    deducciones_usd = models.DecimalField(max_digits=10, decimal_places=2, default=0.00, verbose_name="Deducciones")
    total_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Total Pagado")
    pagado = models.BooleanField(default=False, verbose_name="Pagado")
    nota = models.CharField(max_length=300, blank=True, null=True, verbose_name="Nota")

    class Meta:
        verbose_name = "Pago de Nómina"
        verbose_name_plural = "Pagos de Nómina"
        unique_together = ['periodo', 'empleado']
        ordering = ['empleado__nombre']

    def __str__(self):
        return f"{self.empleado.nombre} - ${self.total_usd}"

    def clean(self):
        super().clean()
        if self.dias_trabajados < 0:
            raise ValidationError({'dias_trabajados': 'Los días trabajados no pueden ser negativos.'})
        if self.total_usd < 0:
            raise ValidationError({'total_usd': 'El total no puede ser negativo.'})
