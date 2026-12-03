from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Doctor, Patient, Speciality
from AppointmentApp.admin import AppointmentInline


@admin.register(User)

class CustomUserAdmin(UserAdmin):
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Informations personnelles", {
            "classes": ("wide",),
            "fields": ("first_name", "last_name", "email"),
        }),
    )


@admin.register(Speciality)
class SpecialityAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "license_number", "phone")
    list_filter = ("specialites",)
    search_fields = ("license_number", "last_name", "first_name")
    ordering = ("last_name",)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Médecin", {"fields": ("license_number", "phone", "specialites")}),
    )


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("last_name", "first_name", "national_id", "phone", "birth_date")
    search_fields = ("last_name", "first_name", "national_id")
    ordering = ("last_name",)
    fieldsets = (
        ("Compte", {"fields": ("username", "first_name", "last_name", "email")}),
        ("Patient", {"fields": ("national_id", "phone", "birth_date")}),
    )
    inlines = [AppointmentInline]
