# apps/sales/models.py
import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

class CajaTurno(models.Model):
    """Modelo para controlar la apertura y cierre diario de la caja"""
    cajero = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name="Cajero Responsable")
    fecha_apertura = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(blank=True, null=True)
    monto_inicial_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Monto de Apertura (USD)")
    monto_final_efectivo_usd = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Efectivo Real al Cerrar (USD)")
    abierta = models.BooleanField(default=True, verbose_name="¿Caja Activa?")

    class Meta:
        verbose_name = "Turno de Caja"
        verbose_name_plural = "Turnos de Caja"
        ordering = ['-fecha_apertura']

    @property
    def total_ventas_usd(self):
        return self.ventas.aggregate(total=models.Sum('total_usd'))['total'] or 0

    @property
    def esperado_usd(self):
        return self.monto_inicial_usd + self.total_ventas_usd

    @property
    def diferencia(self):
        if self.monto_final_efectivo_usd is not None:
            return self.monto_final_efectivo_usd - self.esperado_usd
        return None

    def __str__(self):
        estado = "ABIERTA" if self.abierta else "CERRADA"
        return f"Caja de {self.cajero.username} - {self.fecha_apertura.strftime('%d/%m/%Y')} ({estado})"


class Venta(models.Model):
    """Modelo inmutable para registrar cada factura o transacción de venta"""
    CONDICION_CHOICES = [
        ('contado', 'Contado'),
        ('credito', 'Crédito'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    turno_caja = models.ForeignKey(CajaTurno, on_delete=models.PROTECT, related_name='ventas', verbose_name="Turno de Caja")
    condicion_venta = models.CharField(max_length=10, choices=CONDICION_CHOICES, default='contado', verbose_name="Condición")
    cliente = models.ForeignKey('customers.Cliente', on_delete=models.PROTECT, blank=True, null=True, verbose_name="Cliente")
    nombre_cliente = models.CharField(max_length=200, blank=True, null=True, verbose_name="Nombre del Cliente")
    fecha_hora = models.DateTimeField(auto_now_add=True)
    subtotal_usd = models.DecimalField(max_digits=12, decimal_places=2)
    impuesto_usd = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    total_usd = models.DecimalField(max_digits=12, decimal_places=2)
    tasa_bcv_aplicada = models.DecimalField(max_digits=10, decimal_places=4, verbose_name="Tasa BCV del Momento")
    ticket_snapshot = models.JSONField(help_text="Historial inmutable de los productos vendidos")
    anulada = models.BooleanField(default=False, verbose_name='Anulada')
    anulada_por = models.ForeignKey(User, on_delete=models.PROTECT, blank=True, null=True, related_name='ventas_anuladas', verbose_name='Anulada por')
    fecha_anulacion = models.DateTimeField(blank=True, null=True, verbose_name='Fecha de anulación')

    class Meta:
        verbose_name = "Venta"
        verbose_name_plural = "Ventas"
        ordering = ['-fecha_hora']

    @property
    def total_ves(self):
        return round(self.total_usd * self.tasa_bcv_aplicada, 2)

    def __str__(self):
        return f"Venta {str(self.id)[:8]} - ${self.total_usd}"

    def clean(self):
        super().clean()
        if not self.turno_caja.abierta:
            raise ValidationError({'turno_caja': 'No se pueden registrar ventas en un turno de caja cerrado.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)