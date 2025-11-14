from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from .serializers import (
    UserSerializer, UserCreateSerializer, CustomTokenObtainPairSerializer,
    UserProfileSerializer, ChangePasswordSerializer
)
from .permissions import IsAdmin, IsAdminOrManager

User = get_user_model()


class CustomTokenObtainPairView(TokenObtainPairView):
    """Custom JWT token view with user data."""
    serializer_class = CustomTokenObtainPairSerializer


class UserViewSet(viewsets.ModelViewSet):
    """
    ViewSet for User management.
    Admins can perform all operations.
    Managers can view users in their location.
    """
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filterset_fields = ['role', 'location', 'is_active', 'department']
    search_fields = ['username', 'email', 'first_name', 'last_name', 'employee_id']
    ordering_fields = ['created_at', 'username', 'role']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminOrManager()]
        return [permissions.IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user
        queryset = User.objects.all()
        
        # Managers can only see users in their location
        if user.is_manager():
            queryset = queryset.filter(location=user.location)
        
        # Agents can only see agents and end users
        if user.is_agent():
            queryset = queryset.filter(role__in=[User.Role.AGENT, User.Role.END_USER])
        
        # End users can only see themselves
        if user.is_end_user():
            queryset = queryset.filter(id=user.id)
        
        return queryset
    
    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        return UserSerializer
    
    @action(detail=False, methods=['get'])
    def me(self, request):
        """Get current user profile."""
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['patch'])
    def update_profile(self, request):
        """Update current user profile."""
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """Change current user password."""
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        user = request.user
        if not user.check_password(serializer.validated_data['old_password']):
            return Response(
                {'old_password': 'Wrong password.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return Response({'message': 'Password changed successfully.'})
    
    @action(detail=False, methods=['get'])
    def agents(self, request):
        """Get list of agents."""
        location = request.query_params.get('location')
        queryset = User.objects.filter(role=User.Role.AGENT, is_active=True)
        
        if location:
            queryset = queryset.filter(location=location)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
