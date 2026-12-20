from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.exceptions import APIException, PermissionDenied

from apps.doctors.models import Doctor
from apps.patients.models import Patient

from .models import PatientDoctorMapping


class MappingConflict(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = 'This doctor is already mapped to the patient.'
    default_code = 'conflict'


def _check_patient_owner(patient, user):
    if patient.created_by_id != user.pk:
        raise PermissionDenied('You do not have permission to access this patient.')


def list_mappings_for_user(user):
    return (
        PatientDoctorMapping.objects
        .filter(patient__created_by=user)
        .select_related('patient', 'doctor', 'created_by')
        .order_by('-created_at', '-pk')
    )


def list_patient_mappings_for_user(patient_id, user):
    patient = get_object_or_404(Patient, pk=patient_id)
    _check_patient_owner(patient, user)
    return (
        PatientDoctorMapping.objects
        .filter(patient=patient)
        .select_related('patient', 'doctor', 'created_by')
        .order_by('-created_at', '-pk')
    )


def create_mapping(user, patient_id, doctor_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    _check_patient_owner(patient, user)
    doctor = get_object_or_404(Doctor, pk=doctor_id)

    if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
        raise MappingConflict()

    try:
        with transaction.atomic():
            return PatientDoctorMapping.objects.create(
                patient=patient,
                doctor=doctor,
                created_by=user,
            )
    except IntegrityError:
        if PatientDoctorMapping.objects.filter(patient=patient, doctor=doctor).exists():
            raise MappingConflict() from None
        raise


def delete_mapping_for_user(mapping_id, user):
    mapping = get_object_or_404(
        PatientDoctorMapping.objects.select_related('patient'),
        pk=mapping_id,
    )
    _check_patient_owner(mapping.patient, user)
    mapping.delete()
