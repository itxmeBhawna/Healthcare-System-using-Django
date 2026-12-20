import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from rest_framework.test import APITestCase

from .management.commands.seed_demo_admin import DEFAULT_PASSWORD


class AccountRoleAPITests(APITestCase):
    def test_registration_rejects_role_and_other_extra_fields(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'name': 'New Member',
                'email': 'new-member@example.test',
                'password': 'N7$wQ4!pL9#v',
                'role': 'admin',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error']['code'], 'validation_error')
        self.assertIn('role', response.data['error']['details'])
        self.assertFalse(
            get_user_model().objects.filter(email='new-member@example.test').exists(),
        )

    def test_registration_assigns_user_role_and_returns_it(self):
        response = self.client.post(
            '/api/auth/register/',
            {
                'name': 'New Member',
                'email': 'new-member@example.test',
                'password': 'N7$wQ4!pL9#v',
            },
            format='json',
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data['role'], get_user_model().Role.USER)
        user = get_user_model().objects.get(email='new-member@example.test')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_login_returns_role_with_user_details(self):
        user = get_user_model().objects.create_user(
            email='login-user@example.test',
            password='test-password',
            name='Login User',
        )

        response = self.client.post(
            '/api/auth/login/',
            {'email': user.email, 'password': 'test-password'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.data['user'],
            {
                'id': user.pk,
                'name': user.name,
                'email': user.email,
                'role': get_user_model().Role.USER,
            },
        )

    def test_admin_role_and_superuser_creation_sync_django_flags(self):
        user_model = get_user_model()
        user = user_model.objects.create_user(
            email='role-admin@example.test',
            password='test-password',
            name='Role Admin',
            role=user_model.Role.ADMIN,
        )
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

        user.role = user_model.Role.USER
        user.save()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

        superuser = user_model.objects.create_superuser(
            email='superuser@example.test',
            password='test-password',
            name='Superuser',
        )
        self.assertEqual(superuser.role, user_model.Role.ADMIN)
        self.assertTrue(superuser.is_staff)
        self.assertTrue(superuser.is_superuser)


class SeedDemoAdminCommandTests(TestCase):
    @override_settings(DEBUG=True)
    def test_seed_command_is_idempotent_and_resets_configured_demo_account(self):
        settings = {
            'DEMO_ADMIN_EMAIL': 'demo.admin@example.test',
            'DEMO_ADMIN_PASSWORD': 'ConfiguredDemo-92!',
            'DEMO_ADMIN_NAME': 'Demo Administrator',
        }
        with patch.dict(os.environ, settings):
            call_command('seed_demo_admin')
            first = get_user_model().objects.get(email=settings['DEMO_ADMIN_EMAIL'])
            call_command('seed_demo_admin')

        second = get_user_model().objects.get(email=settings['DEMO_ADMIN_EMAIL'])
        self.assertEqual(first.pk, second.pk)
        self.assertEqual(get_user_model().objects.filter(email=second.email).count(), 1)
        self.assertTrue(second.check_password(settings['DEMO_ADMIN_PASSWORD']))
        self.assertEqual(second.role, get_user_model().Role.ADMIN)
        self.assertTrue(second.is_staff)
        self.assertTrue(second.is_superuser)

    @override_settings(DEBUG=False)
    def test_default_demo_password_is_rejected_when_debug_is_false(self):
        settings = {
            'DEMO_ADMIN_EMAIL': 'demo.admin@example.test',
            'DEMO_ADMIN_PASSWORD': DEFAULT_PASSWORD,
            'DEMO_ADMIN_NAME': 'Demo Administrator',
        }
        with patch.dict(os.environ, settings):
            with self.assertRaises(CommandError):
                call_command('seed_demo_admin')

        self.assertFalse(
            get_user_model().objects.filter(email='demo.admin@example.test').exists(),
        )
