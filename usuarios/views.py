from rest_framework_simplejwt.views import TokenRefreshView, TokenObtainPairView
from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets
from .models import Usuario
from .serializers import UsuarioSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from servicios.models import Servicio
from rest_framework.decorators import action

# Create your views here.
@extend_schema(tags=['Usuarios'])
class CustomTokenObtainPairView(TokenObtainPairView):
    pass

@extend_schema(tags=['Usuarios'])
class CustomTokenRefreshView(TokenRefreshView):
    pass

@extend_schema_view(
    list=extend_schema(tags=["Usuarios"]),
    retrieve=extend_schema(tags=["Usuarios"]),
    create=extend_schema(tags=["Usuarios"]),
    update=extend_schema(tags=["Usuarios"]),
    partial_update=extend_schema(tags=["Usuarios"]),
    destroy=extend_schema(tags=["Usuarios"]),
)
class UsuariosViewSet(viewsets.ModelViewSet):
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer

    def perform_create(self, serializer):
        user = self.request.user

        # Si es superusuario, puede hacer todo
        if user.is_superuser:
            serializer.save()
            return

        # Si es administrador local
        if getattr(user, 'is_admin_local', False):
            # Puede crear clientes o barberos, pero no otros admins
            if self.request.POST.get('is_admin_local') or self.request.POST.get('is_superuser'):
                raise PermissionDenied("No puedes crear administradores ni superusuarios.")

            if self.request.POST.get('is_barbero'):
                # Forzar barbero con el local que el admin controla
                barbero = serializer.save(is_barbero=True, is_cliente=False)
                locales_admin = getattr(user, 'locales_admin', []) if hasattr(user, 'locales_admin') else []
                barbero.local_asignado = locales_admin[0] if locales_admin else None  # asignamos uno de sus locales
                barbero.save()
                return

            # Por defecto, crea cliente
            serializer.save(is_cliente=True, is_barbero=False)
            return

        # Si es barbero
        if getattr(user, 'is_barbero', False):
            # Solo puede crear clientes
            if self.request.POST.get('is_barbero') or self.request.POST.get('is_admin_local'):
                raise PermissionDenied("Los barberos no pueden crear barberos ni administradores.")

            cliente = serializer.save(is_cliente=True, is_barbero=False)
            cliente.local_asignado = getattr(user, 'local_asignado', None)
            cliente.save()
            return

        # Si es cliente
        raise PermissionDenied("No tienes permiso para crear usuarios.")
    
    @extend_schema(tags=["Usuarios/servicios"])
    @action(detail=False, methods=['patch'], permission_classes=[IsAuthenticated])
    def seleccionar_servicios(self, request):
        user = request.user  # siempre se asigna a sí mismo
        if not user.is_barbero:
            return Response({"error": "Solo los barberos pueden asignar servicios."}, status=403)

        if not user.local_asignado:
            return Response({"error": "Debes tener un local asignado antes de elegir servicios."}, status=400)

        servicios_ids = request.data.get('servicios', [])
        servicios_validos = Servicio.objects.filter(local=user.local_asignado, id__in=servicios_ids)

        if len(servicios_ids) != len(servicios_validos):
            return Response({"error": "Algunos servicios no pertenecen a tu local."}, status=400)

        user.servicios.set(servicios_validos)
        return Response({"message": "Servicios asignados correctamente."})
    
    @extend_schema(tags=["Usuarios/servicios"])
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def mis_servicios(self, request):
        user = request.user

        if not user.is_barbero:
            return Response({"error": "Solo los barberos tienen servicios asignados"}, status=403)
        
        servicios = user.servicios.all()
        servicios_data = [
            {
                "id": s.id,
                "nombre": s.nombre,
                "duracion": s.duracion,
                "precio": float(s.precio)
            } for s in servicios
        ]

        return Response({"servicios_activos": servicios_data})

