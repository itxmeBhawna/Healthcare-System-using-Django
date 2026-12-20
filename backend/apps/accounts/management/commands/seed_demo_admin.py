import os

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError


DEFAULT_EMAIL = 'demo.admin@example.test'
DEFAULT_PASSWORD = 'DemoAdmin123!'
DEFAULT_NAME = 'Demo Administrator'


class Command(BaseCommand):
    help = 'Create or reset the local demo administrator account.'

    def handle(self, *args, **options):
        user_model = get_user_model()
        email = os.getenv('DEMO_ADMIN_EMAIL', DEFAULT_EMAIL).strip()
        password = os.getenv('DEMO_ADMIN_PASSWORD', DEFAULT_PASSWORD)
        name = os.getenv('DEMO_ADMIN_NAME', DEFAULT_NAME).strip()

        if not email or not password or not name:
            raise CommandError('Demo admin name, email, and password must not be empty.')
        if not settings.DEBUG and password == DEFAULT_PASSWORD:
            raise CommandError(
                'Refusing to use the default demo password when DEBUG is False. '
                'Set a unique DEMO_ADMIN_PASSWORD first.'
            )

        email = user_model.objects.normalize_email(email)
        user, created = user_model.objects.get_or_create(
            email=email,
            defaults={
                'name': name,
                'role': user_model.Role.ADMIN,
                'is_active': True,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        user.name = name
        user.role = user_model.Role.ADMIN
        user.is_active = True
        user.is_staff = True
        user.is_superuser = True
        user.set_password(password)
        user.save()

        action = 'Created' if created else 'Updated'
        self.stdout.write(
            self.style.SUCCESS(f'{action} demo admin account: {email}')
        )
