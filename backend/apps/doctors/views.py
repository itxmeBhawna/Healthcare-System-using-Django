from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView

from . import services
from .serializers import DoctorSerializer


class DoctorListCreateView(ListCreateAPIView):
    serializer_class = DoctorSerializer

    def get_queryset(self):
        return services.list_doctors()

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class DoctorDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = DoctorSerializer

    def get_object(self):
        return services.get_doctor(self.kwargs['pk'])

    def perform_destroy(self, instance):
        services.delete_doctor(instance, self.request.user)
