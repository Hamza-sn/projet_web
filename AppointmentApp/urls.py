from django.urls import path, re_path

from .views import (
    AnnulerRdv, DeleteRdv, DetailRdv, DetailRdvView, ListRdv,
    MesRdv, PrendreRdv, UpdateRdv, rdv_par_status,
)

urlpatterns = [
    # Liste selon le statut : seules 3 valeurs acceptées, tout le reste -> 404
    re_path(r"^rendez-vous/(?P<status>en-attente|confirme|annule)/$", rdv_par_status, name="rdv_par_status"),

    # CRUD AppointmentApp
    path("liste/", ListRdv.as_view(), name="liste_rdv"),
    path("detail/<int:pk>/", DetailRdvView.as_view(), name="detail_rdv_pk"),

    # Espace patient (patient_id dans l'URL)
    path("<int:patient_id>/", MesRdv, name="mes_rdv"),
    path("<int:patient_id>/nouveau/", PrendreRdv.as_view(), name="prendre_rdv"),
    path("<int:patient_id>/<int:rdv_id>/", DetailRdv, name="detail_rdv"),
    path("<int:patient_id>/<int:pk>/modifier/", UpdateRdv.as_view(), name="update_rdv"),
    path("<int:patient_id>/<int:pk>/annuler/", AnnulerRdv, name="annuler_rdv"),
    path("<int:patient_id>/<int:pk>/supprimer/", DeleteRdv.as_view(), name="delete_rdv"),
]
