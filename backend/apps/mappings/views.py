from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from . import services
from .serializers import PatientDoctorMappingSerializer


class MappingListCreateView(generics.ListCreateAPIView):
    serializer_class = PatientDoctorMappingSerializer

    def get_queryset(self):
        return services.list_mappings_for_user(self.request.user)


class PatientMappingsView(APIView):
    def get(self, request, identifier):
        mappings = services.list_patient_mappings_for_user(
            identifier,
            request.user,
        )
        serializer = PatientDoctorMappingSerializer(mappings, many=True)
        return Response(serializer.data)

    def delete(self, request, identifier):
        services.delete_mapping_for_user(identifier, request.user)
        return Response(status=status.HTTP_204_NO_CONTENT)
