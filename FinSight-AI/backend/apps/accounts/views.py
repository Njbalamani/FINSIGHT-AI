from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Role, Permission, LoginHistory, UserSession
from .serializers import UserSerializer, RoleSerializer, PermissionSerializer, LoginHistorySerializer
from apps.core.permissions import role_permission

User = get_user_model()

class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token['username'] = user.username
        token['role'] = user.role.name if user.role else None
        return token

    def validate(self, attrs):
        request = self.context.get('request')
        ip = request.META.get('REMOTE_ADDR') if request else None
        ua = request.META.get('HTTP_USER_AGENT', '') if request else ''
        username = attrs.get('username')
        try:
            data = super().validate(attrs)
        except Exception:
            user = User.objects.filter(username=username).first()
            if user:
                LoginHistory.objects.create(user=user, ip_address=ip, user_agent=ua, success=False, failure_reason='Invalid credentials')
            raise
        LoginHistory.objects.create(user=self.user, ip_address=ip, user_agent=ua, success=True)
        UserSession.objects.create(user=self.user, session_key=data['refresh'][-32:], ip_address=ip, user_agent=ua, is_active=True)
        self.user.last_login_ip = ip
        self.user.is_active_session = True
        self.user.save(update_fields=['last_login_ip', 'is_active_session', 'last_login'])
        data['user'] = UserSerializer(self.user).data
        return data

class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = LoginSerializer
    throttle_scope = 'login'

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        refresh = request.data.get('refresh')
        if refresh:
            try:
                token = RefreshToken(refresh)
                token.blacklist()
                UserSession.objects.filter(user=request.user, session_key=refresh[-32:], is_active=True).update(is_active=False, logged_out_at=timezone.now())
            except Exception:
                pass
        request.user.is_active_session = False
        request.user.save(update_fields=['is_active_session'])
        return Response({'detail': 'Logged out'})

class MeView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        return Response(UserSerializer(request.user).data)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related('role').all().order_by('-date_joined')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN')]
    filterset_fields = ['role__name', 'is_active']
    search_fields = ['username', 'email', 'first_name', 'last_name']

    @action(detail=True, methods=['post'])
    def set_role(self, request, pk=None):
        user = self.get_object()
        role_id = request.data.get('role_id')
        user.role = Role.objects.filter(id=role_id).first() if role_id else None
        user.save(update_fields=['role'])
        return Response(UserSerializer(user).data)

class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.all().order_by('name')
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN')]

class PermissionViewSet(viewsets.ModelViewSet):
    queryset = Permission.objects.prefetch_related('roles').all().order_by('code')
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN')]

class LoginHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LoginHistory.objects.select_related('user').all()
    serializer_class = LoginHistorySerializer
    permission_classes = [IsAuthenticated, role_permission('SUPER_ADMIN', 'AUDITOR')]
    filterset_fields = ['success', 'user__username']
    search_fields = ['user__username', 'ip_address']
