# Installation et dépendances / Installation and dependencies

## 🇫🇷 Français

### Environnement Python

Les scripts Python du dépôt utilisent principalement la bibliothèque standard de Python. Les dépendances externes identifiées dans les imports des scripts ETL et de surveillance sont :

- `pyodbc` : connexion à Microsoft SQL Server via ODBC.
- `truststore` : intégration du magasin de certificats système pour les connexions HTTPS.

Les versions ci-dessous correspondent aux paquets présents dans l'environnement virtuel fourni avec l'archive d'origine. Elles constituent une base reproductible, mais doivent être testées dans un environnement propre avant une publication définitive.

### Prérequis système

- Windows 10 ou Windows 11.
- Python 3.13 (version de l'environnement d'origine ; une autre version doit être validée avant usage).
- Microsoft ODBC Driver 18 for SQL Server.
- Accès réseau au serveur SQL Server utilisé par l'installation.
- Power BI Desktop pour ouvrir le rapport.

### Créer l'environnement

Depuis la racine du dépôt :

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Pour préparer la compilation de la passerelle Windows :

```powershell
pip install -r requirements-build.txt
```

### Configuration SQL

Les scripts SQL et Python d'origine doivent être vérifiés et configurés pour l'environnement cible. Ne publiez jamais de mots de passe, chaînes de connexion réelles, jetons, identifiants ou chemins personnels.

Le fichier `.env.example` est un exemple documentaire. Les scripts actuels ne chargent pas tous automatiquement ces variables : la configuration doit être externalisée et testée avant de considérer le projet comme installable sur une autre machine.

### Power BI

Ouvrir `04_PowerBI/LuxJobMarket_Analytics.pbix` avec Power BI Desktop. Le rapport V0 est conservé dans `04_PowerBI/Archive/` à titre d'archive historique. Vérifier les sources, chemins, identifiants et données intégrées avant toute diffusion publique.

## 🇬🇧 English

### Python environment

The repository's Python scripts mainly use the Python standard library. The external dependencies identified in the ETL and monitoring script imports are:

- `pyodbc`: connectivity to Microsoft SQL Server through ODBC.
- `truststore`: integration with the system certificate store for HTTPS connections.

The versions below match packages found in the original virtual environment archive. They provide a reproducibility baseline, but must be tested in a clean environment before final publication.

### System prerequisites

- Windows 10 or Windows 11.
- Python 3.13 (the original environment version; other versions must be validated before use).
- Microsoft ODBC Driver 18 for SQL Server.
- Network access to the SQL Server instance used by the installation.
- Power BI Desktop to open the report.

### Create the environment

From the repository root:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

To prepare the Windows gateway build environment:

```powershell
pip install -r requirements-build.txt
```

### SQL configuration

The original SQL and Python scripts must be reviewed and configured for the target environment. Never publish passwords, real connection strings, tokens, identifiers, or personal file paths.

The `.env.example` file is documentation only. Not all current scripts automatically load these variables: configuration must be externalised and tested before the project can be considered installable on another machine.

### Power BI

Open `04_PowerBI/LuxJobMarket_Analytics.pbix` in Power BI Desktop. The V0 report is retained under `04_PowerBI/Archive/` as a historical archive. Review data sources, paths, credentials, and embedded data before any public distribution.
