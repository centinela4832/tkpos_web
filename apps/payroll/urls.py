from django.urls import path
from . import views

app_name = 'payroll'

urlpatterns = [
    path('', views.EmpleadoListView.as_view(), name='empleado_list'),
    path('empleado/crear/', views.EmpleadoCreateView.as_view(), name='empleado_create'),
    path('empleado/<int:pk>/editar/', views.EmpleadoUpdateView.as_view(), name='empleado_edit'),
    path('empleado/<int:pk>/eliminar/', views.EmpleadoDeleteView.as_view(), name='empleado_delete'),
    path('nominas/', views.PeriodoListView.as_view(), name='periodo_list'),
    path('nominas/crear/', views.procesar_nomina, name='periodo_create'),
    path('nominas/<int:pk>/pagar/<int:pk_pago>/', views.marcar_pagado, name='pago_pagar'),
    path('nominas/<int:pk>/pagar-todo/', views.pagar_todo, name='pagar_todo'),
    path('nominas/<int:pk>/cerrar/', views.cerrar_periodo, name='cerrar_periodo'),
]
