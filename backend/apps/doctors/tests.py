from django.contrib.auth import get_user_model
from django.test import override_settings
from rest_framework.test import APITestCase

from .models import Doctor


class DoctorAPITests(APITestCase):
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
        self.doctor = Doctor.objects.create(
            name='Dr. Sam Example',
            specialization='Cardiology',
            license_number='LIC-001',
            phone='555-0201',
            email='sam@example.com',
            created_by=self.owner,
        )

    def doctor_payload(self, **overrides):
        return {
            'name': 'Dr. Alex Example',
            'specialization': 'Neurology',
            'license_number': 'LIC-002',
            'phone': '555-0202',
            **overrides,
        }

    def test_authenticated_users_can_list_and_retrieve_doctors(self):
        self.client.force_authenticate(self.other_user)

        list_response = self.client.get('/api/doctors/')
        detail_response = self.client.get(f'/api/doctors/{self.doctor.pk}/')

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual([row['id'] for row in list_response.data], [self.doctor.pk])
        self.assertEqual(detail_response.status_code, 200)
        self.assertEqual(detail_response.data['name'], self.doctor.name)

    def test_non_creator_cannot_update_or_delete_doctor(self):
        self.client.force_authenticate(self.other_user)
        detail_url = f'/api/doctors/{self.doctor.pk}/'

        update_response = self.client.put(
            detail_url,
            self.doctor_payload(),
            format='json',
        )
        delete_response = self.client.delete(detail_url)

        self.assertEqual(update_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)
        self.assertEqual(update_response.data['error']['code'], 'permission_denied')
        self.assertTrue(Doctor.objects.filter(pk=self.doctor.pk).exists())

    def test_create_assigns_creator_and_duplicate_license_is_a_400(self):
        self.client.force_authenticate(self.owner)
        create_response = self.client.post(
            '/api/doctors/',
            self.doctor_payload(email=''),
            format='json',
        )

        self.assertEqual(create_response.status_code, 201)
        created_doctor = Doctor.objects.get(pk=create_response.data['id'])
        self.assertEqual(created_doctor.created_by, self.owner)
        self.assertEqual(created_doctor.email, '')

        duplicate_response = self.client.post(
            '/api/doctors/',
            self.doctor_payload(license_number=self.doctor.license_number),
            format='json',
        )

        self.assertEqual(duplicate_response.status_code, 400)
        self.assertEqual(duplicate_response.data['error']['code'], 'validation_error')
        self.assertIn('license_number', duplicate_response.data['error']['details'])

    def test_staff_can_manage_unowned_doctor_but_not_another_users_doctor(self):
        unowned_doctor = Doctor.objects.create(
            name='Dr. Unowned Example',
            specialization='Dermatology',
            license_number='LIC-003',
            phone='555-0203',
        )
        staff_user = get_user_model().objects.create_user(
            email='staff@example.com',
            password='test-password',
            name='Staff',
            is_staff=True,
        )
        self.client.force_authenticate(staff_user)

        update_response = self.client.put(
            f'/api/doctors/{unowned_doctor.pk}/',
            self.doctor_payload(license_number='LIC-004'),
            format='json',
        )
        other_owner_response = self.client.delete(f'/api/doctors/{self.doctor.pk}/')

        self.assertEqual(update_response.status_code, 200)
        self.assertEqual(other_owner_response.status_code, 403)

    def test_missing_doctor_returns_404(self):
        self.client.force_authenticate(self.owner)

        response = self.client.get('/api/doctors/999999/')

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.data['error']['code'], 'not_found')

    @override_settings(RBAC_STRICT_DOCTORS=False)
    def test_owner_can_manage_doctor_when_strict_rbac_is_disabled(self):
        self.client.force_authenticate(self.owner)

        response = self.client.put(
            f'/api/doctors/{self.doctor.pk}/',
            self.doctor_payload(name='Updated by regular owner'),
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['name'], 'Updated by regular owner')

    @override_settings(RBAC_STRICT_DOCTORS=True)
    def test_strict_rbac_requires_admin_for_doctor_writes(self):
        self.client.force_authenticate(self.owner)
        detail_url = f'/api/doctors/{self.doctor.pk}/'

        denied_update = self.client.put(
            detail_url,
            self.doctor_payload(),
            format='json',
        )
        denied_create = self.client.post(
            '/api/doctors/',
            self.doctor_payload(license_number='LIC-STRICT'),
            format='json',
        )
        self.assertEqual(denied_update.status_code, 403)
        self.assertEqual(denied_create.status_code, 403)

        admin = get_user_model().objects.create_superuser(
            email='strict-admin@example.com',
            password='test-password',
            name='Strict Admin',
        )
        self.client.force_authenticate(admin)
        allowed_update = self.client.put(
            detail_url,
            self.doctor_payload(name='Updated by admin'),
            format='json',
        )
        allowed_delete = self.client.delete(detail_url)

        self.assertEqual(allowed_update.status_code, 200)
        self.assertEqual(allowed_delete.status_code, 204)
