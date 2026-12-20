from datetime import date

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Patient


class PatientAPITests(APITestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user(
            email='owner@example.com',
            password='test-password',
            name='Owner',
        )
        self.other_user = user_model.objects.create_user(
            email='other@example.com',
            password='test-password',
            name='Other',
        )
        self.patient = Patient.objects.create(
            created_by=self.owner,
            full_name='Avery Patient',
            date_of_birth=date(1990, 1, 2),
            gender=Patient.Gender.OTHER,
            phone='555-0101',
        )

    def patient_payload(self, **overrides):
        return {
            'full_name': 'Jordan Example',
            'date_of_birth': '1985-04-03',
            'gender': Patient.Gender.FEMALE,
            'phone': '555-0102',
            **overrides,
        }

    def test_authentication_and_error_response_shape(self):
        response = self.client.get('/api/patients/')

        self.assertEqual(response.status_code, 401)
        self.assertEqual(set(response.data), {'error'})
        self.assertEqual(
            set(response.data['error']),
            {'code', 'message', 'details'},
        )
        self.assertEqual(response.data['error']['code'], 'authentication_required')

    def test_create_and_list_are_scoped_to_authenticated_user(self):
        self.client.force_authenticate(self.owner)
        create_response = self.client.post(
            '/api/patients/',
            self.patient_payload(created_by=self.other_user.pk),
            format='json',
        )

        self.assertEqual(create_response.status_code, 201)
        created_patient = Patient.objects.get(pk=create_response.data['id'])
        self.assertEqual(created_patient.created_by, self.owner)

        other_patient = Patient.objects.create(
            created_by=self.other_user,
            full_name='Other User Patient',
            date_of_birth=date(1992, 5, 6),
            gender=Patient.Gender.MALE,
            phone='555-0103',
        )
        self.client.force_authenticate(self.other_user)
        list_response = self.client.get('/api/patients/')

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(
            [row['id'] for row in list_response.data],
            [other_patient.pk],
        )

    def test_non_owner_get_put_and_delete_return_403(self):
        self.client.force_authenticate(self.other_user)
        detail_url = f'/api/patients/{self.patient.pk}/'

        responses = [
            self.client.get(detail_url),
            self.client.put(detail_url, self.patient_payload(), format='json'),
            self.client.delete(detail_url),
        ]

        for response in responses:
            with self.subTest(status=response.status_code):
                self.assertEqual(response.status_code, 403)
                self.assertEqual(set(response.data), {'error'})

    def test_missing_patient_returns_404_and_owner_can_update_delete(self):
        self.client.force_authenticate(self.owner)
        missing_response = self.client.get('/api/patients/999999/')
        self.assertEqual(missing_response.status_code, 404)
        self.assertEqual(missing_response.data['error']['code'], 'not_found')

        detail_url = f'/api/patients/{self.patient.pk}/'
        update_response = self.client.put(
            detail_url,
            self.patient_payload(full_name='Updated Patient'),
            format='json',
        )
        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(update_response.data['full_name'], 'Updated Patient')

        delete_response = self.client.delete(detail_url)
        self.assertEqual(delete_response.status_code, 204)
        self.assertFalse(Patient.objects.filter(pk=self.patient.pk).exists())

    def test_future_date_of_birth_returns_validation_error(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(
            '/api/patients/',
            self.patient_payload(date_of_birth='2999-01-01'),
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error']['code'], 'validation_error')
        self.assertIn('date_of_birth', response.data['error']['details'])
