from django.http import HttpResponse
from django.shortcuts import render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView

from .models import Speciality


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
