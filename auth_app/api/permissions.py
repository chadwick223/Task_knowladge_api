from rest_framework.permissions import BasePermission

class IsAdminRole(BasePermission):
    """
    Allows access only to users with the 'admin' role.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role and
            request.user.role.name == 'admin'
        )

class IsUserRole(BasePermission):
    """
    Allows access only to users with the 'user' role.
    """
    def has_permission(self, request, view):
        return bool(
            request.user and
            request.user.is_authenticated and
            request.user.role and
            request.user.role.name == 'user'
        )
