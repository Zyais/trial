"""
Employee endpoints: list tasks, profile, etc.
"""

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Employee, Task


@api_view(['GET'])
def get_profile(request):
    """Return the logged in employee's full profile."""
    if not request.user or not hasattr(request.user, 'emp_id'):
        return Response({'error': 'Not authenticated'}, status=401)
    return Response(request.user.to_safe_dict())


@api_view(['GET'])
def get_tasks(request):
    """Return tasks for the logged-in employee."""
    if not request.user or not hasattr(request.user, 'emp_id'):
        return Response({'error': 'Not authenticated'}, status=401)

    employee = request.user
    assigned = []
    unassigned = []
    for t in (employee.tasks or []):
        item = {
            'task_id': t.task_id,
            'title': t.title,
            'project': t.project,
            'estimated_hours': t.estimated_hours,
        }
        (assigned if t.is_assigned else unassigned).append(item)

    return Response({'assigned': assigned, 'unassigned': unassigned})


@api_view(['POST'])
def add_task(request):
    """Helper to add tasks during testing."""
    if not request.user or not hasattr(request.user, 'emp_id'):
        return Response({'error': 'Not authenticated'}, status=401)

    employee = request.user
    data = request.data
    task = Task(
        task_id=data.get('task_id', f'T-{len(employee.tasks) + 1:04d}'),
        title=data.get('title', 'Untitled'),
        project=data.get('project', 'General'),
        is_assigned=bool(data.get('is_assigned', True)),
        estimated_hours=float(data.get('estimated_hours', 0)),
    )
    employee.tasks.append(task)
    employee.save()
    return Response({'message': 'Task added', 'task_id': task.task_id},
                    status=status.HTTP_201_CREATED)
