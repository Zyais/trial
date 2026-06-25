"""
Login + Register endpoints.
Intermediate level: function-based views with clear validation.
"""

import bcrypt
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from apps.employees.models import Employee
from .auth_backend import create_token
from rest_framework.decorators import api_view, permission_classes, authentication_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

# @api_view(['POST'])
# def register(request):
#     """Create a new employee. Used to seed the mock app."""
#     data = request.data
#     required = ['emp_id', 'name', 'email', 'password']
#     missing = [f for f in required if not data.get(f)]
#     if missing:
#         return Response(
#             {'error': f'Missing fields: {", ".join(missing)}'},
#             status=status.HTTP_400_BAD_REQUEST,
#         )

#     if Employee.objects(emp_id=data['emp_id']).first():
#         return Response(
#             {'error': 'Employee with this emp_id already exists'},
#             status=status.HTTP_400_BAD_REQUEST,
#         )

#     hashed = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt()).decode()
#     employee = Employee(
#         emp_id=data['emp_id'],
#         name=data['name'],
#         email=data['email'],
#         password=hashed,
#         department=data.get('department', 'Engineering'),
#         designation=data.get('designation', 'Software Engineer'),
#         leave_balance={
#             'casual': 12,
#             'sick': 12,
#             'earned': 18,
#             'advance_earned': 5,
#             'adoption': 90,
#             'lwp': 0,
#         },
#     )
#     employee.save()

#     token = create_token(employee.emp_id)
#     return Response(
#         {
#             'token': token,
#             'employee': employee.to_safe_dict(),
#         },
#         status=status.HTTP_201_CREATED,
#     )

@api_view(['POST'])
@permission_classes([AllowAny])
@authentication_classes([])
def register(request):
    data = request.data
    required = ['emp_id', 'name', 'email', 'password']
    missing = [f for f in required if not data.get(f)]

    if missing:
        return Response(
            {'error': f'Missing fields: {", ".join(missing)}'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    if Employee.objects(emp_id=data['emp_id']).first():
        return Response(
            {'error': 'Employee with this emp_id already exists'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    hashed = bcrypt.hashpw(data['password'].encode(), bcrypt.gensalt()).decode()

    employee = Employee(
        emp_id=data['emp_id'],
        name=data['name'],
        email=data['email'],
        password=hashed,
    )
    employee.save()

    token = create_token(employee.emp_id)

    return Response(
        {
            'token': token,
            'employee': employee.to_safe_dict(),
        },
        status=status.HTTP_201_CREATED,
    )


# @api_view(['POST'])
# def login(request):
#     emp_id = request.data.get('emp_id')
#     password = request.data.get('password')

#     if not emp_id or not password:
#         return Response(
#             {'error': 'emp_id and password are required'},
#             status=status.HTTP_400_BAD_REQUEST,
#         )

#     employee = Employee.objects(emp_id=emp_id).first()
#     if not employee:
#         return Response(
#             {'error': 'Invalid credentials'},
#             status=status.HTTP_401_UNAUTHORIZED,
#         )

#     if not bcrypt.checkpw(password.encode(), employee.password.encode()):
#         return Response(
#             {'error': 'Invalid credentials'},
#             status=status.HTTP_401_UNAUTHORIZED,
#         )

#     token = create_token(employee.emp_id)
#     return Response({'token': token, 'employee': employee.to_safe_dict()})
@api_view(['POST'])
@permission_classes([AllowAny])
@authentication_classes([])   # ✅ THIS FIXES 403
def login(request):
    emp_id = request.data.get('emp_id')
    password = request.data.get('password')

    if not emp_id or not password:
        return Response(
            {'error': 'emp_id and password are required'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    employee = Employee.objects(emp_id=emp_id).first()
    if not employee:
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    if not bcrypt.checkpw(password.encode(), employee.password.encode()):
        return Response(
            {'error': 'Invalid credentials'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    token = create_token(employee.emp_id)
    return Response({'token': token, 'employee': employee.to_safe_dict()})

@api_view(['GET'])
def me(request):
    if not request.user or not hasattr(request.user, 'emp_id'):
        return Response({'error': 'Not authenticated'}, status=401)
    return Response({'employee': request.user.to_safe_dict()})
