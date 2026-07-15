import json
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.db.models import F, Sum
from django.shortcuts import get_object_or_404
from .models import Compra, CompraItem
from apps.inventory.models import Producto


class CompraListView(LoginRequiredMixin, ListView):
    model = Compra
    template_name = 'purchases/compra_list.html'
    context_object_name = 'compras'
    paginate_by = 500

    def get_queryset(self):
        return Compra.objects.prefetch_related('items__producto').all()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_count'] = Compra.objects.count()
        return ctx


class CompraCreateView(LoginRequiredMixin, CreateView):
    model = Compra
    template_name = 'purchases/compra_form.html'
    fields = ['proveedor_nombre', 'nota']
    success_url = reverse_lazy('purchases:compra_list')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['productos'] = Producto.objects.filter(activo=True).order_by('nombre')
        return ctx

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        response = super().form_valid(form)
        compra = self.object
        items_data = json.loads(self.request.POST.get('items_json', '[]'))
        for item in items_data:
            CompraItem.objects.create(
                compra=compra,
                producto_id=item['producto_id'],
                cantidad=item['cantidad'],
                costo_unitario_usd=item['costo_unitario_usd'],
            )
            Producto.objects.filter(id=item['producto_id']).update(
                stock_actual=F('stock_actual') + item['cantidad'],
                costo_usd=item['costo_unitario_usd'],
            )
        return response


class CompraDeleteView(LoginRequiredMixin, DeleteView):
    model = Compra
    template_name = 'purchases/compra_confirm_delete.html'
    success_url = reverse_lazy('purchases:compra_list')

    def form_valid(self, form):
        compra = self.object
        for item in compra.items.all():
            Producto.objects.filter(id=item.producto_id).update(
                stock_actual=F('stock_actual') - item.cantidad
            )
        return super().form_valid(form)
