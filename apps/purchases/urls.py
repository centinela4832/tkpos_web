from django.urls import path
from . import views

app_name = 'purchases'

urlpatterns = [
    path('', views.CompraListView.as_view(), name='compra_list'),
    path('crear/', views.CompraCreateView.as_view(), name='compra_create'),
    path('<int:pk>/eliminar/', views.CompraDeleteView.as_view(), name='compra_delete'),
]
