from django.db import models
from django.core.exceptions import ValidationError


class Gasto(models.Model):
    concepto = models.CharField(max_length=300, verbose_name="Concepto")
    monto_usd = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Monto (USD)")
    categoria = models.CharField(max_length=100, blank=True, null=True, verbose_name="Categoría")
    nota = models.TextField(blank=True, null=True, verbose_name="Nota")
    fecha_hora = models.DateTimeField(auto_now_add=True, verbose_name="Fecha")
    usuario = models.ForeignKey('auth.User', on_delete=models.PROTECT, verbose_name="Registrado por")

    class Meta:
        verbose_name = "Gasto"
        verbose_name_plural = "Gastos"
        ordering = ['-fecha_hora']

    def __str__(self):
        return f"{self.concepto} - ${self.monto_usd}"

    def clean(self):
        super().clean()
        if self.monto_usd <= 0:
            raise ValidationError({'monto_usd': 'El monto debe ser mayor a cero.'})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
