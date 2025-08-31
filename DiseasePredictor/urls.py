"""
URL patterns for the DiseasePredictor app.

These paths are included by the main urls.py under the '/api/' prefix,
so the full URLs will be '/api/prediction/...', '/api/train', etc.
"""
from django.urls import path
from . import views

urlpatterns = [
    # API endpoint to get a disease prediction.
    # It expects a string of binary symptom flags in the URL.
    # e.g., /api/prediction/0100101.../
    path('prediction/<str:symptoms>/', views.predict, name='predict-disease'),

    # Utility endpoint to load the training data from the CSV into the database.
    # This should generally be run only once during initial setup.
    path('insertpd', views.insert_patient_data, name='insert-patient-data'),

    # Utility endpoint to train the machine learning model and save the model.pkl file.
    # This should be run once after the patient data has been inserted.
    path('train', views.train, name='train-model'),
]