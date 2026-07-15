from django.contrib import admin
from .models import Gasto


@admin.register(Gasto)
class GastoAdmin(admin.ModelAdmin):
    list_display = ('concepto', 'monto_usd', 'categoria', 'fecha_hora', 'usuario')
    list_filter = ('categoria', 'fecha_hora')
    readonly_fields = ('fecha_hora', 'usuario')
