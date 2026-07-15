from .models import TasaBCV

def tasas_bcv(request):
    return {
        'tasa_usd': TasaBCV.obtener_tasa_actual('USD') or 0.00,
        'tasa_eur': TasaBCV.obtener_tasa_actual('EUR') or 0.00,
    }
