# apps/currency_bcv/updater.py
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore, register_events
from .utils import extraer_tasa_bcv_oficial
from .models import TasaBCV

def ejecutar_actualizacion_tasa():
    """Guarda las tasas de USD y EUR en la base de datos si cambiaron"""
    diccionario_tasas = extraer_tasa_bcv_oficial()
    
    for codigo_moneda, nuevo_valor in diccionario_tasas.items():
        if nuevo_valor:
            tasa_anterior = TasaBCV.obtener_tasa_actual(moneda=codigo_moneda)
            
            if tasa_anterior != nuevo_valor:
                TasaBCV.objects.create(moneda=codigo_moneda, valor=nuevo_valor)
                print(f"[BCV] {codigo_moneda} registrado: {nuevo_valor} VES")

def start():
    """Inicia el planificador de tareas en segundo plano"""
    scheduler = BackgroundScheduler()
    scheduler.add_jobstore(DjangoJobStore(), "default")
    
    # Programamos la tarea para que se ejecute cada hora (puedes ajustarlo a horas específicas)
    scheduler.add_job(
        ejecutar_actualizacion_tasa,
        trigger="interval",
        hours=1,
        id="actualizar_tasa_bcv_job",
        max_instances=1,
        replace_existing=True,
    )
    
    register_events(scheduler)
    scheduler.start()
    print("[BCV PLANIFICADOR] Tarea en segundo plano iniciada correctamente.")