from django.urls import path
from .views import *

urlpatterns = [
    path('home/<str:name>', home, name='homePage'),
    # path('specialities/', listspecialities, name='listSpecialities'),
    path('specialities/', ListSpecialityView.as_view(), name='listSpecialities'),
    path('specialities/create', AddSpecialityView.as_view(), name='AddSpecialityView'),
    path('specialities/<int:id>', detailSpeciality, name='detailSpeciality'),
]
