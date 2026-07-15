from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('ventas/', views.historial_ventas, name='historial_ventas'),
]
