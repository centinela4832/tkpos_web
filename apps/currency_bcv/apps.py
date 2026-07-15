# apps/currency_bcv/apps.py
from django.apps import AppConfig
import sys

class CurrencyBcvConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.currency_bcv'
    verbose_name = "Control de Divisas BCV"

    def ready(self):
        from . import updater
        
        # Iniciar el planificador (corre cada hora)
        try:
            updater.start()
        except Exception as e:
            print(f"[BCV] Planificador ya estaba en ejecución: {e}")
        
        # Forzar una actualización al arrancar
        try:
            updater.ejecutar_actualizacion_tasa()
            print("[BCV] Primera tasa extraída con éxito en el arranque.")
        except Exception as e:
            print(f"[BCV ERROR] No se pudo extraer la tasa automáticamente al arrancar: {e}")