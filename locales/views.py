from rest_framework import viewsets
from barberiaapi.permissions import IsAdminOrReadOnly
from .models import Local
from .serializers import LocalSerializer
from drf_spectacular.utils import extend_schema_view, extend_schema

@extend_schema_view(
    list=extend_schema(tags=["Locales"]),
    retrieve=extend_schema(tags=["Locales"]),
    create=extend_schema(tags=["Locales"]),
    update=extend_schema(tags=["Locales"]),
    partial_update=extend_schema(tags=["Locales"]),
    destroy=extend_schema(tags=["Locales"]),
)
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