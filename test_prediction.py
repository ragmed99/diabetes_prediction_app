import unittest

from prediction import (
    FEATURE_NAMES,
    build_patient_frame,
    parse_patient_form,
    predict_diabetes_risk,
)


VALID_FORM = {
    "patient_name": "Amina",
    "pregnancies": "2",
    "glucose": "160",
    "blood_pressure": "80",
    "skin_thickness": "25",
    "insulin": "130",
    "bmi": "32.5",
    "diabetes_pedigree_function": "0.45",
    "age": "45",
}


class FakeModel:
    def predict(self, _rows):
        return [1]

    def predict_proba(self, _rows):
        return [[0.18, 0.82]]


class FakeScaler:
    def transform(self, rows):
        return rows


class PredictionTests(unittest.TestCase):
    def test_parse_patient_form_accepts_valid_input(self):
        patient_name, values, errors = parse_patient_form(VALID_FORM)

        self.assertEqual(patient_name, "Amina")
        self.assertEqual(errors, [])
        self.assertEqual(values["glucose"], 160.0)
        self.assertEqual(values["age"], 45.0)

    def test_parse_patient_form_reports_invalid_input(self):
        form = {**VALID_FORM, "patient_name": " ", "glucose": "abc", "age": "200"}

        patient_name, values, errors = parse_patient_form(form)

        self.assertEqual(patient_name, "")
        self.assertIn("Nom du patient est obligatoire.", errors)
        self.assertIn("Glucose doit etre un nombre.", errors)
        self.assertIn("Age doit etre entre 1 et 120.", errors)
        self.assertNotIn("glucose", values)

    def test_parse_patient_form_reports_invalid_input_in_arabic(self):
        form = {**VALID_FORM, "patient_name": " ", "glucose": "abc", "age": "200"}

        patient_name, values, errors = parse_patient_form(form, "ar")

        self.assertEqual(patient_name, "")
        self.assertIn("اسم المريض مطلوب.", errors)
        self.assertIn("الجلوكوز يجب ان يكون رقما.", errors)
        self.assertIn("العمر يجب ان يكون بين 1 و 120.", errors)
        self.assertNotIn("glucose", values)

    def test_build_patient_frame_uses_training_feature_order(self):
        _, values, _ = parse_patient_form(VALID_FORM)

        frame = build_patient_frame(values)

        self.assertEqual(list(frame.columns), FEATURE_NAMES)
        self.assertEqual(frame.iloc[0]["BloodPressure"], 80.0)

    def test_predict_diabetes_risk_returns_readable_result(self):
        _, values, _ = parse_patient_form(VALID_FORM)

        result = predict_diabetes_risk(values, FakeModel(), FakeScaler())

        self.assertTrue(result.is_high_risk)
        self.assertEqual(
            result.label,
            "Risque eleve de diabete"
        )
        self.assertEqual(result.probability_percent, 82.0)

    def test_predict_diabetes_risk_returns_arabic_result(self):
        _, values, _ = parse_patient_form(VALID_FORM)

        result = predict_diabetes_risk(values, FakeModel(), FakeScaler(), "ar")

        self.assertTrue(result.is_high_risk)
        self.assertEqual(result.label, "خطر مرتفع للاصابة بالسكري")


if __name__ == "__main__":
    unittest.main()
