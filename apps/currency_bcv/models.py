# apps/currency_bcv/models.py
from django.db import models

class TasaBCV(models.Model):
    DOLAR = 'USD'
    EURO = 'EUR'
    
    TIPO_MONEDA_CHOICES = [
        (DOLAR, 'Dólar Estadounidense'),
        (EURO, 'Euro'),
    ]
    moneda = models.CharField(max_length=3, choices=TIPO_MONEDA_CHOICES, default=DOLAR)
    valor = models.DecimalField(max_digits=10, decimal_places=4, help_text="Valor del USD en Bolívares (VES)")
    fecha_actualizacion = models.DateTimeField(auto_now_add=True, help_text="Momento en que se registró la tasa")
    origen = models.CharField(max_length=50, default="Automatizado (BCV Scraping)")

    class Meta:
        verbose_name = "Tasa BCV"
        verbose_name_plural = "Tasas BCV"
        ordering = ['-fecha_actualizacion']

    def __str__(self):
        return f"{self.valor} VES - {self.fecha_actualizacion.strftime('%d/%m/%Y %H:%M')}"

    @classmethod
    def obtener_tasa_actual(cls, moneda='USD'):
        """
        CORRECCIÓN: Asegurar que reciba 'moneda' con un valor por defecto ('USD')
        """
        # Filtramos explícitamente por la moneda que nos están pidiendo (USD o EUR)
        ultima_tasa = cls.objects.filter(moneda=moneda).first()
        if ultima_tasa:
            return ultima_tasa.valor
        return None

# Create your models here.
