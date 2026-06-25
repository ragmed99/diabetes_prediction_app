# Application de prediction du diabete / تطبيق توقع السكري

Application Flask bilingue francais/arabe pour estimer le risque de diabete a
partir des donnees medicales du patient.

تطبيق Flask بالفرنسية والعربية لتقدير خطر السكري اعتمادا على بيانات المريض.

## Fonctionnalites / المزايا

- Formulaire bilingue pour les donnees patient
- Switch de langue FR/AR dans la navigation
- Sauvegarde des predictions dans PostgreSQL
- Page des dossiers patients recents
- Validation claire des champs
- Tests avec la bibliotheque standard Python

## Installation / التثبيت

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Lancer l'application / تشغيل التطبيق

```bash
python app.py
```

Ouvrez `http://127.0.0.1:5000`.

Utilisez les boutons `FR` et `AR` en haut de page pour changer la langue.
Le choix reste actif pendant la session.

## Lancer les tests / تشغيل الاختبارات

```bash
python -m unittest -v
```

## Base de donnees / قاعدة البيانات

`database.py` lit ces variables d'environnement, avec des valeurs locales par defaut:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
- `SECRET_KEY` pour la session Flask

Exemple:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=diabetes_db
export DB_USER=test
export DB_PASSWORD=test123
export SECRET_KEY=change-me
```

L'application cree automatiquement cette table lors de la sauvegarde ou de
l'affichage des dossiers:

```sql
patient_predictions
```

Les dossiers sauvegardes sont disponibles ici:

```text
http://127.0.0.1:5000/patients
```

Si PostgreSQL n'est pas lance, la prediction fonctionne encore, mais la page de
resultat affiche un avertissement de sauvegarde.

## Entrainement du modele / تدريب النموذج

Pour reentrainer le modele et regenerer `diabetes_model.pkl` et `scaler.pkl`:

```bash
python train_model.py
```
