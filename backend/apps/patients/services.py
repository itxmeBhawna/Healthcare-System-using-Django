from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied

from .models import Patient


def list_patients(user):
    return Patient.objects.filter(created_by=user).order_by('-created_at', '-pk')


def get_patient_for_user(pk, user):
    patient = get_object_or_404(Patient, pk=pk)
    if patient.created_by_id != user.pk:
        raise PermissionDenied('You do not have permission to access this patient.')
    return patient


def create_patient(**validated_data):
    return Patient.objects.create(**validated_data)


def update_patient(patient, validated_data):
    for field, value in validated_data.items():
        setattr(patient, field, value)
    patient.save()
    return patient


def delete_patient(patient):
    patient.delete()
