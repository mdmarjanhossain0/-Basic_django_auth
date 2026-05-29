from rest_framework import permissions

class IsTenantOwner(permissions.BasePermission):

    def has_permission(self, request, view):
        if request.user and request.user.is_authenticated:
            if request.user == request.user.tenant.owner:
                return True
        else:
            return False
    
