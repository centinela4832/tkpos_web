# apps/inventory/admin.py
from django.contrib import admin
from .models import Categoria, Producto

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion')
    search_fields = ('nombre',)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    # Aquí le decimos qué columnas queremos ver en nuestra lista de productos
    list_display = ('nombre', 'categoria', 'precio_venta_usd', 'precio_venta_bves', 'precio_credito_bves', 'tipo_unidad', 'stock_actual', 'activo')
    
    # Añadimos buscadores y filtros laterales para trabajar como un profesional
    list_filter = ('tipo_unidad', 'activo', 'categoria')
    search_fields = ('nombre', 'codigo_barras')

# Register your models here.
