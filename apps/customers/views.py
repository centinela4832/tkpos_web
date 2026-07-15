import json
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from .models import Cliente


@login_required
def api_clientes(request):
    qs = Cliente.objects.all().order_by('nombre')
    data = [{'id': c.id, 'cedula': c.cedula, 'nombre': c.nombre, 'telefono': c.telefono} for c in qs]
    return JsonResponse(data, safe=False)


class ClienteListView(LoginRequiredMixin, ListView):
    model = Cliente
    template_name = 'customers/cliente_list.html'
    context_object_name = 'clientes'
    paginate_by = 500

    def get_queryset(self):
        return Cliente.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_count'] = Cliente.objects.count()
        return context


class ClienteCreateView(LoginRequiredMixin, CreateView):
    model = Cliente
    template_name = 'customers/cliente_form.html'
    fields = ['cedula', 'nombre', 'telefono', 'direccion']
    success_url = reverse_lazy('customers:cliente_list')


class ClienteUpdateView(LoginRequiredMixin, UpdateView):
    model = Cliente
    template_name = 'customers/cliente_form.html'
    fields = ['cedula', 'nombre', 'telefono', 'direccion']
    success_url = reverse_lazy('customers:cliente_list')


class ClienteDeleteView(LoginRequiredMixin, DeleteView):
    model = Cliente
    template_name = 'customers/cliente_confirm_delete.html'
    success_url = reverse_lazy('customers:cliente_list')


@login_required
@require_POST
def cliente_rapido_api(request):
    try:
        data = json.loads(request.body)
        cedula = data.get('cedula', '').strip()
        nombre = data.get('nombre', '').strip()
        if not cedula or not nombre:
            return JsonResponse({'error': 'Cédula y nombre son obligatorios.'}, status=400)
        if Cliente.objects.filter(cedula=cedula).exists():
            return JsonResponse({'error': 'Ya existe un cliente con esa cédula.'}, status=400)
        cliente = Cliente.objects.create(cedula=cedula, nombre=nombre)
        return JsonResponse({'id': cliente.id, 'nombre': cliente.nombre, 'cedula': cliente.cedula})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)
