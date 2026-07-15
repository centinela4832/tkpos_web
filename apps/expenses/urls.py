from django.urls import path
from . import views

app_name = 'expenses'

urlpatterns = [
    path('', views.GastoListView.as_view(), name='gasto_list'),
    path('crear/', views.GastoCreateView.as_view(), name='gasto_create'),
    path('<int:pk>/eliminar/', views.GastoDeleteView.as_view(), name='gasto_delete'),
]
