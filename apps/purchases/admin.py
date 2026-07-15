from django.contrib import admin
from .models import Compra, CompraItem


class CompraItemInline(admin.TabularInline):
    model = CompraItem
    extra = 0


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ('proveedor_nombre', 'fecha_hora', 'usuario', 'costo_total')
    list_filter = ('fecha_hora',)
    readonly_fields = ('fecha_hora', 'usuario')
    inlines = [CompraItemInline]
