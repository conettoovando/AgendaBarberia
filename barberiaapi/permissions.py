from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdminOrReadOnly(BasePermission):
    """
    - Cualquiera puede leer (GET).
    - Solo Admin Local o Superusuario puede crear.
    - Solo Admin del Local o Superusuario puede editar/eliminar.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        
        if request.method == 'POST':
            return request.user.is_authenticated and (request.user.is_admin_local or request.user.is_superuser)
        
        return request.user.is_authenticated
    
