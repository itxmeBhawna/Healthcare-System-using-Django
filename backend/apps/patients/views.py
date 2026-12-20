from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView

from . import services
from .serializers import PatientSerializer


class PatientListCreateView(ListCreateAPIView):
    serializer_class = PatientSerializer

    def get_queryset(self):
        return services.list_patients(self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PatientDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = PatientSerializer

    def get_object(self):
        return services.get_patient_for_user(self.kwargs['pk'], self.request.user)

    def perform_destroy(self, instance):
        services.delete_patient(instance)
