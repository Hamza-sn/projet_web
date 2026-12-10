from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from AccountApp.models import Doctor
from AccountApp.models import Patient
from django.utils import timezone
from django.core.exceptions import ValidationError
# Create your models here.
class Appointment(models.Model):
    reason = models.TextField()
    prescription = models.FileField(
        blank=True,
        upload_to='prescriptions/',
        validators=[FileExtensionValidator(allowed_extensions=['pdf'])],
    )
    class Status(models.TextChoices):
        PENDING = "PENDING",  "En attente"
        CONFIRMED = "CONFIRMED",  "Confirmé"
        CANCELLED = "CANCELLED",  "Annulé"
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    duration_minutes = models.PositiveIntegerField(default=30)
    created_at= models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    appointment_date = models.DateTimeField()
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)    
    # Patient = models.ForeignKey("AccountApp.Patient", on_delete=models.CASCADE, related_name="appointments")
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name="appointments")
    
    def clean(self):
        super().clean()
        if self.appointment_date is None:
            return
        date_modifiee = self._state.adding or not Appointment.objects.filter(
            pk=self.pk, appointment_date=self.appointment_date
        ).exists()
        if date_modifiee and self.appointment_date <= timezone.now():
            raise ValidationError({"appointment_date": "La date du rdv doit être postérieure à maintenant."})
        
    class Meta:
        ordering=["-appointment_date"]
        constraints=[
            models.UniqueConstraint(
                fields=["doctor", "appointment_date"],
                name="unicite_patient_doctor_date",
                violation_error_message="Ce docteur possède un rendez-vous avec cette date"
            )
        ]
        
    def get_absolute_url(self):
        return reverse('detail_rdv_pk', kwargs={'pk': self.pk})

    def __str__(self):
        date = timezone.localtime(self.appointment_date).strftime("%d/%m/%Y %H:%M")
        return f"{self.patient.get_full_name()} avec Dr {self.doctor.last_name} le {date}"
