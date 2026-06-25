from flask import (
    Flask,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
import os

from database import list_patient_predictions, save_patient_prediction
from prediction import load_artifacts, parse_patient_form, predict_diabetes_risk
from translations import get_translation

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "diabetes-prediction-dev-secret")
model, scaler = load_artifacts()


@app.before_request
def load_language():
    g.language = session.get("language", "fr")
    if g.language not in {"fr", "ar"}:
        g.language = "fr"


@app.context_processor
def inject_language_helpers():
    return {
        "lang": g.language,
        "text_dir": "rtl" if g.language == "ar" else "ltr",
        "t": lambda key: get_translation(g.language, key),
    }


@app.route("/language/<language>")
def set_language(language):
    if language in {"fr", "ar"}:
        session["language"] = language

    next_url = request.args.get("next") or url_for("home")
    return redirect(next_url)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["GET", "POST"])
def predict():
    if request.method == "POST":
        patient_name, values, errors = parse_patient_form(request.form, g.language)

        if errors:
            return render_template(
                "predict.html",
                errors=errors,
                form_data=request.form
            ), 400

        prediction = predict_diabetes_risk(values, model, scaler, g.language)
        save_error = None
        saved_record_id = None

        try:
            saved_record_id = save_patient_prediction(
                patient_name,
                values,
                prediction
            )
        except Exception as exc:
            save_error = str(exc)

        return render_template(
            "result.html",
            patient_name=patient_name,
            values=values,
            result=prediction.label,
            probability=prediction.probability_percent,
            is_high_risk=prediction.is_high_risk,
            saved_record_id=saved_record_id,
            save_error=save_error
        )

    return render_template("predict.html", errors=[], form_data={})


@app.route("/patients")
def patients():
    records = []
    error = None

    try:
        records = list_patient_predictions()
    except Exception as exc:
        error = str(exc)

    return render_template("patients.html", records=records, error=error)


if __name__ == "__main__":
    app.run(debug=True)
