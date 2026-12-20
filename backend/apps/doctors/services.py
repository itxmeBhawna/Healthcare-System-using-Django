from django.shortcuts import get_object_or_404
from rest_framework.exceptions import PermissionDenied

from .models import Doctor


def list_doctors():
    return Doctor.objects.all().order_by('name', 'pk')


def get_doctor(pk):
    return get_object_or_404(Doctor, pk=pk)


def _check_can_manage(doctor, user):
    is_creator = doctor.created_by_id == user.pk
    is_staff_for_unowned_record = doctor.created_by_id is None and user.is_staff
    if not (is_creator or is_staff_for_unowned_record):
        raise PermissionDenied('You do not have permission to modify this doctor.')


def create_doctor(**validated_data):
    return Doctor.objects.create(**validated_data)


def update_doctor(doctor, validated_data, user):
    _check_can_manage(doctor, user)
    for field, value in validated_data.items():
        setattr(doctor, field, value)
    doctor.save()
    return doctor


def delete_doctor(doctor, user):
    _check_can_manage(doctor, user)
    doctor.delete()
