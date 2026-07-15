from django.contrib import admin
from .models import Empleado, PeriodoNomina, PagoNomina


@admin.register(Empleado)
class EmpleadoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'cedula', 'cargo', 'salario_base_usd', 'activo')
    list_filter = ('activo',)


@admin.register(PeriodoNomina)
class PeriodoNominaAdmin(admin.ModelAdmin):
    list_display = ('fecha_inicio', 'fecha_fin', 'fecha_pago', 'cerrado', 'usuario')


@admin.register(PagoNomina)
class PagoNominaAdmin(admin.ModelAdmin):
    list_display = ('periodo', 'empleado', 'total_usd', 'pagado')
