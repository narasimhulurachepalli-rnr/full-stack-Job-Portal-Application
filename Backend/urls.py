"""
URL configuration for Backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from . import views

urlpatterns = [
    # Admin login
    path('admin/login/', views.admin_login, name='admin_login'),
    
    path('admin/', admin.site.urls),
    
    # Candidate routes
    path('candidates/', views.candidate_list_create, name='candidate_list'),
    path('candidates/add/', views.candidate_list_create, name='candidate_add'),
    path('candidates/update/<int:id>/', views.candidate_detail, name='candidate_update'),
    path('candidates/delete/<int:id>/', views.candidate_detail, name='candidate_delete'),
    path('candidates/login/', views.candidate_login, name='candidate_login'),
    
    # Employer routes
    path('employers/', views.employer_list_create, name='employer_list'),
    path('employers/add/', views.employer_list_create, name='employer_add'),
    path('employers/update/<int:id>/', views.employer_detail, name='employer_update'),
    path('employers/delete/<int:id>/', views.employer_detail, name='employer_delete'),
    path('employers/login/', views.employer_login, name='employer_login'),
    
    # Job routes
    path('jobs/', views.job_list_create, name='job_list'),
    path('jobs/add/', views.job_list_create, name='job_add'),
    path('jobs/update/<int:id>/', views.job_detail, name='job_update'),
    path('jobs/delete/<int:id>/', views.job_detail, name='job_delete'),
    
    # Job Application routes
    path('applications/', views.application_list_create, name='application_list'),
    path('applications/add/', views.application_list_create, name='application_add'),
    path('applications/update/<int:id>/', views.application_detail, name='application_update'),
    path('applications/delete/<int:id>/', views.application_detail, name='application_delete'),
    path('applications/download/<int:id>/', views.download_resume, name='application_download'),
    
    # Interview routes
    path('interviews/', views.interview_list_create, name='interview_list'),
    path('interviews/add/', views.interview_list_create, name='interview_add'),
    path('interviews/update/<int:id>/', views.interview_detail, name='interview_update'),
    path('interviews/delete/<int:id>/', views.interview_detail, name='interview_delete'),
]

# Support media static routing
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

