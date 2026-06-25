# apps/ievolve/urls.py
from django.urls import path
from . import views

app_name = 'ievolve'

urlpatterns = [
    # ====================== MAIN NAVIGATION ======================
    path('/', views.home, name='home'),                    # Home/Dashboard
    
    # My Learnings - Sub sections
    path('my-learnings/courses/inprogress/', views.my_learnings_courses, name='my_learnings_courses_inprogress'),
    path('my-learnings/courses/completed/', views.my_learnings_courses, name='my_learnings_courses_completed'),
    
    path('my-learnings/competencies/inprogress/', views.my_learnings_competencies, name='my_learnings_competencies_inprogress'),
    path('my-learnings/competencies/completed/', views.my_learnings_competencies, name='my_learnings_competencies'),
    
    path('my-learnings/certifications/inprogress/', views.my_learnings_certifications, name='my_learnings_certifications'),
    path('my-learnings/certifications/completed/', views.my_learnings_certifications, name='my_learnings_certifications'),

    # ====================== EXPLORE ======================
    # path('explore/', views.explore, name='explore'),
    path('explore/courses/recommended/', views.explore_courses, name='explore_courses_recommended'),
    path('explore/courses/new/', views.explore_courses, name='explore_courses_new'),
    path('explore/courses/popular/', views.explore_courses, name='explore_courses_popular'),
    
    path('explore/competencies/new', views.explore_competencies, name='explore_competencies_new'),
    path('explore/competencies/popular', views.explore_competencies, name='explore_competencies_popular'),
    path('explore/certifications/new', views.explore_certifications, name='explore_certifications_new'),
    path('explore/certifications/popular', views.explore_certifications, name='explore_certifications_[o[ular]]'),

    # ====================== SEARCH ======================
    path('globalSearch/<str:query>/', views.global_search, name='global_search'),   # e.g. /globalSearch/java

    # ====================== MANDATORY & PROGRESS ======================
    path('mandatory-trainings/', views.mandatory_trainings, name='mandatory_trainings'),

    path('coursedetails/<str:course_id>/', views.course_detail, name='course_detail'),
    path('certificationdetails/<str:course_id>/', views.certification_detail, name='certification_detail'),
    path('competencydetails/<str:course_id>/', views.competency_detail, name='competency_detail'),
]