from django.contrib import admin
from .models import Cuenta, Abono


class AbonoInline(admin.TabularInline):
    model = Abono
    extra = 0
    readonly_fields = ('fecha_hora', 'usuario')


@admin.register(Cuenta)
class CuentaAdmin(admin.ModelAdmin):
    list_display = ('tipo', 'cliente', 'proveedor_nombre', 'monto_original', 'saldo_pendiente', 'estado', 'fecha_creacion')
    list_filter = ('tipo', 'estado', 'fecha_creacion')
    inlines = [AbonoInline]
