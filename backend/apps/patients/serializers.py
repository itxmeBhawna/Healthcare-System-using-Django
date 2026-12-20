from rest_framework import serializers
from django.utils import timezone

from . import services
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Patient
        fields = (
            'id',
            'created_by',
            'full_name',
            'date_of_birth',
            'gender',
            'phone',
            'address',
            'medical_notes',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')

    def validate_date_of_birth(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError('Date of birth cannot be in the future.')
        return value

    def create(self, validated_data):
        return services.create_patient(**validated_data)

    def update(self, instance, validated_data):
        return services.update_patient(instance, validated_data)
