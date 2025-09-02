from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from decimal import Decimal

# Create your models here.
class Usuario(AbstractUser):
    is_admin_local = models.BooleanField(default=False)
    is_barbero = models.BooleanField(default=False)
    is_cliente = models.BooleanField(default=True)
    local_asignado = models.ForeignKey(
        'Local',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='barberos_asignados'
    )

class Local(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.CharField(max_length=200)
    administradores = models.ManyToManyField('Usuario', related_name='locales_admin')
    # barberos = models.ManyToManyField('Usuario', related_name='locales_barbero', blank=True)

    def __str__(self):
        return self.nombre
    
class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    duracion = models.IntegerField()
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    local = models.ForeignKey('Local', on_delete=models.CASCADE, related_name='servicios')

    def __str__(self):
        return self.nombre
    
class Cita(models.Model):
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('completada', 'Completada'),
    ]

    cliente_nombre = models.CharField(max_length=100)
    cliente_telefono = models.CharField(max_length=20)
    servicios = models.ManyToManyField(Servicio, related_name='citas')
    barbero = models.ForeignKey('Usuario', on_delete=models.CASCADE, related_name='citas_barbero', limit_choices_to={'is_barbero': True})
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default='pendiente')
    local = models.ForeignKey('Local', on_delete=models.CASCADE, related_name='citas')

    # Campos calculados
    duracion_total = models.IntegerField(default=0)  # minutos
    precio_total = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))

    def calcular_totales(self):
        total_duracion = sum(servicio.duracion for servicio in self.servicios.all())
        total_precio = sum(servicio.precio for servicio in self.servicios.all())
        self.duracion_total = total_duracion
        self.precio_total = total_precio

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.calcular_totales()
        super().save(update_fields=['duracion_total', 'precio_total'])

    def __str__(self):
        return f"{self.cliente_nombre} - {self.fecha_hora}"
    
