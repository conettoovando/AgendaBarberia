from rest_framework import viewsets, permissions
from .models import Servicio
from .serializers import ServicioSerializer
from drf_spectacular.utils import extend_schema_view, extend_schema

@extend_schema_view(
    list=extend_schema(tags=["Servicios"]),
    retrieve=extend_schema(tags=["Servicios"]),
    create=extend_schema(tags=["Servicios"]),
    update=extend_schema(tags=["Servicios"]),
    partial_update=extend_schema(tags=["Servicios"]),
    destroy=extend_schema(tags=["Servicios"]),
)
class ServicioViewSet(viewsets.ModelViewSet):
    queryset = Servicio.objects.all()
    serializer_class = ServicioSerializer
    permission_classes = [permissions.IsAuthenticated] # Solo usuarios autenticados pueden acceder

    def get_queryset(self): # pyright: ignore[reportIncompatibleMethodOverride]
        user = self.request.user
        if user.is_superuser:
            return Servicio.objects.all()
        if getattr(user, 'is_admin_local', False):
            return Servicio.objects.filter(local__administradores=user)
        
        if getattr(user, 'is_barbero', False):
            return Servicio.objects.filter(local__barberos=user)
        return Servicio.objects.all()
    
    def perform_create(self, serializer):
        user = self.request.user
        if getattr(user, 'is_admin_local', False) or getattr(user, 'is_barbero', False):
            local = serializer.validated_data.get('local')
            locales_admin = getattr(user, 'locales_admin', None)
            if locales_admin is None or local not in locales_admin.all():
                raise PermissionError("No tienes permiso para agregar servicios a este local.")
        else:
            raise PermissionError("No tienes permiso para agregar servicios.")