from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from auth_app.models import ActivityLog
from .serializers import RegisterSerializer, UserSerializer

class AuthService:
    @staticmethod
    def register_user(validated_data):
        serializer = RegisterSerializer()
        user = serializer.create(validated_data)
        AuthService.log_activity(user, 'LOGIN')
        return user

    @staticmethod
    def login_user(email, password):
        user = authenticate(email=email, password=password)
        if not user:
            raise ValueError("Invalid email or password.")
        if not user.is_active:
            raise ValueError("User account is disabled.")

        refresh = RefreshToken.for_user(user)
        AuthService.log_activity(user, 'LOGIN')
        
        user_data = UserSerializer(user).data
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
            'user': user_data
        }

    @staticmethod
    def log_activity(user, action, metadata=None):
        ActivityLog.objects.create(
            user=user,
            action=action,
            metadata=metadata or {}
        )
