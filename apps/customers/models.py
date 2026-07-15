from django.db import models


class Cliente(models.Model):
    cedula = models.CharField(max_length=15, unique=True, verbose_name="Cédula / RIF")
    nombre = models.CharField(max_length=200, verbose_name="Nombre o Razón Social")
    telefono = models.CharField(max_length=20, blank=True, null=True, verbose_name="Teléfono")
    direccion = models.TextField(blank=True, null=True, verbose_name="Dirección")

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.cedula})"
