# apps/sales/views.py
import json
import traceback
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db import transaction
from django.db.models import F, Sum
from django.utils.timezone import now
from django.contrib.auth.models import User
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from apps.currency_bcv.models import TasaBCV
from apps.customers.models import Cliente
from apps.inventory.models import Producto
from apps.accounts_finance.models import Cuenta
from apps.authentication.models import UserProfile
from .models import CajaTurno, Venta


@login_required
def api_tasas(request):
    usd = TasaBCV.obtener_tasa_actual('USD')
    eur = TasaBCV.obtener_tasa_actual('EUR')
    return JsonResponse({'USD': str(usd or ''), 'EUR': str(eur or '')})


@login_required
def panel_ventas_view(request):
    profile = getattr(request.user, 'profile', None)
    if profile and profile.rol == 'cajero' and not profile.puede_vender:
        messages.error(request, 'No tienes permiso para vender. Solicita autorización al supervisor o administrador.')
        return redirect(reverse('sales:caja_list'))

    turno_activo = CajaTurno.objects.filter(cajero=request.user, abierta=True).first()

    if not turno_activo:
        if profile and profile.rol == 'cajero':
            messages.warning(request, "No tienes un turno de caja abierto. Solicita al supervisor o administrador que abra tu turno.")
            return redirect(reverse('sales:caja_list'))
        messages.warning(request, "Para poder facturar, primero debes abrir tu turno de caja con tu saldo inicial.")
        return redirect(reverse('sales:caja_abrir'))

    tasa_usd = TasaBCV.obtener_tasa_actual(moneda='USD') or 0.00
    tasa_eur = TasaBCV.obtener_tasa_actual(moneda='EUR') or 0.00

    productos = Producto.objects.filter(activo=True).order_by('-total_vendido')
    clientes = Cliente.objects.all()

    context = {
        'turno_caja': turno_activo,
        'tasa_usd': tasa_usd,
        'tasa_eur': tasa_eur,
        'productos': productos,
        'clientes': clientes,
    }

    return render(request, 'sales/panel_ventas.html', context)


@login_required
@require_POST
@transaction.atomic
def procesar_venta(request):
    try:
        data = json.loads(request.body)
        items = data.get('items', [])
        modalidad = data.get('modalidad', 'contado')
        nombre_cliente = data.get('nombre_cliente', '').strip()
        cliente_id = data.get('cliente_id')

        if not items:
            return JsonResponse({'error': 'El carrito está vacío.'}, status=400)

        if not cliente_id:
            return JsonResponse({'error': 'Debe seleccionar un cliente para procesar la venta.'}, status=400)

        profile = getattr(request.user, 'profile', None)
        if profile and profile.rol == 'cajero' and not profile.puede_vender:
            return JsonResponse({'error': 'No tienes permiso para vender. Solicita autorización al supervisor o administrador.'}, status=403)

        turno = CajaTurno.objects.select_for_update().filter(cajero=request.user, abierta=True).first()
        if not turno:
            return JsonResponse({'error': 'Debes tener un turno de caja abierto.'}, status=400)

        moneda = 'EUR' if modalidad == 'credito' else 'USD'
        tasa = TasaBCV.obtener_tasa_actual(moneda=moneda)
        if not tasa:
            return JsonResponse({'error': f'No se pudo obtener la tasa BCV ({moneda}).'}, status=400)

        subtotal = Decimal('0.00')
        snapshot = []

        for item in items:
            producto = Producto.objects.select_for_update().get(id=item['producto_id'], activo=True)
            cantidad = Decimal(str(item['cantidad']))
            precio_usd = Decimal(str(item['precio_usd']))
            subtotal += precio_usd * cantidad

            subtotal_item = float(precio_usd * cantidad)
            snapshot.append({
                'producto_id': str(producto.id),
                'nombre': producto.nombre,
                'cantidad': float(cantidad),
                'unidad': item.get('unidad', 'UND'),
                'precio_usd': float(precio_usd),
                'subtotal_usd': subtotal_item,
            })

            if producto.stock_actual < cantidad:
                return JsonResponse({
                    'error': f'Stock insuficiente para "{producto.nombre}". Disponible: {producto.stock_actual}'
                }, status=400)

        cliente_obj = None
        if cliente_id:
            cliente_obj = Cliente.objects.get(id=cliente_id)

        subtotal = subtotal.quantize(Decimal('0.01'))

        venta = Venta.objects.create(
            turno_caja=turno,
            condicion_venta=modalidad,
            cliente=cliente_obj,
            nombre_cliente=nombre_cliente or (cliente_obj.nombre if cliente_obj else None),
            subtotal_usd=subtotal,
            total_usd=subtotal,
            tasa_bcv_aplicada=tasa,
            ticket_snapshot=snapshot,
        )

        for item in items:
            cant = Decimal(str(item['cantidad']))
            Producto.objects.filter(id=item['producto_id']).update(
                stock_actual=F('stock_actual') - cant,
                total_vendido=F('total_vendido') + cant
            )

        # Re-read updated stocks for broadcast
        updated_stocks = []
        for item in items:
            p = Producto.objects.get(id=item['producto_id'])
            updated_stocks.append({
                'id': p.id,
                'stock_actual': float(p.stock_actual),
            })

        def broadcast():
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'stock_updates',
                {'type': 'stock_update', 'data': {'stocks': updated_stocks}},
            )

        transaction.on_commit(broadcast)

        if modalidad == 'credito':
            Cuenta.objects.create(
                tipo='cobrar',
                cliente=cliente_obj,
                monto_original=venta.total_usd,
                saldo_pendiente=venta.total_usd,
                descripcion=f"Venta #{str(venta.id)[:8]}",
                usuario=request.user,
                venta=venta,
            )

        return JsonResponse({
            'success': True,
            'venta_id': str(venta.id),
            'total_usd': float(venta.total_usd),
            'total_ves': float(venta.total_ves),
            'nombre_cliente': nombre_cliente or '',
            'tasa_bcv': float(tasa),
            'items': snapshot,
            'condicion': modalidad,
        })

    except Producto.DoesNotExist:
        return JsonResponse({'error': 'Producto no encontrado o inactivo.'}, status=400)
    except Exception as e:
        traceback.print_exc()
        return JsonResponse({'error': str(e)}, status=500)


@login_required
@require_POST
@transaction.atomic
def anular_venta(request, venta_id):
    try:
        data = json.loads(request.body)
        password = data.get('password', '')

        if not password:
            return JsonResponse({'error': 'Debe ingresar la contraseña del supervisor o administrador.'}, status=400)

        from django.contrib.auth.hashers import check_password
        staff = User.objects.filter(
            profile__rol__in=('supervisor', 'admin'),
            is_active=True
        )
        autorizado = None
        for user in staff:
            if check_password(password, user.password):
                autorizado = user
                break

        if not autorizado:
            return JsonResponse({'error': 'Contraseña incorrecta o no pertenece a un supervisor/administrador.'}, status=403)

        venta = get_object_or_404(Venta, id=venta_id, anulada=False)

        for item in venta.ticket_snapshot:
            Producto.objects.filter(id=item['producto_id']).update(
                stock_actual=F('stock_actual') + item['cantidad'],
                total_vendido=F('total_vendido') - item['cantidad']
            )

        # Re-read restored stocks for broadcast
        updated_stocks = []
        for item in venta.ticket_snapshot:
            p = Producto.objects.get(id=item['producto_id'])
            updated_stocks.append({'id': p.id, 'stock_actual': float(p.stock_actual)})

        def broadcast():
            channel_layer = get_channel_layer()
            async_to_sync(channel_layer.group_send)(
                'stock_updates',
                {'type': 'stock_update', 'data': {'stocks': updated_stocks}},
            )

        transaction.on_commit(broadcast)

        if venta.condicion_venta == 'credito':
            Cuenta.objects.filter(venta=venta).update(estado='cancelado')

        venta.anulada = True
        venta.anulada_por = autorizado
        venta.fecha_anulacion = now()
        venta.save(update_fields=['anulada', 'anulada_por', 'fecha_anulacion'])

        return JsonResponse({'success': True, 'venta_id': str(venta.id)})

    except Exception as e:
        traceback.print_exc()
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def ver_detalle_ticket_html(request, venta_id):
    venta = get_object_or_404(Venta, id=venta_id)
    return render(request, 'sales/tickets/ticket_80mm.html', {'venta': venta})


@login_required
def descargar_ticket_pdf(request, venta_id):
    from django.http import HttpResponse
    return HttpResponse(f"PDF para venta {venta_id} (próximamente)")


@login_required
def descargar_ticket_jpg(request, venta_id):
    from django.http import HttpResponse
    return HttpResponse(f"JPG para venta {venta_id} (próximamente)")


@login_required
def caja_list(request):
    profile = getattr(request.user, 'profile', None)
    if profile and profile.rol in ('supervisor', 'admin'):
        turnos = CajaTurno.objects.select_related('cajero').order_by('-fecha_apertura')
    else:
        turnos = CajaTurno.objects.filter(cajero=request.user).order_by('-fecha_apertura')
    return render(request, 'sales/caja_list.html', {'turnos': turnos})


@login_required
def caja_abrir(request):
    profile = getattr(request.user, 'profile', None)
    rol = profile.rol if profile else ''

    if rol == 'cajero':
        messages.warning(request, 'No puedes abrir tu propio turno. Solicita al supervisor o administrador que lo haga.')
        return redirect(reverse('sales:caja_list'))

    if request.method == 'POST':
        try:
            monto = Decimal(request.POST.get('monto_inicial_usd', '0'))
        except:
            messages.error(request, 'Monto inválido.')
            return redirect(reverse('sales:caja_abrir'))

        cajero_id = request.POST.get('cajero')
        if cajero_id:
            try:
                cajero = User.objects.get(pk=cajero_id, profile__rol='cajero')
            except User.DoesNotExist:
                messages.error(request, 'Cajero no válido.')
                return redirect(reverse('sales:caja_abrir'))
        elif rol == 'admin':
            cajero = request.user
        else:
            messages.error(request, 'Debes seleccionar un cajero.')
            return redirect(reverse('sales:caja_abrir'))

        turno_activo = CajaTurno.objects.filter(cajero=cajero, abierta=True).first()
        if turno_activo:
            messages.info(request, f'{cajero.get_full_name() or cajero.username} ya tiene un turno abierto desde {turno_activo.fecha_apertura.strftime("%d/%m/%Y %H:%M")}.')
            return redirect(reverse('sales:caja_list'))

        turno = CajaTurno.objects.create(cajero=cajero, monto_inicial_usd=monto)
        profile_cajero, _ = UserProfile.objects.get_or_create(user=cajero)
        profile_cajero.puede_vender = True
        profile_cajero.save(update_fields=['puede_vender'])
        messages.success(request, f'Turno de caja abierto para {cajero.get_full_name() or cajero.username}.')
        return redirect(reverse('sales:caja_list'))

    cajeros = User.objects.filter(profile__rol='cajero').order_by('username')
    return render(request, 'sales/caja_abrir.html', {'cajeros': cajeros})


@login_required
def caja_cerrar(request, pk):
    profile = getattr(request.user, 'profile', None)
    rol = profile.rol if profile else ''

    if rol in ('supervisor', 'admin'):
        turno = get_object_or_404(CajaTurno, pk=pk, abierta=True)
    else:
        turno = get_object_or_404(CajaTurno, pk=pk, cajero=request.user, abierta=True)

    ventas = turno.ventas.all()
    total_ventas_usd = sum(v.total_usd for v in ventas)
    esperado_usd = turno.monto_inicial_usd + total_ventas_usd

    if request.method == 'POST':
        try:
            monto_real = Decimal(request.POST.get('monto_final_efectivo_usd', '0'))
        except:
            messages.error(request, 'Monto inválido.')
            return redirect(reverse('sales:caja_cerrar', args=[pk]))
        turno.monto_final_efectivo_usd = monto_real
        turno.fecha_cierre = now()
        turno.abierta = False
        turno.save()

        profile_cajero = getattr(turno.cajero, 'profile', None)
        if profile_cajero:
            profile_cajero.puede_vender = False
            profile_cajero.save(update_fields=['puede_vender'])

        messages.success(request, 'Turno de caja cerrado correctamente.')
        return redirect(reverse('sales:caja_list'))

    context = {
        'turno': turno,
        'ventas': ventas,
        'total_ventas_usd': total_ventas_usd,
        'esperado_usd': esperado_usd,
    }
    return render(request, 'sales/caja_cerrar.html', context)