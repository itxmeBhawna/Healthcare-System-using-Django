from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from apps.doctors.models import Doctor
from apps.patients.models import Patient

from .models import PatientDoctorMapping


class PatientDoctorMappingAPITests(APITestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            email='mapping-owner@example.com',
            password='test-password',
            name='Mapping Owner',
        )
        self.other_user = user_model.objects.create_user(
            email='mapping-other@example.com',
            password='test-password',
            name='Other User',
        )
        self.patient = Patient.objects.create(
            created_by=self.owner,
            full_name='Mapped Patient',
            date_of_birth='1990-01-02',
            gender=Patient.Gender.OTHER,
            phone='555-0301',
        )
        self.other_patient = Patient.objects.create(
            created_by=self.other_user,
            full_name='Other Patient',
            date_of_birth='1991-02-03',
            gender=Patient.Gender.FEMALE,
            phone='555-0302',
        )
        self.doctor = Doctor.objects.create(
            name='Dr. Mapping Example',
            specialization='Cardiology',
            license_number='MAP-LIC-001',
            phone='555-0303',
            created_by=self.other_user,
        )
        self.mapping = PatientDoctorMapping.objects.create(
            patient=self.patient,
            doctor=self.doctor,
            created_by=self.owner,
        )

    def mapping_payload(self, **overrides):
        return {
            'patient_id': self.patient.pk,
            'doctor_id': self.doctor.pk,
            **overrides,
        }

    def assert_error_envelope(self, response, code):
        self.assertEqual(set(response.data), {'error'})
        self.assertEqual(
            set(response.data['error']),
            {'code', 'message', 'details'},
        )
        self.assertEqual(response.data['error']['code'], code)

    def test_unauthenticated_requests_return_401(self):
        response = self.client.get('/api/mappings/')

        self.assertEqual(response.status_code, 401)
        self.assert_error_envelope(response, 'authentication_required')

    def test_create_and_list_are_scoped_to_patient_owner(self):
        self.client.force_authenticate(self.owner)
        new_doctor = Doctor.objects.create(
            name='Dr. New Example',
            specialization='Neurology',
            license_number='MAP-LIC-002',
            phone='555-0304',
        )
        create_response = self.client.post(
            '/api/mappings/',
            self.mapping_payload(doctor_id=new_doctor.pk),
            format='json',
        )

        self.assertEqual(create_response.status_code, 201)
        created_mapping = PatientDoctorMapping.objects.get(
            pk=create_response.data['id'],
        )
        self.assertEqual(created_mapping.created_by, self.owner)
        self.assertEqual(create_response.data['doctor']['id'], new_doctor.pk)

        PatientDoctorMapping.objects.create(
            patient=self.other_patient,
            doctor=new_doctor,
            created_by=self.other_user,
        )
        list_response = self.client.get('/api/mappings/')

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(
            {row['id'] for row in list_response.data},
            {self.mapping.pk, created_mapping.pk},
        )

    def test_create_validates_ids_ownership_and_duplicate_pair(self):
        self.client.force_authenticate(self.owner)

        missing_patient = self.client.post(
            '/api/mappings/',
            self.mapping_payload(patient_id=999999),
            format='json',
        )
        self.assertEqual(missing_patient.status_code, 404)
        self.assert_error_envelope(missing_patient, 'not_found')

        non_owner = self.client.post(
            '/api/mappings/',
            self.mapping_payload(patient_id=self.other_patient.pk),
            format='json',
        )
        self.assertEqual(non_owner.status_code, 403)
        self.assert_error_envelope(non_owner, 'permission_denied')

        missing_doctor = self.client.post(
            '/api/mappings/',
            self.mapping_payload(doctor_id=999999),
            format='json',
        )
        self.assertEqual(missing_doctor.status_code, 404)
        self.assert_error_envelope(missing_doctor, 'not_found')

        duplicate = self.client.post(
            '/api/mappings/',
            self.mapping_payload(),
            format='json',
        )
        self.assertEqual(duplicate.status_code, 409)
        self.assert_error_envelope(duplicate, 'conflict')

        invalid = self.client.post(
            '/api/mappings/',
            {'patient_id': 'not-an-id', 'doctor_id': self.doctor.pk},
            format='json',
        )
        self.assertEqual(invalid.status_code, 400)
        self.assert_error_envelope(invalid, 'validation_error')

    def test_patient_mapping_list_requires_existing_owned_patient(self):
        self.client.force_authenticate(self.owner)

        own_patient_response = self.client.get(
            f'/api/mappings/{self.patient.pk}/',
        )
        self.assertEqual(own_patient_response.status_code, 200)
        self.assertEqual(
            [row['doctor']['id'] for row in own_patient_response.data],
            [self.doctor.pk],
        )

        other_patient_response = self.client.get(
            f'/api/mappings/{self.other_patient.pk}/',
        )
        self.assertEqual(other_patient_response.status_code, 403)
        self.assert_error_envelope(other_patient_response, 'permission_denied')

        missing_patient_response = self.client.get('/api/mappings/999999/')
        self.assertEqual(missing_patient_response.status_code, 404)
        self.assert_error_envelope(missing_patient_response, 'not_found')

    def test_delete_requires_mapping_and_patient_ownership(self):
        self.client.force_authenticate(self.other_user)
        denied_response = self.client.delete(
            f'/api/mappings/{self.mapping.pk}/',
        )
        self.assertEqual(denied_response.status_code, 403)
        self.assertTrue(
            PatientDoctorMapping.objects.filter(pk=self.mapping.pk).exists(),
        )

        self.client.force_authenticate(self.owner)
        delete_response = self.client.delete(
            f'/api/mappings/{self.mapping.pk}/',
        )
        self.assertEqual(delete_response.status_code, 204)
        self.assertFalse(
            PatientDoctorMapping.objects.filter(pk=self.mapping.pk).exists(),
        )

        missing_mapping_response = self.client.delete('/api/mappings/999999/')
        self.assertEqual(missing_mapping_response.status_code, 404)
        self.assert_error_envelope(missing_mapping_response, 'not_found')
