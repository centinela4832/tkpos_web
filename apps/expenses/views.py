from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Gasto


class GastoListView(LoginRequiredMixin, ListView):
    model = Gasto
    template_name = 'expenses/gasto_list.html'
    context_object_name = 'gastos'
    paginate_by = 500

    def get_queryset(self):
        return Gasto.objects.select_related('usuario').all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_count'] = Gasto.objects.count()
        return context


class GastoCreateView(LoginRequiredMixin, CreateView):
    model = Gasto
    template_name = 'expenses/gasto_form.html'
    fields = ['concepto', 'monto_usd', 'categoria', 'nota']
    success_url = reverse_lazy('expenses:gasto_list')

    def form_valid(self, form):
        form.instance.usuario = self.request.user
        return super().form_valid(form)


class GastoDeleteView(LoginRequiredMixin, DeleteView):
    model = Gasto
    template_name = 'expenses/gasto_confirm_delete.html'
    success_url = reverse_lazy('expenses:gasto_list')
