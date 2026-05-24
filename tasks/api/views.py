from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from tasks.models import Task
from .serializers import TaskCreateSerializer, TaskUpdateSerializer, AdminTaskUpdateSerializer, TaskReadSerializer
from .services import TaskService

class TaskListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        filters = {
            'status': request.query_params.get('status')
        }
        
        if request.user.role and request.user.role.name == 'admin':
            assigned_to = request.query_params.get('assigned_to')
            if assigned_to:
                filters['assigned_to'] = assigned_to
            tasks = TaskService.get_all_tasks(filters)
        else:
            tasks = TaskService.get_tasks_for_user(request.user, filters)
            
        serializer = TaskReadSerializer(tasks, many=True)
        return Response(serializer.data)

    def post(self, request):
        if not request.user.role or request.user.role.name != 'admin':
            return Response({"detail": "You do not have permission to perform this action."}, status=status.HTTP_403_FORBIDDEN)
            
        serializer = TaskCreateSerializer(data=request.data)
        if serializer.is_valid():
            task = TaskService.create_task(serializer.validated_data, request.user)
            return Response(TaskReadSerializer(task).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class TaskDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_task(self, request, task_id):
        task = get_object_or_404(Task, id=task_id)
        if request.user.role and request.user.role.name == 'admin':
            return task
        if task.assigned_to == request.user:
            return task
        return None

    def get(self, request, task_id):
        task = self.get_task(request, task_id)
        if not task:
            return Response({"detail": "You do not have permission to access this task."}, status=status.HTTP_403_FORBIDDEN)
            
        serializer = TaskReadSerializer(task)
        return Response(serializer.data)

    def patch(self, request, task_id):
        task = self.get_task(request, task_id)
        if not task:
            return Response({"detail": "You do not have permission to modify this task."}, status=status.HTTP_403_FORBIDDEN)

        is_admin = request.user.role and request.user.role.name == 'admin'

        if is_admin:
            serializer = AdminTaskUpdateSerializer(task, data=request.data, partial=True)
            if serializer.is_valid():
                task = TaskService.admin_update_task(task, serializer.validated_data, request.user)
                return Response(TaskReadSerializer(task).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            serializer = TaskUpdateSerializer(task, data=request.data, partial=True)
            if serializer.is_valid():
                task = TaskService.update_task_status(task, serializer.validated_data['status'], request.user)
                return Response(TaskReadSerializer(task).data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
