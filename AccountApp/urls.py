from django.urls import path
from .views import *

urlpatterns = [
    path('home/<str:name>', home, name='homePage'),
    path('bonjour/<str:classe>/', bonjour, name='bonjour'),
    path('medecins/', ListMedecin.as_view(), name='liste_medecins'),
    path('medecins/<int:id>/', DetailMedecin, name='detail_medecin'),
    path('patients/', ListPatient.as_view(), name='liste_patients'),
    # path('specialities/', listspecialities, name='listSpecialities'),
    path('specialities/', ListSpecialityView.as_view(), name='listSpecialities'),
    path('specialities/create', AddSpecialityView.as_view(), name='AddSpecialityView'),
    path('specialities/<int:id>', detailSpeciality, name='detailSpeciality'),
]
