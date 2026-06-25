from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import UserProfile, Course, CourseModule, UserCourse, Competency, Certification, UserCertification, UserCompetency, MandatoryTrainingAssignment

@api_view(['GET'])
def get_userprofile(request):
    if not request.user or not hasattr(request.user, 'emp_id'):
        return Response({'error': "Not authenticated"}, status=401)
    return Response(request.user.to_safe_dict())