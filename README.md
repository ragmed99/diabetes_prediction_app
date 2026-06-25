# Application de prediction du diabete

Application Flask en francais/arabe qui estime le risque de diabete a partir
des donnees medicales d'un patient. Les predictions peuvent etre sauvegardees
dans une base PostgreSQL.

## Ce que fait l'application

- Affiche un formulaire patient.
- Calcule une prediction avec un modele deja entraine.
- Affiche le resultat et le pourcentage de risque.
- Sauvegarde les predictions dans PostgreSQL.
- Affiche les dossiers recents sur `/patients`.
- Permet de changer la langue de l'interface entre francais et arabe.

## Prerequis

Avant de lancer le projet, installer:

- Python 3.10 ou plus recent
- PostgreSQL
- Git, si le projet est telecharge avec `git clone`

## 1. Recuperer le projet

Avec Git:

```bash
git clone <URL_DU_PROJET>
cd diabetes_prediction_app
```

Ou bien telecharger le projet en ZIP, l'extraire, puis ouvrir un terminal dans
le dossier `diabetes_prediction_app`.

## 2. Creer l'environnement Python

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Sur Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 3. Installer et preparer PostgreSQL

Demarrer PostgreSQL, puis ouvrir un terminal PostgreSQL.

Sur Linux, on peut souvent utiliser:

```bash
sudo -u postgres psql
```

Dans PostgreSQL, creer un utilisateur et une base de donnees:

```sql
CREATE USER test WITH PASSWORD 'test123';
CREATE DATABASE diabetes_db OWNER test;
GRANT ALL PRIVILEGES ON DATABASE diabetes_db TO test;
```

Quitter PostgreSQL:

```sql
\q
```

Ces valeurs correspondent aux valeurs par defaut utilisees par le projet:

- base de donnees: `diabetes_db`
- utilisateur: `test`
- mot de passe: `test123`
- hote: `localhost`
- port: `5432`

## 4. Creer la table des predictions

L'application cree automatiquement la table au moment de sauvegarder ou
d'afficher les dossiers patients.

Si vous voulez la creer manuellement, connectez-vous a la base:

```bash
psql -h localhost -p 5432 -U test -d diabetes_db
```

Puis executez:

```sql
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
```

## 5. Configurer les variables d'environnement

Si vous avez utilise les valeurs par defaut ci-dessus, cette etape est
facultative.

Pour configurer explicitement la connexion:

```bash
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=diabetes_db
export DB_USER=test
export DB_PASSWORD=test123
export SECRET_KEY=change-me
```

Sur Windows PowerShell:

```powershell
$env:DB_HOST="localhost"
$env:DB_PORT="5432"
$env:DB_NAME="diabetes_db"
$env:DB_USER="test"
$env:DB_PASSWORD="test123"
$env:SECRET_KEY="change-me"
```

## 6. Lancer l'application

```bash
python app.py
```

Ouvrir ensuite:

```text
http://127.0.0.1:5000
```

Page des dossiers patients sauvegardes:

```text
http://127.0.0.1:5000/patients
```

Si PostgreSQL n'est pas lance ou si les identifiants sont incorrects, la
prediction fonctionne encore, mais la sauvegarde et la page des dossiers
patients afficheront une erreur.

## 7. Lancer les tests

```bash
python -m unittest -v
```

## 8. Reentrainer le modele

Le projet contient deja `diabetes_model.pkl` et `scaler.pkl`.

Pour reentrainer le modele a partir de `diabetes.csv`:

```bash
python train_model.py
```

## Probleme frequent: connexion PostgreSQL refusee

Verifier que:

- PostgreSQL est installe et demarre.
- La base `diabetes_db` existe.
- L'utilisateur `test` existe.
- Le mot de passe est bien `test123`, sauf si vous avez configure une autre
  valeur dans `DB_PASSWORD`.
- Le port PostgreSQL est bien `5432`.
