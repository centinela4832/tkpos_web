# apps/inventory/models.py
from django.db import models
from django.core.exceptions import ValidationError


# 1. AQUÍ ESTÁ EL TRUCO: Importamos la "Pizarra" desde la aplicación de la tasa
from apps.currency_bcv.models import TasaBCV

class Categoria(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True, null=True)

    class Meta:
        verbose_name = "Categoría"
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    # Tipos de unidad de medida permitidos
    und = 'UND'
    kg = 'KG'
    
    TIPO_UNIDAD_CHOICES = [
        (und, 'Unidad'),
        (kg, 'Kilogramo'),
    ]

    codigo_barras = models.CharField(max_length=50, unique=True, blank=True, null=True, help_text="Código único o SKU")
    nombre = models.CharField(max_length=150)
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='productos')
    
    # Precios basados estrictamente en Dólares (Evita pérdidas por inflación)
    costo_usd = models.DecimalField(max_digits=10, decimal_places=2, help_text="Precio de compra al proveedor")
    precio_venta_usd = models.DecimalField(max_digits=10, decimal_places=2, help_text="Precio de venta al público")
    
    # Manejo preciso de Stock
    tipo_unidad = models.CharField(max_length=5, choices=TIPO_UNIDAD_CHOICES, default=und)
    stock_actual = models.DecimalField(max_digits=12, decimal_places=3, default=0.000)
    stock_minimo = models.DecimalField(max_digits=12, decimal_places=3, default=1.000, help_text="Mínimo permitido antes de activar alerta")
    
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True, verbose_name="Imagen")
    total_vendido = models.IntegerField(default=0, verbose_name="Unidades vendidas (histórico)")
    activo = models.BooleanField(default=True)
    creado_el = models.DateTimeField(auto_now_add=True)
    actualizado_el = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Producto"
        verbose_name_plural = "Productos"
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_unidad_display()})"

    def clean(self):
        """
        Validación arquitectónica empresarial:
        Si el producto es por UNIDAD, el stock no puede contener decimales.
        """
        super().clean()
        
        if self.tipo_unidad == self.und:
            # Comprobamos si el stock tiene parte decimal remanente
            if self.stock_actual % 1 != 0:
                raise ValidationError({
                    'stock_actual': 'Los productos medidos por UNIDAD no pueden tener fracciones o decimales en el stock.'
                })
            if self.stock_minimo % 1 != 0:
                raise ValidationError({
                    'stock_minimo': 'El stock mínimo para productos por UNIDAD debe ser un número entero.'
                })

    def save(self, *args, **kwargs):
        # Ejecuta obligatoriamente las validaciones del método clean antes de guardar en la base de datos
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def necesita_reposicion(self):
        """Retorna True si el stock actual está por debajo del límite mínimo configurado"""
        return self.stock_actual <= self.stock_minimo
    

# ========================================================
    # 2. NUEVA FUNCIÓN INTELIGENTE: CALCULAR PRECIO EN BS
    # ========================================================
# === Precios dinámicos para consulta en el panel ===
    
    @property
    def precio_venta_bves(self):
        """Precio estándar de contado (Usa la tasa del Dólar)"""
        tasa_usd = TasaBCV.obtener_tasa_actual(moneda='USD')
        if tasa_usd:
            return round(self.precio_venta_usd * tasa_usd, 2)
        return 0.00

    @property
    def precio_credito_bves(self):
        """Precio indexado para ventas a crédito (Usa la tasa del Euro)"""
        tasa_eur = TasaBCV.obtener_tasa_actual(moneda='EUR')
        if tasa_eur:
            return round(self.precio_venta_usd * tasa_eur, 2)
        return 0.00