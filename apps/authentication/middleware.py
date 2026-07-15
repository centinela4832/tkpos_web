import re
from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


ROLE_URL_RULES = [
    (re.compile(r'^/ventas/caja/abrir/'), ['admin', 'supervisor']),
    (re.compile(r'^/ventas/caja/\d+/cerrar/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/ventas/caja/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/ventas/anular/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/ventas/panel/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/ventas/procesar/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/ventas/ticket/'), ['admin', 'supervisor', 'cajero']),
    (re.compile(r'^/inventario/'), ['admin']),
    (re.compile(r'^/clientes/'), ['admin', 'cajero']),
    (re.compile(r'^/compras/'), ['admin', 'supervisor']),
    (re.compile(r'^/gastos/'), ['admin', 'supervisor']),
    (re.compile(r'^/cuentas/'), ['admin', 'supervisor']),
    (re.compile(r'^/reportes/'), ['admin', 'supervisor']),
    (re.compile(r'^/nomina/'), ['admin', 'rrhh']),
    (re.compile(r'^/admin/'), ['admin']),
    (re.compile(r'^/ventas/'), ['admin', 'supervisor', 'cajero']),
]

PUBLIC_PATHS = [
    re.compile(r'^/login/'),
    re.compile(r'^/logout/'),
    re.compile(r'^/static/'),
    re.compile(r'^/media/'),
    re.compile(r'^/inventario/api/'),
    re.compile(r'^/clientes/api/'),
    re.compile(r'^/ventas/api/'),
]


class RoleAccessMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            path = request.path_info
            if any(p.match(path) for p in PUBLIC_PATHS):
                return self.get_response(request)

            profile = getattr(request.user, 'profile', None)
            if not profile:
                from .models import UserProfile
                profile, _ = UserProfile.objects.get_or_create(user=request.user)
            rol = profile.rol

            if rol == 'admin' or request.user.is_superuser or request.user.is_staff:
                return self.get_response(request)

            allowed = False
            matched = False
            for pattern, roles in ROLE_URL_RULES:
                if pattern.match(path):
                    matched = True
                    if rol in roles:
                        allowed = True
                    break
            if matched and not allowed:
                messages.error(request, f'No tienes permisos para acceder a esta sección (rol: {rol}).')
                safe_urls = {'rrhh': 'payroll:empleado_list', 'cajero': 'sales:panel_ventas', 'supervisor': 'sales:caja_list'}
                url_name = safe_urls.get(rol, 'auth:login')
                return redirect(reverse(url_name))

        return self.get_response(request)
