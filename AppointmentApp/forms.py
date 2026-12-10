from django import forms

from .models import Appointment

DATETIME_FORMAT = "%Y-%m-%dT%H:%M"


def _datetime_widget():
    return forms.DateTimeInput(attrs={"type": "datetime-local"}, format=DATETIME_FORMAT)


class AppointmentForm(forms.ModelForm):
    """Formulaire de prise de rendez-vous : le patient vient de l'URL, le statut est PENDING par défaut."""

    class Meta:
        model = Appointment
        fields = ["doctor", "appointment_date", "reason"]
        widgets = {"appointment_date": _datetime_widget()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["appointment_date"].input_formats = [DATETIME_FORMAT, "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"]


class AppointmentUpdateForm(AppointmentForm):
    """Modification par le patient : uniquement la date et le motif (pas le statut)."""

    class Meta(AppointmentForm.Meta):
        fields = ["appointment_date", "reason"]
