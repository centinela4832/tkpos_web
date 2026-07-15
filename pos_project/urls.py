from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import FileResponse
from pathlib import Path

def service_worker(request):
    resp = FileResponse(open(Path(settings.STATICFILES_DIRS[0]) / 'sw.js', 'rb'))
    resp['Service-Worker-Allowed'] = '/'
    resp['Content-Type'] = 'application/javascript'
    return resp

urlpatterns = [
    path('admin/', admin.site.urls),
    path('ventas/', include('apps.sales.urls')),
    path('inventario/', include('apps.inventory.urls')),
    path('clientes/', include('apps.customers.urls')),
    path('compras/', include('apps.purchases.urls')),
    path('gastos/', include('apps.expenses.urls')),
    path('cuentas/', include('apps.accounts_finance.urls')),
    path('reportes/', include('apps.reports.urls')),
    path('nomina/', include('apps.payroll.urls')),
    path('', include('apps.authentication.urls')),
    path('sw.js', service_worker, name='service_worker'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
