from rest_framework import viewsets, permissions
from .models import Local, Servicio, Cita
from .serializers import LocalSerializer, ServicioSerializer, CitaSerializer
from .permissions import IsAdminOrReadOnly
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from datetime import datetime, timedelta, time
from rest_framework.permissions import AllowAny


# Create your views here.
@api_view(['GET'])
@permission_classes([AllowAny])
def horarios_disponibles(request, barbero_id):
    fecha_str = request.GET.get('fecha')
    servicios_ids = request.GET.get('servicios', '')  # "1,3"
    
    if not fecha_str:
        return Response({"error": "La fecha es requerida"}, status=400)
    if not servicios_ids:
        return Response({"error": "Se deben seleccionar al menos un servicio"}, status=400)
    
    # Parsear fecha
    fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    
    # Convertir IDs a lista de enteros
    try:
        servicios_ids = [int(s) for s in servicios_ids.split(',') if s]
    except ValueError:
        return Response({"error": "IDs de servicios inválidos"}, status=400)
    
    # Obtener servicios y calcular duración total
    servicios = Servicio.objects.filter(id__in=servicios_ids)
    if not servicios.exists():
        return Response({"error": "Servicios no encontrados"}, status=404)
    
    duracion_total = sum(s.duracion for s in servicios)  # duración total en minutos
    
    # Horario laboral
    inicio_jornada = datetime.combine(fecha, time(hour=9))
    fin_jornada = datetime.combine(fecha, time(hour=18))
    
    # Traer todas las citas del barbero ese día
    citas = Cita.objects.filter(
        barbero_id=barbero_id,
        fecha_hora__date=fecha
    ).order_by('fecha_hora')
    
    # Generar bloques de tiempo disponibles
    bloques = []
    actual = inicio_jornada
    while actual + timedelta(minutes=duracion_total) <= fin_jornada:
        bloque_fin = actual + timedelta(minutes=duracion_total)
        
        # Verificar conflictos con citas existentes
        conflicto = False
        for cita in citas:
            cita_inicio = cita.fecha_hora
            cita_fin = cita.fecha_hora + timedelta(minutes=cita.duracion_total)
            if (actual < cita_fin) and (bloque_fin > cita_inicio):
                conflicto = True
                break
        
        if not conflicto:
            bloques.append({
                "inicio": actual.isoformat(),
                "fin": bloque_fin.isoformat()
            })
        
        actual += timedelta(minutes=duracion_total)  # siguiente bloque
    
    return Response(bloques)



class LocalViewSet(viewsets.ModelViewSet):
    queryset = Local.objects.all()
    serializer_class = LocalSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self): # type: ignore
        user = self.request.user
        if not user.is_authenticated:
            return Local.objects.all()  # visitante ve todo
        if user.is_superuser:
            return Local.objects.all()
        if getattr(user, 'is_admin_local', False):
            return Local.objects.filter(administradores=user)
        if getattr(user, 'is_barbero', False):
            return Local.objects.filter(barberos__id=user.pk)
        return Local.objects.all()  # cliente autenticado ve todo

    def perform_create(self, serializer):
        local = serializer.save()
        user = self.request.user
        if getattr(user, 'is_admin_local', False):
            local.administradores.add(user)
        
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

class CitaViewSet(viewsets.ModelViewSet):
    queryset = Cita.objects.all()
    serializer_class = CitaSerializer
    permission_classes = [permissions.IsAuthenticated] # Solo usuarios autenticados pueden acceder

    def get_queryset(self): #type: ignore
        user = self.request.user
        if user.is_superuser:
            return Cita.objects.all()
        if getattr(user, 'is_admin_local', False):
            return Cita.objects.filter(local__administradores=user)
        if getattr(user, 'is_barbero', False):
            return Cita.objects.filter(barbero=user)
        # Cliente: solo sus citas (si guardamos su user en el modelo)
        return Cita.objects.filter(cliente_nombre=user.username)

    def perform_create(self, serializer):
        user = self.request.user
        cita = serializer.save()
        if getattr(user, 'is_cliente', False) and cita.cliente_nombre != user.username:
            raise PermissionError("No puedes agendar citas para otros clientes")
        if getattr(user, 'is_barbero', False) and cita.barbero != user:
            raise PermissionError("No puedes agendar citas para otros barberos")
        if getattr(user, 'is_admin_local', False):
            locales_admin = getattr(user, 'locales_admin', None)
            if locales_admin is not None and cita.local not in locales_admin.all():
                raise PermissionError("No puedes agendar citas fuera de tus locales")