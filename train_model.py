import pandas as pd
import numpy as np
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix

from xgboost import XGBClassifier


# 1. Load dataset
data = pd.read_csv("diabetes.csv")

print("Dataset loaded successfully")
print("Dataset shape:", data.shape)
print(data.head())


# 2. Separate input data X and target y
X = data.drop("Outcome", axis=1)
y = data["Outcome"]


# 3. Replace impossible zero values with NaN
columns_with_zero = ["Glucose", "BloodPressure", "SkinThickness", "Insulin", "BMI"]

for column in columns_with_zero:
    X[column] = X[column].replace(0, np.nan)


# 4. Fill missing values with median
for column in columns_with_zero:
    X[column] = X[column].fillna(X[column].median())


# 5. Split data: 80% training, 20% testing
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

print("\nTraining rows:", X_train.shape[0])
print("Testing rows:", X_test.shape[0])


# 6. Scale the data
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)


# 7. Create the three required algorithms
models = {
    "Logistic Regression": LogisticRegression(max_iter=1000),
    "Random Forest": RandomForestClassifier(
        n_estimators=100,
        random_state=42
    ),
    "XGBoost": XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=3,
        random_state=42,
        eval_metric="logloss"
    )
}


# 8. Train and compare models
best_model = None
best_model_name = ""
best_accuracy = 0

for model_name, model in models.items():
    print("\n=================================")
    print("Training model:", model_name)
    print("=================================")

    model.fit(X_train_scaled, y_train)

    y_pred = model.predict(X_test_scaled)

    accuracy = accuracy_score(y_test, y_pred)

    print("Accuracy:", round(accuracy * 100, 2), "%")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    if accuracy > best_accuracy:
        best_accuracy = accuracy
        best_model = model
        best_model_name = model_name


# 9. Save the best model and scaler
joblib.dump(best_model, "diabetes_model.pkl")
joblib.dump(scaler, "scaler.pkl")

print("\n=================================")
print("Best model:", best_model_name)
print("Best accuracy:", round(best_accuracy * 100, 2), "%")
print("Saved model as diabetes_model.pkl")
print("Saved scaler as scaler.pkl")
print("=================================")