# apps/sales/urls.py
from django.urls import path
from . import views
from .views import panel_ventas_view

app_name = 'sales'

urlpatterns = [
    path('api/tasas/', views.api_tasas, name='api_tasas'),
    path('panel/', panel_ventas_view, name='panel_ventas'),
    path('procesar/', views.procesar_venta, name='procesar_venta'),
    path('ticket/<uuid:venta_id>/html/', views.ver_detalle_ticket_html, name='ticket_html'),
    path('ticket/<uuid:venta_id>/pdf/', views.descargar_ticket_pdf, name='ticket_pdf'),
    path('ticket/<uuid:venta_id>/jpg/', views.descargar_ticket_jpg, name='ticket_jpg'),
    path('caja/', views.caja_list, name='caja_list'),
    path('caja/abrir/', views.caja_abrir, name='caja_abrir'),
    path('caja/<int:pk>/cerrar/', views.caja_cerrar, name='caja_cerrar'),
    path('anular/<uuid:venta_id>/', views.anular_venta, name='anular_venta'),
]