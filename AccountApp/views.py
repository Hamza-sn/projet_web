from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView

from .models import Speciality, Doctor, Patient
from AppointmentApp.models import Appointment


def home(req, name):
    return HttpResponse(f"Hello, {name}!")


def listspecialities(req):
    liste = Speciality.objects.all()
    return render(req, "accounts/index.html", {"specialities": liste})


class ListSpecialityView(ListView):
    model = Speciality
    template_name = "accounts/index.html"
    context_object_name = "specialities"


class AddSpecialityView(CreateView):
    model = Speciality
    template_name = "accounts/form.html"
    fields = ["name"]
    success_url = reverse_lazy("listSpecialities")


def detailSpeciality(req, id):
    spec = get_object_or_404(Speciality, pk=id)
    doctors = spec.doctors.all()
    return render(req, "accounts/detailSpeciality.html", {"spec": spec, "doctors": doctors})


def bonjour(req, classe):
    return HttpResponse(f"Bonjour {classe}")


def list_medecin(req):
    medecins = Doctor.objects.all().order_by("username")
    return render(req, "accounts/medecins.html", {"medecins": medecins})


class ListMedecin(ListView):
    model = Doctor
    template_name = "accounts/medecins.html"
    context_object_name = "medecins"
    ordering = ["username"]


def DetailMedecin(req, id):
    medecin = get_object_or_404(Doctor, pk=id)
    rdvs = Appointment.objects.filter(doctor=medecin).select_related("patient")
    return render(req, "accounts/detailMedecin.html", {
        "medecin": medecin,
        "specialites": medecin.specialites.all(),
        "rdvs": rdvs,
    })


class ListPatient(ListView):
    model = Patient
    template_name = "accounts/patients.html"
    context_object_name = "patients"
    ordering = ["last_name"]
