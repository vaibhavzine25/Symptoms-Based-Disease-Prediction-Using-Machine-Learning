"""
URL patterns for the Accounts app.

These paths are included by the main urls.py under the '/api/' prefix,
so the full URLs will be '/api/register', '/api/login', etc.
"""
from django.urls import path
from . import views

urlpatterns = [
    # --- Authentication ---
    path('register', views.UserRegister.as_view(), name='register'),
    path('login', views.UserLogin.as_view(), name='login'),
    path('logout', views.UserLogout.as_view(), name='logout'),

    # --- User & Profile Data ---
    path('user', views.UserView.as_view(), name='user'),
    path('patient', views.PatientProfileAPIView.as_view(), name='patient'),
    
    # --- Doctor Profiles ---
    path('doctor/<str:sp>/', views.DoctorProfileListAPIView.as_view(), name='doctor-list'),

    # --- Utility & Data Loading ---
    path('insert', views.insert_data, name='insert-data'),
    path('check_email', views.check_email, name='check-email'),
    path('check_admin', views.check_admin, name='check-admin'),
]