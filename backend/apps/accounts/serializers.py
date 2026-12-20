from collections.abc import Mapping

from django.contrib.auth import get_user_model, password_validation
from rest_framework import serializers

from .services import authenticate_user, normalize_email, register_user


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.CharField(read_only=True)

    class Meta:
        model = get_user_model()
        fields = ('id', 'name', 'email', 'password', 'role')
        read_only_fields = ('id', 'role')

    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            unexpected_fields = set(data.keys()) - {'name', 'email', 'password'}
            if unexpected_fields:
                errors = {
                    field: 'This field is not allowed.'
                    for field in unexpected_fields
                }
                raise serializers.ValidationError(errors)
        return super().to_internal_value(data)

    def validate_email(self, value):
        email = normalize_email(value)
        if get_user_model().objects.filter(email=email).exists():
            raise serializers.ValidationError('A user with this email already exists.')
        return email

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def create(self, validated_data):
        return register_user(
            name=validated_data['name'],
            email=validated_data['email'],
            password=validated_data['password'],
        )


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = normalize_email(attrs['email'])
        user = authenticate_user(email=email, password=attrs['password'])
        if user is None:
            raise serializers.ValidationError(
                {'detail': 'No active account found with the given credentials'}
            )
        attrs['user'] = user
        return attrs


class AuthenticatedUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = get_user_model()
        fields = ('id', 'name', 'email', 'role')
