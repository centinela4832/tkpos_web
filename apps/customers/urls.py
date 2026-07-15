from django.urls import path
from . import views

app_name = 'customers'

urlpatterns = [
    path('', views.ClienteListView.as_view(), name='cliente_list'),
    path('crear/', views.ClienteCreateView.as_view(), name='cliente_create'),
    path('<int:pk>/editar/', views.ClienteUpdateView.as_view(), name='cliente_edit'),
    path('<int:pk>/eliminar/', views.ClienteDeleteView.as_view(), name='cliente_delete'),
    path('api/rapido/', views.cliente_rapido_api, name='cliente_rapido_api'),
    path('api/clientes/', views.api_clientes, name='api_clientes'),
]
