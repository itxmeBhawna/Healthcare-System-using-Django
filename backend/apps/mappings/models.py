from django.conf import settings
from django.db import models


class PatientDoctorMapping(models.Model):
    patient = models.ForeignKey(
        'patients.Patient',
        related_name='doctor_mappings',
        on_delete=models.CASCADE,
    )
    doctor = models.ForeignKey(
        'doctors.Doctor',
        related_name='patient_mappings',
        on_delete=models.CASCADE,
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name='patient_doctor_mappings',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('patient', 'doctor'),
                name='unique_patient_doctor_mapping',
            ),
        ]

    def __str__(self):
        return f'{self.patient_id} - {self.doctor_id}'
