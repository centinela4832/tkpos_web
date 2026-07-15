from django.db import models
from django.core.exceptions import ValidationError
from django.db.models import Sum, F
from apps.inventory.models import Producto


class Compra(models.Model):
    proveedor_nombre = models.CharField(max_length=200, default='', verbose_name="Proveedor")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Compra")
    usuario = models.ForeignKey('auth.User', on_delete=models.PROTECT, verbose_name="Registrado por")
    nota = models.TextField(blank=True, null=True, verbose_name="Nota")

    class Meta:
        verbose_name = "Compra"
        verbose_name_plural = "Compras"
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"Compra a {self.proveedor_nombre} - {self.fecha_hora.strftime('%d/%m/%Y')}"

    @property
    def costo_total(self):
        return self.items.aggregate(t=Sum(F('cantidad') * F('costo_unitario_usd')))['t'] or 0


class CompraItem(models.Model):
    compra = models.ForeignKey(Compra, on_delete=models.CASCADE, related_name='items', verbose_name="Compra")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='compra_items', verbose_name="Producto")
    cantidad = models.DecimalField(max_digits=12, decimal_places=3, verbose_name="Cantidad")
    costo_unitario_usd = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Costo Unitario (USD)")

    class Meta:
        verbose_name = "Detalle de Compra"
        verbose_name_plural = "Detalles de Compra"

    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad} @ ${self.costo_unitario_usd}"

    @property
    def subtotal(self):
        return self.cantidad * self.costo_unitario_usd

    def clean(self):
        super().clean()
        if self.cantidad <= 0:
            raise ValidationError({'cantidad': 'La cantidad debe ser mayor a cero.'})
        if self.costo_unitario_usd <= 0:
            raise ValidationError({'costo_unitario_usd': 'El costo debe ser mayor a cero.'})
