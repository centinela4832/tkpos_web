from datetime import datetime, timedelta
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from django.utils import timezone
from apps.sales.models import Venta
from apps.expenses.models import Gasto
from apps.accounts_finance.models import Cuenta


@login_required
def dashboard(request):
    hoy = timezone.now().date()
    inicio_mes_dt = timezone.make_aware(datetime(hoy.year, hoy.month, 1))

    ventas_hoy = Venta.objects.filter(fecha_hora__date=hoy)
    ventas_mes = Venta.objects.filter(fecha_hora__gte=inicio_mes_dt)

    total_ventas_hoy = ventas_hoy.aggregate(t=Sum('total_usd'))['t'] or 0
    total_ventas_mes = ventas_mes.aggregate(t=Sum('total_usd'))['t'] or 0
    cantidad_ventas_hoy = ventas_hoy.count()
    cantidad_ventas_mes = ventas_mes.count()

    gastos_hoy = Gasto.objects.filter(fecha_hora__date=hoy)
    gastos_mes = Gasto.objects.filter(fecha_hora__gte=inicio_mes_dt)

    total_gastos_hoy = gastos_hoy.aggregate(t=Sum('monto_usd'))['t'] or 0
    total_gastos_mes = gastos_mes.aggregate(t=Sum('monto_usd'))['t'] or 0

    cuentas_cobrar_pend = Cuenta.objects.filter(tipo='cobrar', estado='pendiente')
    cuentas_pagar_pend = Cuenta.objects.filter(tipo='pagar', estado='pendiente')

    total_por_cobrar = cuentas_cobrar_pend.aggregate(t=Sum('saldo_pendiente'))['t'] or 0
    total_por_pagar = cuentas_pagar_pend.aggregate(t=Sum('saldo_pendiente'))['t'] or 0

    ultimas_ventas = Venta.objects.select_related('turno_caja__cajero').order_by('-fecha_hora')[:10]

    ganancia_neta_mes = total_ventas_mes - total_gastos_mes

    context = {
        'total_ventas_hoy': total_ventas_hoy,
        'total_ventas_mes': total_ventas_mes,
        'cantidad_ventas_hoy': cantidad_ventas_hoy,
        'cantidad_ventas_mes': cantidad_ventas_mes,
        'total_gastos_hoy': total_gastos_hoy,
        'total_gastos_mes': total_gastos_mes,
        'total_por_cobrar': total_por_cobrar,
        'total_por_pagar': total_por_pagar,
        'ganancia_neta_mes': ganancia_neta_mes,
        'ultimas_ventas': ultimas_ventas,
        'hoy': hoy,
    }
    return render(request, 'reports/dashboard.html', context)


@login_required
def historial_ventas(request):
    hoy = timezone.now().date()

    fecha_desde_str = request.GET.get('desde', '')
    fecha_hasta_str = request.GET.get('hasta', '')

    try:
        fecha_desde = datetime.strptime(fecha_desde_str, '%Y-%m-%d').date() if fecha_desde_str else hoy - timedelta(days=7)
    except ValueError:
        fecha_desde = hoy - timedelta(days=7)

    try:
        fecha_hasta = datetime.strptime(fecha_hasta_str, '%Y-%m-%d').date() if fecha_hasta_str else hoy
    except ValueError:
        fecha_hasta = hoy

    if fecha_hasta < fecha_desde:
        fecha_desde, fecha_hasta = fecha_hasta, fecha_desde

    fecha_hasta_incl = fecha_hasta + timedelta(days=1)

    ventas = Venta.objects.filter(
        fecha_hora__gte=fecha_desde,
        fecha_hora__lt=fecha_hasta_incl,
    ).select_related('turno_caja__cajero').order_by('-fecha_hora')

    # group by date
    from itertools import groupby
    ventas_por_dia = {}
    for v in ventas:
        dia = v.fecha_hora.date()
        if dia not in ventas_por_dia:
            ventas_por_dia[dia] = {'ventas': [], 'total': 0, 'count': 0}
        ventas_por_dia[dia]['ventas'].append(v)
        ventas_por_dia[dia]['total'] += v.total_usd
        ventas_por_dia[dia]['count'] += 1

    # sort descending
    for dia in ventas_por_dia:
        ventas_por_dia[dia]['ventas'].sort(key=lambda x: x.fecha_hora, reverse=True)

    dias_ordenados = sorted(ventas_por_dia.keys(), reverse=True)

    dias_lista = [(dia, ventas_por_dia[dia]) for dia in dias_ordenados]

    context = {
        'dias_lista': dias_lista,
        'fecha_desde': fecha_desde,
        'fecha_hasta': fecha_hasta,
        'total_periodo': sum(v['total'] for v in ventas_por_dia.values()),
        'cantidad_periodo': sum(v['count'] for v in ventas_por_dia.values()),
    }
    return render(request, 'reports/historial_ventas.html', context)
