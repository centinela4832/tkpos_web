from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('', views.CuentaListView.as_view(), name='cuenta_list'),
    path('crear/', views.CuentaCreateView.as_view(), name='cuenta_create'),
    path('abono/crear/', views.AbonoCreateView.as_view(), name='abono_create'),
]
