import os
import pickle
import numpy as np
import pandas as pd
import csv

from django.conf import settings
from django.db import transaction
from django.shortcuts import render
from django_pandas.io import read_frame
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status

from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from imblearn.over_sampling import RandomOverSampler

# Import models and serializers from the 'Accounts' app where they are defined
from Accounts.models import symptoms_diseases, Predicted_Diseases
from Accounts.serializers import PredictionSerializer

# --- Load ML Model and Scaler at Startup ---
# This is a major performance improvement.
try:
    model_path = os.path.join(settings.BASE_DIR, 'model.pkl')
    scaler_path = os.path.join(settings.BASE_DIR, 'scaler.pkl')

    with open(model_path, 'rb') as f_model:
        svm_model = pickle.load(f_model)

    with open(scaler_path, 'rb') as f_scaler:
        scaler = pickle.load(f_scaler)
except FileNotFoundError:
    svm_model = None
    scaler = None
    print("Warning: 'model.pkl' or 'scaler.pkl' not found. Prediction endpoint will be unavailable.")

# --- API View for Prediction ---

@api_view(['GET'])
@permission_classes([AllowAny])
def predict(request, symptoms=''):
    """
    Predicts diseases based on a binary string of symptoms.
    """
    if svm_model is None or scaler is None:
        return Response(
            {"error": "Machine learning model is not loaded. Please train the model first."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )

    try:
        symptoms_array = np.asarray(list(symptoms), dtype=np.int_)
        # The number of features must match the model's training data (129 symptoms in the CSV).
        if symptoms_array.size != 129:
             return Response({"error": f"Invalid number of symptoms. Expected 129, got {symptoms_array.size}."}, status=status.HTTP_400_BAD_REQUEST)
    except (ValueError, TypeError):
        return Response({"error": "Invalid symptom format. Must be a string of 0s and 1s."}, status=status.HTTP_400_BAD_REQUEST)

    # Use the pre-loaded scaler and model
    symptoms_reshaped = symptoms_array.reshape(1, -1)
    symptoms_scaled = scaler.transform(symptoms_reshaped)

    prediction = svm_model.predict(symptoms_scaled)
    probas = svm_model.predict_proba(symptoms_scaled)

    # Get the top 5 predictions
    top5_indices = np.argsort(probas, axis=1)[0, -5:][::-1]
    top5_labels = svm_model.classes_[top5_indices]
    top5_probs = probas[0, top5_indices]

    predicted_disease = top5_labels[0]

    # Use a dictionary for cleaner doctor recommendation logic
    specialist_map = {
        "Rheumatologist": ['Osteoarthristis', 'Arthritis'],
        "Cardiologist": ['Heart attack', 'Bronchial Asthma', 'Hypertension'],
        "ENT specialist": ['(vertigo) Paroymsal  Positional Vertigo', 'Hypothyroidism'],
        "Neurologist": ['Varicose veins', 'Paralysis (brain hemorrhage)', 'Migraine', 'Cervical spondylosis'],
        "Allergist/Immunologist": ['Allergy', 'Pneumonia', 'AIDS', 'Common Cold', 'Tuberculosis', 'Malaria', 'Dengue', 'Typhoid'],
        "Urologist": ['Urinary tract infection', 'Dimorphic hemmorhoids(piles)'],
        "Dermatologist": ['Acne', 'Chicken pox', 'Fungal infection', 'Psoriasis', 'Impetigo'],
        "Gastroenterologist": ['Peptic ulcer diseae', 'GERD', 'Chronic cholestasis', 'Drug Reaction', 'Gastroenteritis', 'Hepatitis E', 'Alcoholic hepatitis', 'Jaundice', 'hepatitis A', 'Hepatitis B', 'Hepatitis C', 'Hepatitis D', 'Diabetes', 'Hypoglycemia']
    }

    consult_doctor = "other"
    for specialist, diseases in specialist_map.items():
        if predicted_disease in diseases:
            consult_doctor = specialist
            break

    # Save the result to the temporary Predicted_Diseases model
    with transaction.atomic():
        Predicted_Diseases.objects.all().delete()
        Predicted_Diseases.objects.create(
            diseases=top5_labels.tolist(),
            diseases_prob=top5_probs.tolist(),
            consult_doctor=consult_doctor
        )
    
    data = Predicted_Diseases.objects.all()
    serializer = PredictionSerializer(data, many=True)
    return Response(serializer.data)


# --- Utility Views for Setup ---

def insert_patient_data(request):
    """
    Loads data from 'Training.csv' into the symptoms_diseases table.
    Should only be run once during initial setup.
    """
    csv_file_path = os.path.join(os.path.dirname(__file__), 'Training.csv')
    
    with open(csv_file_path, 'r') as file:
        reader = csv.reader(file)
        next(reader)  # Skip the header row

        symptoms_to_create = []
        field_names = [field.name for field in symptoms_diseases._meta.get_fields() if field.name not in ('id', 'prognosis')]

        for row in reader:
            symptom_values = [int(value) for value in row[:-1]]
            prognosis = row[-1]
            field_values = dict(zip(field_names, symptom_values))
            symptoms_to_create.append(
                symptoms_diseases(prognosis=prognosis, **field_values)
            )

    with transaction.atomic():
        symptoms_diseases.objects.all().delete()
        symptoms_diseases.objects.bulk_create(symptoms_to_create)

    return render(request, 'index.html')


def train(request):
    """
    Trains the SVM model and scaler, then saves them to .pkl files.
    """
    qs = symptoms_diseases.objects.all()
    df = read_frame(qs, fieldnames=[f.name for f in symptoms_diseases._meta.get_fields() if f.name != 'id'])
    
    X = df.drop('prognosis', axis=1).values
    y = df['prognosis'].values

    ros = RandomOverSampler(random_state=42)
    X_resampled, y_resampled = ros.fit_resample(X, y)

    local_scaler = StandardScaler()
    X_scaled = local_scaler.fit_transform(X_resampled)

    local_svm_model = SVC(probability=True, random_state=42)
    local_svm_model.fit(X_scaled, y_resampled)

    # Save the trained model and scaler to the project root
    with open(os.path.join(settings.BASE_DIR, 'model.pkl'), 'wb') as f:
        pickle.dump(local_svm_model, f)
    with open(os.path.join(settings.BASE_DIR, 'scaler.pkl'), 'wb') as f:
        pickle.dump(local_scaler, f)

    return render(request, 'index.html')