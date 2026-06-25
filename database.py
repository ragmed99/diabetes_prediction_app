import psycopg2
from psycopg2.extras import RealDictCursor
import os


CREATE_PATIENT_PREDICTIONS_TABLE = """
CREATE TABLE IF NOT EXISTS patient_predictions (
    id SERIAL PRIMARY KEY,
    patient_name VARCHAR(150) NOT NULL,
    pregnancies DOUBLE PRECISION NOT NULL,
    glucose DOUBLE PRECISION NOT NULL,
    blood_pressure DOUBLE PRECISION NOT NULL,
    skin_thickness DOUBLE PRECISION NOT NULL,
    insulin DOUBLE PRECISION NOT NULL,
    bmi DOUBLE PRECISION NOT NULL,
    diabetes_pedigree_function DOUBLE PRECISION NOT NULL,
    age DOUBLE PRECISION NOT NULL,
    result VARCHAR(50) NOT NULL,
    probability_percent DOUBLE PRECISION NOT NULL,
    is_high_risk BOOLEAN NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        database=os.getenv("DB_NAME", "diabetes_db"),
        user=os.getenv("DB_USER", "test"),
        password=os.getenv("DB_PASSWORD", "test123"),
        cursor_factory=RealDictCursor,
    )


def initialize_database():
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(CREATE_PATIENT_PREDICTIONS_TABLE)


def save_patient_prediction(patient_name, values, prediction):
    initialize_database()

    insert_query = """
    INSERT INTO patient_predictions (
        patient_name,
        pregnancies,
        glucose,
        blood_pressure,
        skin_thickness,
        insulin,
        bmi,
        diabetes_pedigree_function,
        age,
        result,
        probability_percent,
        is_high_risk
    )
    VALUES (
        %(patient_name)s,
        %(pregnancies)s,
        %(glucose)s,
        %(blood_pressure)s,
        %(skin_thickness)s,
        %(insulin)s,
        %(bmi)s,
        %(diabetes_pedigree_function)s,
        %(age)s,
        %(result)s,
        %(probability_percent)s,
        %(is_high_risk)s
    )
    RETURNING id;
    """

    params = {
        "patient_name": patient_name,
        "pregnancies": values["pregnancies"],
        "glucose": values["glucose"],
        "blood_pressure": values["blood_pressure"],
        "skin_thickness": values["skin_thickness"],
        "insulin": values["insulin"],
        "bmi": values["bmi"],
        "diabetes_pedigree_function": values["diabetes_pedigree_function"],
        "age": values["age"],
        "result": prediction.label,
        "probability_percent": prediction.probability_percent,
        "is_high_risk": prediction.is_high_risk,
    }

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(insert_query, params)
            saved_row = cursor.fetchone()

    return saved_row["id"]


def list_patient_predictions(limit=50):
    initialize_database()

    query = """
    SELECT
        id,
        patient_name,
        age,
        glucose,
        bmi,
        result,
        probability_percent,
        is_high_risk,
        created_at
    FROM patient_predictions
    ORDER BY created_at DESC, id DESC
    LIMIT %s;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, (limit,))
            return cursor.fetchall()
