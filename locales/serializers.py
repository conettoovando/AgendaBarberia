from rest_framework import serializers
from .models import Local
from usuarios.serializers import UsuarioSerializer

class LocalSerializer(serializers.ModelSerializer):
    administradores = UsuarioSerializer(many=True, read_only=True)

    class Meta:
        model = Local
        fields = ['id', 'nombre', 'direccion', 'administradores']