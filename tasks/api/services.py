from tasks.models import Task
from auth_app.models import ActivityLog

class TaskService:
    @staticmethod
    def create_task(data, creator):
        task = Task.objects.create(
            title=data['title'],
            description=data.get('description', ''),
            assigned_to=data['assigned_to'],
            created_by=creator
        )
        
        ActivityLog.objects.create(
            user=creator,
            action='TASK_CREATED',
            metadata={'task_id': task.id, 'title': task.title}
        )
        return task

    @staticmethod
    def get_tasks_for_user(user, filters=None):
        queryset = Task.objects.filter(assigned_to=user)
        if filters:
            if 'status' in filters and filters['status']:
                queryset = queryset.filter(status=filters['status'].upper())
        return queryset

    @staticmethod
    def get_all_tasks(filters=None):
        queryset = Task.objects.all()
        if filters:
            if 'status' in filters and filters['status']:
                queryset = queryset.filter(status=filters['status'].upper())
            if 'assigned_to' in filters and filters['assigned_to']:
                queryset = queryset.filter(assigned_to_id=filters['assigned_to'])
        return queryset

    @staticmethod
    def update_task_status(task, new_status, user):
        task.status = new_status
        task.save()
        
        ActivityLog.objects.create(
            user=user,
            action='TASK_UPDATED',
            metadata={'task_id': task.id, 'new_status': new_status}
        )
        return task

    @staticmethod
    def admin_update_task(task, data, user):
        if 'title' in data:
            task.title = data['title']
        if 'description' in data:
            task.description = data['description']
        if 'assigned_to' in data:
            task.assigned_to = data['assigned_to']
        if 'status' in data:
            task.status = data['status']
        task.save()

        ActivityLog.objects.create(
            user=user,
            action='TASK_UPDATED',
            metadata={'task_id': task.id, 'admin_update': True}
        )
        return task
