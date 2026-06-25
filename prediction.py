from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd

from translations import get_translation


BASE_DIR = Path(__file__).resolve().parent

FEATURE_NAMES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]

FORM_FIELDS = {
    "pregnancies": "Pregnancies",
    "glucose": "Glucose",
    "blood_pressure": "BloodPressure",
    "skin_thickness": "SkinThickness",
    "insulin": "Insulin",
    "bmi": "BMI",
    "diabetes_pedigree_function": "DiabetesPedigreeFunction",
    "age": "Age",
}

FIELD_RANGES = {
    "pregnancies": (0, 25),
    "glucose": (1, 300),
    "blood_pressure": (1, 200),
    "skin_thickness": (1, 100),
    "insulin": (1, 900),
    "bmi": (1, 80),
    "diabetes_pedigree_function": (0, 3),
    "age": (1, 120),
}


@dataclass(frozen=True)
class PredictionResult:
    label: str
    probability_percent: float
    is_high_risk: bool


def load_artifacts():
    model = joblib.load(BASE_DIR / "diabetes_model.pkl")
    scaler = joblib.load(BASE_DIR / "scaler.pkl")
    return model, scaler


def parse_patient_form(form, language="fr"):
    errors = []
    patient_name = form.get("patient_name", "").strip()

    if not patient_name:
        errors.append(
            f"{get_translation(language, 'patient_name')} "
            f"{get_translation(language, 'required')}"
        )

    values = {}
    for field_name in FORM_FIELDS:
        label = get_translation(language, field_name)
        raw_value = form.get(field_name, "").strip()

        if raw_value == "":
            errors.append(f"{label} {get_translation(language, 'required')}")
            continue

        try:
            value = float(raw_value)
        except ValueError:
            errors.append(f"{label} {get_translation(language, 'number')}")
            continue

        minimum, maximum = FIELD_RANGES[field_name]
        if value < minimum or value > maximum:
            errors.append(
                f"{label} "
                f"{get_translation(language, 'range').format(minimum=minimum, maximum=maximum)}"
            )

        values[field_name] = value

    return patient_name, values, errors


def build_patient_frame(values):
    row = {feature: values[field] for field, feature in FORM_FIELDS.items()}
    return pd.DataFrame([row], columns=FEATURE_NAMES)


def predict_diabetes_risk(values, model, scaler, language="fr"):
    patient_data = build_patient_frame(values)
    patient_data_scaled = scaler.transform(patient_data)

    prediction = int(model.predict(patient_data_scaled)[0])
    probability = float(model.predict_proba(patient_data_scaled)[0][1])
    is_high_risk = prediction == 1

    return PredictionResult(
        label=get_translation(language, "high_risk" if is_high_risk else "low_risk"),
        probability_percent=round(probability * 100, 2),
        is_high_risk=is_high_risk,
    )
