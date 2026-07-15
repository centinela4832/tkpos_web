from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Cuenta, Abono


class CuentaListView(LoginRequiredMixin, ListView):
    model = Cuenta
    template_name = 'accounts_finance/cuenta_list.html'
    context_object_name = 'cuentas'
    paginate_by = 500

    def get_queryset(self):
        return Cuenta.objects.select_related('cliente', 'usuario').all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_count'] = Cuenta.objects.count()
        return context


class CuentaCreateView(LoginRequiredMixin, CreateView):
    model = Cuenta
    template_name = 'accounts_finance/cuenta_form.html'
    fields = ['tipo', 'cliente', 'proveedor_nombre', 'monto_original', 'descripcion']
    success_url = reverse_lazy('accounts:cuenta_list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)


class AbonoCreateView(LoginRequiredMixin, CreateView):
    model = Abono
    template_name = 'accounts_finance/abono_form.html'
    fields = ['cuenta', 'monto', 'nota']
    success_url = reverse_lazy('accounts:cuenta_list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['cuenta_pk'] = self.request.GET.get('cuenta', '')
        return ctx
