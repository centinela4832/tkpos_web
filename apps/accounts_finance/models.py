from django.db import models
from django.core.exceptions import ValidationError


class Cuenta(models.Model):
    venta = models.OneToOneField('sales.Venta', on_delete=models.PROTECT, blank=True, null=True, verbose_name="Venta origen")
    TIPO_CHOICES = [
        ('cobrar', 'Por Cobrar'),
        ('pagar', 'Por Pagar'),
    ]
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('pagado', 'Pagado'),
        ('cancelado', 'Cancelado'),
    ]

    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES, verbose_name="Tipo")
    cliente = models.ForeignKey('customers.Cliente', on_delete=models.PROTECT, blank=True, null=True, verbose_name="Cliente")
    proveedor_nombre = models.CharField(max_length=200, blank=True, null=True, verbose_name="Proveedor")
    monto_original = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Monto Original")
    saldo_pendiente = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Saldo Pendiente")
    descripcion = models.TextField(blank=True, null=True, verbose_name="Descripción")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha")
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default='pendiente', verbose_name="Estado")
    usuario = models.ForeignKey('auth.User', on_delete=models.PROTECT, verbose_name="Creado por")

    class Meta:
        verbose_name = "Cuenta"
        verbose_name_plural = "Cuentas"
        ordering = ['-fecha_creacion']

    def __str__(self):
        ref = self.cliente or self.proveedor_nombre or "-"
        return f"{self.get_tipo_display()} - {ref} ${self.saldo_pendiente}"

    def clean(self):
        super().clean()
        if self.tipo == 'cobrar' and not self.cliente:
            raise ValidationError({'cliente': 'Debe seleccionar un cliente para cuentas por cobrar.'})
        if self.tipo == 'pagar' and not self.proveedor_nombre:
            raise ValidationError({'proveedor_nombre': 'Debe indicar el proveedor para cuentas por pagar.'})
        if self.monto_original <= 0:
            raise ValidationError({'monto_original': 'El monto debe ser mayor a cero.'})

    def save(self, *args, **kwargs):
        if not self.pk:
            self.saldo_pendiente = self.monto_original
        self.full_clean()
        super().save(*args, **kwargs)


class Abono(models.Model):
    cuenta = models.ForeignKey(Cuenta, on_delete=models.CASCADE, related_name='abonos', verbose_name="Cuenta")
    monto = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Monto")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha")
    usuario = models.ForeignKey('auth.User', on_delete=models.PROTECT, verbose_name="Registrado por")
    nota = models.CharField(max_length=300, blank=True, null=True, verbose_name="Nota")

    class Meta:
        verbose_name = "Abono"
        verbose_name_plural = "Abonos"
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"Abono ${self.monto} - {self.cuenta}"

    def clean(self):
        super().clean()
        if self.monto <= 0:
            raise ValidationError({'monto': 'El monto del abono debe ser mayor a cero.'})
        if self.pk is None and self.cuenta_id and self.monto > self.cuenta.saldo_pendiente:
            raise ValidationError({'monto': 'El abono no puede exceder el saldo pendiente.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        from django.db.models import F
        super().save(*args, **kwargs)
        abonos = self.cuenta.abonos.aggregate(total=models.Sum('monto'))['total'] or 0
        nuevo_saldo = self.cuenta.monto_original - abonos
        nuevo_estado = 'pagado' if nuevo_saldo <= 0 else 'pendiente'
        Cuenta.objects.filter(pk=self.cuenta_id).update(saldo_pendiente=nuevo_saldo, estado=nuevo_estado)
