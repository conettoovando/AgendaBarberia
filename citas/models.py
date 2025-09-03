from django.db import models
from decimal import Decimal
from servicios.models import Servicio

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
    barbero = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE, related_name='citas_barbero', limit_choices_to={'is_barbero': True})
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=10, choices=ESTADOS, default='pendiente')
    local = models.ForeignKey('locales.Local', on_delete=models.CASCADE, related_name='citas')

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