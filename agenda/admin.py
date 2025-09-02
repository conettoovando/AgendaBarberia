from django.contrib import admin
from .models import Usuario, Local, Servicio, Cita

# Register your models here.
admin.site.site_header = "Administración de la Barbería"
admin.site.index_title = "Panel de Administración"
admin.site.site_title = "Barbería Admin"
admin.site.register(Usuario)
admin.site.register(Local)
admin.site.register(Servicio)
admin.site.register(Cita)
