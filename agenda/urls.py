from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('locales', views.LocalViewSet)
router.register('servicios', views.ServicioViewSet)
router.register('citas', views.CitaViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('barberos/<int:barbero_id>/horarios/', views.horarios_disponibles, name='horarios-disponibles'),
]
