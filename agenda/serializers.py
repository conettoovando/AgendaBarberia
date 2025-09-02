from datetime import timedelta
from rest_framework import serializers
from .models import Usuario, Local, Servicio, Cita

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id', 'username', 'email', 'is_admin_local']

class LocalSerializer(serializers.ModelSerializer):
    administradores = UsuarioSerializer(many=True, read_only=True)

    class Meta:
        model = Local
        fields = ['id', 'nombre', 'direccion', 'administradores']

class ServicioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Servicio
        fields = ['id', 'nombre', 'duracion', 'precio', 'local']

class CitaSerializer(serializers.ModelSerializer):
    servicios = serializers.PrimaryKeyRelatedField(many=True, queryset=Servicio.objects.all())

    class Meta:
        model = Cita
        fields = [
            'id', 'cliente_nombre', 'cliente_telefono',
            'servicios', 'barbero', 'fecha_hora', 'estado',
            'local', 'duracion_total', 'precio_total'
        ]
        read_only_fields = ['duracion_total', 'precio_total']

    def validate(self, data): # type: ignore
        barbero = data.get('barbero')
        fecha_inicio = data.get('fecha_hora')
        servicios = data.get('servicios')

        if not barbero:
            return data  # Si no hay barbero, no hacemos validación adicional
        
        # Calcular la duracion total de la cita
        duracion_total = sum(servicio.duracion for servicio in servicios)
        fecha_fin = fecha_inicio + timedelta(minutes=duracion_total)

        # Buscar citas que se crucen en el horario
        citas_conflictivas = Cita.objects.filter(
            barbero=barbero,
            fecha_hora__lt=fecha_fin,
        ).filter(
            fecha_hora__gte=fecha_inicio - timedelta(minutes=duracion_total)
        )

        if citas_conflictivas.exists():
            raise serializers.ValidationError("El barbero ya tiene una cita en ese horario.")
        
        return data
    
    def create(self, validated_data):
        servicios = validated_data.pop('servicios')
        cita = Cita.objects.create(**validated_data)
        cita.servicios.set(servicios)
        cita.calcular_totales()
        cita.save()
        return cita