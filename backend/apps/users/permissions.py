from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """Permission class for admin users only."""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_admin()


class IsAdminOrManager(permissions.BasePermission):
    """Permission class for admin and manager users."""
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            (request.user.is_admin() or request.user.is_manager())
        )


class IsAgent(permissions.BasePermission):
    """Permission class for agent users."""
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_agent()


class IsAgentOrAbove(permissions.BasePermission):
    """Permission class for agents, managers, and admins."""
    
    def has_permission(self, request, view):
        return (
            request.user and 
            request.user.is_authenticated and 
            request.user.role in ['ADMIN', 'MANAGER', 'AGENT']
        )
