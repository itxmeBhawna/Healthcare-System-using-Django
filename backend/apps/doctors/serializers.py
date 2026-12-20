from rest_framework import serializers

from . import services
from .models import Doctor


class DoctorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Doctor
        fields = (
            'id',
            'name',
            'specialization',
            'license_number',
            'phone',
            'email',
            'created_by',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_by', 'created_at', 'updated_at')

    def create(self, validated_data):
        return services.create_doctor(**validated_data)

    def update(self, instance, validated_data):
        return services.update_doctor(
            instance,
            validated_data,
            self.context['request'].user,
        )
