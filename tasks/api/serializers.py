from rest_framework import serializers
from tasks.models import Task
from django.contrib.auth import get_user_model

User = get_user_model()

class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to']

    def validate_assigned_to(self, value):
        if not value.role or value.role.name != 'user':
            raise serializers.ValidationError("Task can only be assigned to a user with the 'user' role.")
        return value

class TaskUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['status']
    
    def validate_status(self, value):
        if self.instance and self.instance.status == Task.COMPLETED and value != Task.COMPLETED:
            raise serializers.ValidationError("Cannot change status from COMPLETED to PENDING.")
        return value

class AdminTaskUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'status']

    def validate_assigned_to(self, value):
        if value and (not value.role or value.role.name != 'user'):
            raise serializers.ValidationError("Task can only be assigned to a user with the 'user' role.")
        return value

class TaskReadSerializer(serializers.ModelSerializer):
    created_by = serializers.StringRelatedField()
    assigned_to = serializers.StringRelatedField()
    
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'created_by', 'assigned_to', 'created_at', 'updated_at']
