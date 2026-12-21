# Automatisation LuxJobMarket / LuxJobMarket Automation

## 🇫🇷 Français

### Rôle

`local_gateway.py` expose un petit serveur HTTP limité à `127.0.0.1`. Il présente des pages de confirmation locales pour deux actions Power Automate Desktop indépendantes :

- lancer l'ingestion ETL ;
- lancer la surveillance des publications ADEM.

Les flux PAD appellent ensuite les routes de callback pour libérer leurs verrous respectifs à la fin du traitement.

### Configuration requise

La passerelle ne contient plus les URI de flux ni les jetons de callback en dur. Avant de la lancer, définissez les quatre variables d'environnement Windows suivantes :

| Variable | Valeur attendue |
|---|---|
| `LUXJOBMARKET_ETL_FLOW_URL` | URI de lancement du flux PAD ETL |
| `LUXJOBMARKET_ADEM_FLOW_URL` | URI de lancement du flux PAD de surveillance ADEM |
| `LUXJOBMARKET_ETL_CALLBACK_TOKEN` | Jeton secret utilisé par le flux ETL pour son callback |
| `LUXJOBMARKET_ADEM_CALLBACK_TOKEN` | Jeton secret utilisé par le flux ADEM pour son callback |

Une valeur d'exemple est fournie dans le fichier `.env.example` à la racine du dépôt. Ce fichier est documentaire : le programme lit les variables d'environnement Windows, pas le fichier `.env`.

**Important :** les jetons configurés dans Windows doivent correspondre exactement aux jetons envoyés par les actions HTTP de callback dans Power Automate Desktop. Ne réutilisez pas les valeurs d'exemple. Utilisez des secrets aléatoires distincts et ne les publiez jamais dans Git.

### Routes locales

| Méthode | Route | Fonction |
|---|---|---|
| GET | `/run-etl` | Affiche la confirmation de lancement ETL |
| POST | `/confirm-etl` | Vérifie la confirmation puis ouvre le flux ETL |
| POST | `/etl-complete` | Vérifie le jeton ETL et libère le verrou ETL |
| GET | `/run-adem-check` | Affiche la confirmation de surveillance ADEM |
| POST | `/confirm-adem-check` | Vérifie la confirmation puis ouvre le flux ADEM |
| POST | `/adem-check-complete` | Vérifie le jeton ADEM et libère le verrou ADEM |

Les callbacks doivent envoyer le jeton dans l'en-tête HTTP `X-LuxJobMarket-Token`.

### Démarrage depuis Python

Depuis la racine du projet, activez votre environnement virtuel puis lancez :

```powershell
python .\05_Automatisation\local_gateway.py
```

La passerelle écoute par défaut sur `http://127.0.0.1:8765`. Le port peut être changé avec `LUXJOBMARKET_GATEWAY_PORT`.

### Compilation Windows

Le script `Compiler_LuxJobMarket_Gateway.bat` attend un environnement `.venv` à la racine du projet et PyInstaller installé dans cet environnement.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
```

Puis exécutez le fichier BAT. Le binaire sera généré dans `05_Automatisation/dist/`. Les dossiers `build/`, `dist/` et les exécutables ne doivent pas être commités dans Git ; le fichier EXE validé sera publié dans une GitHub Release.

### Contrôles à effectuer avant usage

- Mettre à jour les deux URI de lancement PAD dans les variables d'environnement.
- Définir deux jetons de callback distincts et synchroniser les valeurs avec les flux PAD.
- Tester chaque action sur l'ordinateur local.
- Vérifier que chaque flux appelle bien sa route de callback en cas de succès et prévoir un traitement d'erreur si le flux échoue.
- Ne pas exposer le serveur au réseau : il est conçu pour l'accès local uniquement.

## 🇬🇧 English

### Purpose

`local_gateway.py` runs a small HTTP server bound to `127.0.0.1`. It provides local confirmation pages for two independent Power Automate Desktop actions:

- start the ETL ingestion process;
- start ADEM publication monitoring.

The PAD flows then call the callback endpoints to release their respective locks when processing finishes.

### Required configuration

The gateway no longer hardcodes flow launch URIs or callback tokens. Before starting it, define these four Windows environment variables:

| Variable | Expected value |
|---|---|
| `LUXJOBMARKET_ETL_FLOW_URL` | PAD ETL flow launch URI |
| `LUXJOBMARKET_ADEM_FLOW_URL` | PAD ADEM monitoring flow launch URI |
| `LUXJOBMARKET_ETL_CALLBACK_TOKEN` | Secret token used by the ETL flow callback |
| `LUXJOBMARKET_ADEM_CALLBACK_TOKEN` | Secret token used by the ADEM flow callback |

Example placeholders are documented in the repository-root `.env.example`. That file is documentation only: the application reads Windows environment variables, not a `.env` file.

**Important:** tokens configured in Windows must exactly match the tokens sent by the HTTP callback actions in Power Automate Desktop. Do not use the example values. Generate separate random secrets and never commit them to Git.

### Local endpoints

| Method | Route | Purpose |
|---|---|---|
| GET | `/run-etl` | Displays ETL launch confirmation |
| POST | `/confirm-etl` | Validates confirmation and opens the ETL flow |
| POST | `/etl-complete` | Validates the ETL token and releases the ETL lock |
| GET | `/run-adem-check` | Displays ADEM monitoring confirmation |
| POST | `/confirm-adem-check` | Validates confirmation and opens the ADEM flow |
| POST | `/adem-check-complete` | Validates the ADEM token and releases the ADEM lock |

Callback requests must send the token in the `X-LuxJobMarket-Token` HTTP header.

### Run with Python

From the project root, activate your virtual environment and run:

```powershell
python .\05_Automatisation\local_gateway.py
```

By default, the gateway listens on `http://127.0.0.1:8765`. The port can be changed using `LUXJOBMARKET_GATEWAY_PORT`.

### Build for Windows

`Compiler_LuxJobMarket_Gateway.bat` expects a `.venv` environment at the project root and PyInstaller installed in that environment.

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
```

Then run the BAT file. The executable is generated under `05_Automatisation/dist/`. Do not commit `build/`, `dist/`, or executables to Git; publish the validated EXE through a GitHub Release.

### Pre-use checks

- Update both PAD launch URIs in the Windows environment variables.
- Set two distinct callback tokens and synchronise them with the PAD flows.
- Test both actions locally.
- Verify that each flow calls its callback endpoint on success, and define error handling if a flow fails.
- Do not expose the server to the network; it is designed for local access only.
