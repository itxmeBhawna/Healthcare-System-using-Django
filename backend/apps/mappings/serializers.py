from rest_framework import serializers

from apps.doctors.serializers import DoctorSerializer

from . import services
from .models import PatientDoctorMapping


class PatientDoctorMappingSerializer(serializers.ModelSerializer):
    patient_id = serializers.IntegerField(write_only=True)
    doctor_id = serializers.IntegerField(write_only=True)
    patient = serializers.PrimaryKeyRelatedField(read_only=True)
    doctor = DoctorSerializer(read_only=True)

    class Meta:
        model = PatientDoctorMapping
        fields = (
            'id',
            'patient',
            'patient_id',
            'doctor',
            'doctor_id',
            'created_by',
            'created_at',
        )
        read_only_fields = ('id', 'patient', 'doctor', 'created_by', 'created_at')

    def create(self, validated_data):
        return services.create_mapping(
            user=self.context['request'].user,
            **validated_data,
        )
