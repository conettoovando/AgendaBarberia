from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    ROL_CHOICES = (
        ('admin', 'Administrador'),
        ('barbero', 'Barbero'),
        ('cliente', 'Cliente'),
    )

    is_admin_local = models.BooleanField(default=False)
    is_barbero = models.BooleanField(default=False)
    is_cliente = models.BooleanField(default=True)
    local_asignado = models.ForeignKey(
        'locales.Local',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='barberos_asignados'
    )
    servicios = models.ManyToManyField(
        'servicios.Servicio',
        blank=True,
        related_name='barberos'
    )

    REQUIRED_FIELDS = ['Username']  # no "Username", debe ser lowercase

