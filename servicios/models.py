from django.db import models

class Servicio(models.Model):
    nombre = models.CharField(max_length=100)
    duracion = models.IntegerField()
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    local = models.ForeignKey('locales.Local', on_delete=models.CASCADE, related_name='servicios')

    def __str__(self):
        return self.nombre