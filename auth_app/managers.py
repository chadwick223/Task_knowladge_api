from django.contrib.auth.models import BaseUserManager

class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        if not username:
            raise ValueError('The Username field must be set')
        email = self.normalize_email(email)
        
        # Dynamically set or query the 'user' Role
        if 'role' not in extra_fields or extra_fields['role'] is None:
            from .models import Role
            role_user, _ = Role.objects.get_or_create(name='user')
            extra_fields['role'] = role_user

        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)

        # Dynamically set or query the 'admin' Role
        if 'role' not in extra_fields or extra_fields['role'] is None:
            from .models import Role
            role_admin, _ = Role.objects.get_or_create(name='admin')
            extra_fields['role'] = role_admin

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, username, password, **extra_fields)
