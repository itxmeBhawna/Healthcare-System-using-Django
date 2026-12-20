from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    def normalize_email(self, email):
        email = (email or '').strip().lower()
        if not email:
            raise ValueError('Email is required')
        return super().normalize_email(email)

    def create_user(self, email, password=None, **extra_fields):
        email = self.normalize_email(email)
        if 'role' not in extra_fields:
            has_admin_flags = extra_fields.get('is_staff', False) or extra_fields.get(
                'is_superuser',
                False,
            )
            extra_fields['role'] = (
                self.model.Role.ADMIN if has_admin_flags else self.model.Role.USER
            )
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role', self.model.Role.ADMIN)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superusers must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superusers must have is_superuser=True.')
        if extra_fields.get('role') != self.model.Role.ADMIN:
            raise ValueError('Superusers must have role=admin.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        USER = 'user', 'User'
        ADMIN = 'admin', 'Admin'

    name = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=5,
        choices=Role.choices,
        default=Role.USER,
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    def save(self, *args, **kwargs):
        if self.role == self.Role.ADMIN:
            self.is_staff = True
            self.is_superuser = True
        elif self.role == self.Role.USER:
            self.is_staff = False
            self.is_superuser = False
        else:
            raise ValueError(f'Unsupported user role: {self.role}')

        update_fields = kwargs.get('update_fields')
        if update_fields is not None:
            kwargs['update_fields'] = set(update_fields) | {
                'role',
                'is_staff',
                'is_superuser',
            }
        super().save(*args, **kwargs)

    def __str__(self):
        return self.email
