# apps/currency_bcv/admin.py
from django.contrib import admin
from .models import TasaBCV

@admin.register(TasaBCV)
class TasaBCVAdmin(admin.ModelAdmin):
    list_display = ('valor', 'fecha_actualizacion', 'origen')
    list_filter = ('origen',)
# Register your models here.
