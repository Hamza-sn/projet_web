from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from AccountApp.models import Patient

from .forms import AppointmentForm, AppointmentUpdateForm
from .models import Appointment

# Segment d'URL -> valeur de Appointment.Status
STATUS_SLUGS = {
    "en-attente": Appointment.Status.PENDING,
    "confirme": Appointment.Status.CONFIRMED,
    "annule": Appointment.Status.CANCELLED,
}


# ---------- Partie IV : vues fonctions ----------

def rdv_par_status(request, status):
    """Liste des rendez-vous selon le statut (route déclarée avec re_path)."""
    valeur = STATUS_SLUGS.get(status)
    if valeur is None:
        raise Http404("Statut inconnu")
    rdvs = Appointment.objects.filter(status=valeur).select_related("doctor", "patient")
    return render(request, "appointments/rdv_par_status.html", {
        "rdvs": rdvs,
        "status": status,
        "status_label": Appointment.Status(valeur).label,
    })


def DetailRdv(request, patient_id, rdv_id):
    rdv = get_object_or_404(Appointment, pk=rdv_id, patient_id=patient_id)  # 404 si absent ou autre patient
    return render(request, "appointments/detail_rdv.html", {"rdv": rdv})


def MesRdv(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    rdvs = Appointment.objects.filter(patient=patient).select_related("doctor").order_by("appointment_date")
    return render(request, "appointments/mes_rdv.html", {"patient": patient, "rdvs": rdvs})


# ---------- Partie V : vues génériques ----------

class UpdateRdv(UpdateView):
    """Modification (date + motif) possible tant que le rendez-vous est « En attente »."""
    model = Appointment
    form_class = AppointmentUpdateForm
    template_name = "appointments/rdv_form.html"

    def get_queryset(self):
        return Appointment.objects.filter(
            status=Appointment.Status.PENDING,
            patient_id=self.kwargs["patient_id"],
        )

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.kwargs["patient_id"]])


@require_POST
def AnnulerRdv(request, patient_id, pk):
    rdv = get_object_or_404(Appointment, pk=pk, patient_id=patient_id)
    rdv.status = Appointment.Status.CANCELLED
    rdv.save(update_fields=["status", "updated_at"])  # save() ne lance pas clean() : un rdv passé reste annulable
    return redirect("mes_rdv", patient_id=patient_id)


class DeleteRdv(DeleteView):
    model = Appointment
    template_name = "appointments/rdv_confirm_delete.html"
    success_url = reverse_lazy("liste_patients")

    def get_queryset(self):
        return Appointment.objects.filter(patient_id=self.kwargs["patient_id"])


class ListRdv(ListView):
    model = Appointment
    template_name = "appointments/liste_rdv.html"
    context_object_name = "rdvs"

    def get_queryset(self):
        return Appointment.objects.select_related("doctor", "patient")


class DetailRdvView(DetailView):
    model = Appointment
    template_name = "appointments/detail_rdv.html"
    context_object_name = "rdv"


class PrendreRdv(CreateView):
    model = Appointment
    form_class = AppointmentForm
    template_name = "appointments/rdv_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.patient = get_object_or_404(Patient, pk=kwargs["patient_id"])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.patient = self.patient
        form.instance.status = Appointment.Status.PENDING
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["patient"] = self.patient
        return ctx

    def get_success_url(self):
        return reverse("mes_rdv", args=[self.patient.pk])
