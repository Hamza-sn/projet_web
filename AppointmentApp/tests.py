from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from AccountApp.models import Doctor, Patient, Speciality

from .models import Appointment


class FrontOfficeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.spec = Speciality.objects.create(name="Cardiologie")
        cls.doctor = Doctor.objects.create(
            username="dr_a", first_name="Ali", last_name="Ben", license_number="123456", phone="12345678"
        )
        cls.doctor.specialites.add(cls.spec)
        cls.patient = Patient.objects.create(
            username="p1", first_name="Sara", last_name="Trabelsi",
            national_id="01234567", phone="22334455", birth_date="1990-01-01",
        )
        cls.other = Patient.objects.create(
            username="p2", first_name="Omar", last_name="Gharbi",
            national_id="76543210", phone="55443322", birth_date="1985-05-05",
        )
        cls.when = (timezone.now() + timedelta(days=3)).replace(second=0, microsecond=0)
        cls.rdv = Appointment.objects.create(
            doctor=cls.doctor, patient=cls.patient, appointment_date=cls.when, reason="Bilan"
        )

    # --- IV : vues fonctions / routage ---
    def test_bonjour(self):
        self.assertContains(self.client.get(reverse("bonjour", args=["3A27"])), "Bonjour 3A27")

    def test_list_and_detail_medecin(self):
        self.assertContains(self.client.get(reverse("liste_medecins")), "Cardiologie")
        self.assertContains(self.client.get(reverse("detail_medecin", args=[self.doctor.pk])), "Sara")
        self.assertEqual(self.client.get(reverse("detail_medecin", args=[9999])).status_code, 404)

    def test_status_regex_route(self):
        self.assertEqual(self.client.get("/rdv/rendez-vous/en-attente/").status_code, 200)
        self.assertEqual(self.client.get("/rdv/rendez-vous/confirme/").status_code, 200)
        for bad in ("inconnu/", "Confirme/", "confirmetruc/", "confirme/extra/"):
            self.assertEqual(self.client.get(f"/rdv/rendez-vous/{bad}").status_code, 404, bad)
        self.assertContains(self.client.get("/rdv/rendez-vous/en-attente/"), "Sara")

    def test_detail_rdv_ownership(self):
        ok = self.client.get(reverse("detail_rdv", args=[self.patient.pk, self.rdv.pk]))
        self.assertContains(ok, "Aucune ordonnance")
        ko = self.client.get(reverse("detail_rdv", args=[self.other.pk, self.rdv.pk]))
        self.assertEqual(ko.status_code, 404)

    # --- V : vues génériques ---
    def test_mes_rdv_and_patients_list(self):
        self.assertContains(self.client.get(reverse("liste_patients")), reverse("mes_rdv", args=[self.patient.pk]))
        resp = self.client.get(reverse("mes_rdv", args=[self.patient.pk]))
        self.assertContains(resp, "En attente")
        self.assertEqual(self.client.get(reverse("mes_rdv", args=[9999])).status_code, 404)

    def test_prendre_rdv(self):
        url = reverse("prendre_rdv", args=[self.patient.pk])
        when = (timezone.localtime() + timedelta(days=5)).strftime("%Y-%m-%dT%H:%M")
        resp = self.client.post(url, {"doctor": self.doctor.pk, "appointment_date": when, "reason": "Contrôle"})
        self.assertRedirects(resp, reverse("mes_rdv", args=[self.patient.pk]))
        new = Appointment.objects.get(reason="Contrôle")
        self.assertEqual(new.patient, self.patient)
        self.assertEqual(new.status, Appointment.Status.PENDING)

    def test_prendre_rdv_rejects_past_and_double_booking(self):
        url = reverse("prendre_rdv", args=[self.patient.pk])
        past = (timezone.localtime() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(url, {"doctor": self.doctor.pk, "appointment_date": past, "reason": "x"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)
        same = timezone.localtime(self.when).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(url, {"doctor": self.doctor.pk, "appointment_date": same, "reason": "x"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Appointment.objects.count(), 1)

    def test_update_only_when_pending(self):
        url = reverse("update_rdv", args=[self.patient.pk, self.rdv.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        new_when = (timezone.localtime() + timedelta(days=9)).strftime("%Y-%m-%dT%H:%M")
        r = self.client.post(url, {"appointment_date": new_when, "reason": "Modifié", "status": "CONFIRMED"})
        self.assertRedirects(r, reverse("mes_rdv", args=[self.patient.pk]))
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.reason, "Modifié")
        self.assertEqual(self.rdv.status, Appointment.Status.PENDING)  # statut non modifiable
        Appointment.objects.filter(pk=self.rdv.pk).update(status=Appointment.Status.CONFIRMED)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_cancel_post_only_and_disabled_button(self):
        url = reverse("annuler_rdv", args=[self.patient.pk, self.rdv.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.rdv.refresh_from_db()
        self.assertEqual(self.rdv.status, Appointment.Status.CANCELLED)
        self.assertContains(self.client.get(reverse("mes_rdv", args=[self.patient.pk])), "disabled")

    def test_delete_confirmation_and_redirect(self):
        url = reverse("delete_rdv", args=[self.patient.pk, self.rdv.pk])
        self.assertContains(self.client.get(url), "Oui, supprimer")
        self.assertRedirects(self.client.post(url), reverse("liste_patients"))
        self.assertFalse(Appointment.objects.filter(pk=self.rdv.pk).exists())

    def test_generic_list_and_detail(self):
        self.assertContains(self.client.get(reverse("liste_rdv")), "Sara Trabelsi")
        self.assertContains(self.client.get(reverse("detail_rdv_pk", args=[self.rdv.pk])), "Bilan")
        self.assertEqual(self.rdv.get_absolute_url(), f"/rdv/detail/{self.rdv.pk}/")


class ModelRuleTests(TestCase):
    def test_past_appointment_stays_editable(self):
        doctor = Doctor.objects.create(username="d", license_number="654321", phone="11112222")
        patient = Patient.objects.create(username="p", national_id="11112222", phone="11112222", birth_date="2000-01-01")
        past = timezone.now() - timedelta(days=2)
        rdv = Appointment(doctor=doctor, patient=patient, appointment_date=past, reason="r")
        with self.assertRaises(Exception):
            rdv.full_clean()  # création dans le passé refusée
        Appointment.objects.bulk_create([rdv])
        rdv.refresh_from_db()
        rdv.status = Appointment.Status.CONFIRMED
        rdv.full_clean()  # date inchangée -> modifiable
