from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('api/productos/', views.api_productos, name='api_productos'),
    path('', views.ProductoListView.as_view(), name='producto_list'),
    path('crear/', views.ProductoCreateView.as_view(), name='producto_create'),
    path('<int:pk>/editar/', views.ProductoUpdateView.as_view(), name='producto_edit'),
    path('<int:pk>/eliminar/', views.ProductoDeleteView.as_view(), name='producto_delete'),
]
