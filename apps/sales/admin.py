# apps/sales/admin.py
from django.contrib import admin
from .models import CajaTurno, Venta

@admin.register(CajaTurno)
class CajaTurnoAdmin(admin.ModelAdmin):
    list_display = ('cajero', 'fecha_apertura', 'fecha_cierre', 'monto_inicial_usd', 'monto_final_efectivo_usd', 'abierta')
    list_filter = ('abierta', 'fecha_apertura')
    search_fields = ('cajero__username',)
    
    # Bloqueamos la edición de las fechas automáticas en el formulario
    readonly_fields = ('fecha_apertura',)

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    # Mostramos los identificadores, totales y la tasa BCV que se congeló en la venta
    list_display = ('id_corto', 'turno_caja', 'fecha_hora', 'total_usd', 'total_ves', 'tasa_bcv_aplicada')
    list_filter = ('fecha_hora', 'turno_caja__cajero')
    readonly_fields = ('id', 'fecha_hora', 'turno_caja', 'subtotal_usd', 'impuesto_usd', 'total_usd', 'tasa_bcv_aplicada', 'ticket_snapshot')
    search_fields = ('nombre_cliente',)
    
    def id_corto(self, obj):
        """Muestra una versión corta y legible del UUID en la lista"""
        return f"#{str(obj.id)[:8]}"
    id_corto.short_description = "Código de Venta"