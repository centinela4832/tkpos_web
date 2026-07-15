import json
from datetime import date
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from .models import Empleado, PeriodoNomina, PagoNomina


class EmpleadoListView(LoginRequiredMixin, ListView):
    model = Empleado
    template_name = 'payroll/empleado_list.html'
    context_object_name = 'empleados'
    paginate_by = 500

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_count'] = Empleado.objects.count()
        return ctx


class EmpleadoCreateView(LoginRequiredMixin, CreateView):
    model = Empleado
    template_name = 'payroll/empleado_form.html'
    fields = ['cedula', 'nombre', 'telefono', 'direccion', 'cargo', 'salario_base_usd', 'fecha_ingreso', 'activo']
    success_url = reverse_lazy('payroll:empleado_list')


class EmpleadoUpdateView(LoginRequiredMixin, UpdateView):
    model = Empleado
    template_name = 'payroll/empleado_form.html'
    fields = ['cedula', 'nombre', 'telefono', 'direccion', 'cargo', 'salario_base_usd', 'fecha_ingreso', 'activo']
    success_url = reverse_lazy('payroll:empleado_list')


class EmpleadoDeleteView(LoginRequiredMixin, DeleteView):
    model = Empleado
    template_name = 'payroll/empleado_confirm_delete.html'
    success_url = reverse_lazy('payroll:empleado_list')


class PeriodoListView(LoginRequiredMixin, ListView):
    model = PeriodoNomina
    template_name = 'payroll/periodo_list.html'
    context_object_name = 'periodos'
    paginate_by = 500

    def get_queryset(self):
        return PeriodoNomina.objects.prefetch_related('pagos__empleado').all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_count'] = PeriodoNomina.objects.count()
        return ctx


@login_required
def procesar_nomina(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        periodo = PeriodoNomina.objects.create(
            fecha_inicio=data['fecha_inicio'],
            fecha_fin=data['fecha_fin'],
            fecha_pago=data['fecha_pago'],
            usuario=request.user,
        )
        for pago_data in data['pagos']:
            empleado = get_object_or_404(Empleado, id=pago_data['empleado_id'])
            PagoNomina.objects.create(
                periodo=periodo,
                empleado=empleado,
                salario_base_usd=pago_data['salario_base_usd'],
                dias_trabajados=pago_data['dias_trabajados'],
                bonos_usd=pago_data.get('bonos_usd', 0),
                deducciones_usd=pago_data.get('deducciones_usd', 0),
                total_usd=pago_data['total_usd'],
                nota=pago_data.get('nota', ''),
            )
        messages.success(request, f'Nómina creada: {periodo}')
        return redirect('payroll:periodo_list')

    empleados = Empleado.objects.filter(activo=True)
    context = {'empleados': empleados}
    return render(request, 'payroll/procesar_nomina.html', context)


@login_required
def marcar_pagado(request, pk, pk_pago):
    pago = get_object_or_404(PagoNomina, id=pk_pago, periodo_id=pk)
    pago.pagado = not pago.pagado
    pago.save()
    return redirect('payroll:periodo_list')


@login_required
def pagar_todo(request, pk):
    periodo = get_object_or_404(PeriodoNomina, pk=pk)
    periodo.pagos.filter(pagado=False).update(pagado=True)
    messages.success(request, f'Todos los pagos del período han sido marcados como pagados.')
    return redirect('payroll:periodo_list')


@login_required
def cerrar_periodo(request, pk):
    periodo = get_object_or_404(PeriodoNomina, pk=pk)
    if periodo.cerrado:
        messages.warning(request, 'El período ya está cerrado.')
        return redirect('payroll:periodo_list')
    periodo.pagos.filter(pagado=False).update(pagado=True)
    periodo.cerrado = True
    periodo.save()
    messages.success(request, f'Período cerrado correctamente.')
    return redirect('payroll:periodo_list')
