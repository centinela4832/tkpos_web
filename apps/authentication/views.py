from django.shortcuts import render, redirect
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def _redirect_for_rol(user):
    try:
        rol = user.profile.rol
        if rol == 'rrhh':
            return redirect(reverse('payroll:empleado_list'))
        if rol == 'supervisor':
            return redirect(reverse('sales:caja_list'))
        return redirect(reverse('sales:panel_ventas'))
    except:
        return redirect(reverse('sales:panel_ventas'))


def login_view(request):
    if request.user.is_authenticated:
        return _redirect_for_rol(request.user)

    storage = messages.get_messages(request)
    storage.used = True

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return _redirect_for_rol(user)
        messages.error(request, 'Usuario o contraseña incorrectos.')

    return render(request, 'registration/login.html')


def logout_view(request):
    storage = messages.get_messages(request)
    storage.used = True
    logout(request)
    response = redirect(reverse('auth:login'))
    response.delete_cookie('messages')
    return response
