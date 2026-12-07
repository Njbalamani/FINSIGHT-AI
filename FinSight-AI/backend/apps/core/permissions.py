from rest_framework import permissions

class IsRole(permissions.BasePermission):
    required_roles = []
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        role = getattr(getattr(user, 'role', None), 'name', None)
        return role in self.required_roles

def role_permission(*roles):
    return type('RolePermission', (IsRole,), {'required_roles': list(roles)})
