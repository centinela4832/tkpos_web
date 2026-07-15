from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from .models import Producto, Categoria


def api_productos(request):
    qs = Producto.objects.select_related('categoria').filter(activo=True).order_by('-total_vendido')
    data = [{
        'id': p.id, 'nombre': p.nombre, 'precio_venta_usd': str(p.precio_venta_usd),
        'tipo_unidad': p.tipo_unidad, 'stock_actual': p.stock_actual,
        'imagen_url': p.imagen.url if p.imagen else '',
        'categoria': p.categoria.nombre if p.categoria else '',
    } for p in qs]
    return JsonResponse(data, safe=False)


class ProductoListView(LoginRequiredMixin, ListView):
    model = Producto
    template_name = 'inventory/producto_list.html'
    context_object_name = 'productos'
    paginate_by = 500

    def get_queryset(self):
        qs = Producto.objects.select_related('categoria')
        q = self.request.GET.get('q')
        if q:
            qs = qs.filter(nombre__icontains=q)
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_count'] = Producto.objects.count()
        return context


class ProductoCreateView(LoginRequiredMixin, CreateView):
    model = Producto
    template_name = 'inventory/producto_form.html'
    fields = ['codigo_barras', 'nombre', 'categoria', 'costo_usd', 'precio_venta_usd',
              'tipo_unidad', 'stock_actual', 'stock_minimo', 'imagen', 'activo']
    success_url = reverse_lazy('inventory:producto_list')


class ProductoUpdateView(LoginRequiredMixin, UpdateView):
    model = Producto
    template_name = 'inventory/producto_form.html'
    fields = ['codigo_barras', 'nombre', 'categoria', 'costo_usd', 'precio_venta_usd',
              'tipo_unidad', 'stock_actual', 'stock_minimo', 'imagen', 'activo']
    success_url = reverse_lazy('inventory:producto_list')


class ProductoDeleteView(LoginRequiredMixin, DeleteView):
    model = Producto
    template_name = 'inventory/producto_confirm_delete.html'
    success_url = reverse_lazy('inventory:producto_list')
