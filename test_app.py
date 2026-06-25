import unittest
from unittest.mock import patch

from app import app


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


class AppRouteTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_language_switch_changes_page_text(self):
        response = self.client.get("/language/ar?next=/", follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("نظام توقع خطر السكري".encode(), response.data)

        response = self.client.get("/language/fr?next=/", follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Systeme de prediction du diabete".encode(), response.data)

    def test_home_page_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Systeme de prediction du diabete".encode(), response.data)

    def test_predict_page_loads(self):
        response = self.client.get("/predict")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Formulaire du patient".encode(), response.data)

    def test_predict_rejects_invalid_form(self):
        response = self.client.post("/predict", data={})

        self.assertEqual(response.status_code, 400)
        self.assertIn("Veuillez corriger ces champs".encode(), response.data)

    def test_predict_rejects_invalid_form_in_arabic(self):
        self.client.get("/language/ar?next=/predict")

        response = self.client.post("/predict", data={})

        self.assertEqual(response.status_code, 400)
        self.assertIn("يرجى تصحيح هذه الحقول".encode(), response.data)

    @patch("app.save_patient_prediction", return_value=12)
    def test_predict_accepts_valid_form_and_saves_record(self, mock_save):
        response = self.client.post("/predict", data=VALID_FORM)

        self.assertEqual(response.status_code, 200)
        self.assertIn("Resultat estime".encode(), response.data)
        self.assertIn("Probabilite du modele".encode(), response.data)
        self.assertIn("dossier #12".encode(), response.data)
        mock_save.assert_called_once()

    @patch("app.list_patient_predictions", return_value=[])
    def test_patients_page_loads_empty_state(self, _mock_list):
        response = self.client.get("/patients")

        self.assertEqual(response.status_code, 200)
        self.assertIn("Aucun dossier".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
