import os
import unittest
from unittest.mock import patch

from database import get_connection, save_patient_prediction


class FakeCursor:
    def __init__(self):
        self.queries = []

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def execute(self, query, params=None):
        self.queries.append((query, params))

    def fetchone(self):
        return {"id": 42}


class FakeConnection:
    def __init__(self):
        self.cursor_instance = FakeCursor()

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def cursor(self):
        return self.cursor_instance


class FakePrediction:
    label = "Risque eleve de diabete"
    probability_percent = 82.5
    is_high_risk = True


class DatabaseConfigTests(unittest.TestCase):
    @patch("database.psycopg2.connect")
    def test_get_connection_uses_environment_configuration(self, mock_connect):
        with patch.dict(
            os.environ,
            {
                "DB_HOST": "db.example.test",
                "DB_PORT": "5433",
                "DB_NAME": "diabetes_test",
                "DB_USER": "app_user",
                "DB_PASSWORD": "secret",
            },
        ):
            get_connection()

        mock_connect.assert_called_once()
        connection_args = mock_connect.call_args.kwargs
        self.assertEqual(connection_args["host"], "db.example.test")
        self.assertEqual(connection_args["port"], "5433")
        self.assertEqual(connection_args["database"], "diabetes_test")
        self.assertEqual(connection_args["user"], "app_user")
        self.assertEqual(connection_args["password"], "secret")

    @patch("database.initialize_database")
    @patch("database.get_connection")
    def test_save_patient_prediction_inserts_record(
        self,
        mock_get_connection,
        _mock_initialize_database
    ):
        fake_connection = FakeConnection()
        mock_get_connection.return_value = fake_connection
        values = {
            "pregnancies": 2.0,
            "glucose": 160.0,
            "blood_pressure": 80.0,
            "skin_thickness": 25.0,
            "insulin": 130.0,
            "bmi": 32.5,
            "diabetes_pedigree_function": 0.45,
            "age": 45.0,
        }

        record_id = save_patient_prediction("Amina", values, FakePrediction())

        self.assertEqual(record_id, 42)
        query, params = fake_connection.cursor_instance.queries[0]
        self.assertIn("INSERT INTO patient_predictions", query)
        self.assertEqual(params["patient_name"], "Amina")
        self.assertEqual(
            params["result"],
            "Risque eleve de diabete"
        )
        self.assertTrue(params["is_high_risk"])


if __name__ == "__main__":
    unittest.main()
