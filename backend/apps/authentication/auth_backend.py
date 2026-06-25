"""
Simple JWT auth. Reads token from Authorization: Bearer <token> header,
validates it, and attaches the employee record to the request.
"""

import jwt
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework import authentication, exceptions

from apps.employees.models import Employee


def create_token(emp_id: str) -> str:
    payload = {
        'emp_id': emp_id,
        'exp': datetime.utcnow() + timedelta(minutes=settings.JWT_EXP_MINUTES),
        'iat': datetime.utcnow(),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise exceptions.AuthenticationFailed('Token expired')
    except jwt.InvalidTokenError:
        raise exceptions.AuthenticationFailed('Invalid token')


class JWTAuthentication(authentication.BaseAuthentication):
    """
    Looks for: Authorization: Bearer <jwt>
    Returns a tuple (employee, token) on success.
    """

    def authenticate(self, request):
        auth_header = request.headers.get('Authorization', '')
        if not auth_header.startswith('Bearer '):
            return None  # Anonymous

        token = auth_header.split(' ', 1)[1].strip()
        payload = decode_token(token)
        emp_id = payload.get('emp_id')

        employee = Employee.objects(emp_id=emp_id).first()
        if not employee:
            raise exceptions.AuthenticationFailed('Employee not found')

        return (employee, token)
