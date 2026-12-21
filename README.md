# LuxJobMarket — Luxembourg Job Market Intelligence

**Documentation version / Version de documentation:** 1.1  
**Languages / Langues:** Français | English

---

## 🇫🇷 Français

### Présentation

**LuxJobMarket** est un projet de Business Intelligence consacré à l'analyse du marché de l'emploi au Luxembourg à partir de données publiques de l'Agence pour le développement de l'emploi (ADEM).

Le projet met en œuvre une chaîne analytique combinant contrôle et préparation des données, entrepôt de données SQL Server, scripts Python, automatisation et visualisation avec Power BI.

### Objectifs

- Structurer les données ADEM dans un Data Warehouse SQL Server.
- Contrôler la qualité et détecter les anomalies des données.
- Suivre les chargements et la disponibilité des publications de la source.
- Analyser les offres, compétences, métiers, secteurs et cantons dans Power BI.
- Automatiser certaines opérations ETL et de surveillance au moyen de scripts Python et de composants d'automatisation locale.

### Architecture du dépôt

```text
LuxJobMarket/
│
├── README.md
├── .gitignore
├── .gitattributes
├── .env.example
├── requirements.txt
├── requirements-build.txt
├── requirements.in                 # fichier de dépendances de travail, à maintenir si utilisé
├── PUBLICATION_REVIEW.md
│
├── 01_Documentation/
│   ├── data_quality_rules.md
│   ├── Installation_et_dependances.md
│   ├── Modèle de données LUXJOBMARKET.png
│   ├── Schéma en étoile LuxJobMarket.png
│   └── Schéma en étoile LuxJobMarket en français.png
│
├── 02_DataWarehouse_SQL/
│   ├── 01_create_database.sql
│   ├── 02_create_schema.sql
│   ├── 03_create_tables.sql
│   ├── 04_create_staging.sql
│   ├── 05_load_dimensions.sql
│   ├── 06_load_fact.sql
│   ├── 07_dbo.ETLExecutionLog.sql
│   ├── 08_create_security_users.sql
│   └── 09_create_ADEMPublicationMonitor.sql
│
├── 03_Python_ETL/
│   ├── analyze_context_statistics.py
│   ├── analyze_quality.py
│   ├── analyze_vacancy_identity.py
│   ├── check_adem_publication.py
│   ├── diagnose_anomalies.py
│   ├── inspect_source.py
│   ├── investigate_contexts.py
│   ├── load_staging_journalisation.py
│   └── validate_duplicates.py
│
├── 04_PowerBI/
│   ├── LuxJobMarket_Analytics.pbix
│   ├── README.md
│   └── Archive/
│       └── LuxJobMarket_Analytics_V0.pbix
│
├── 05_Automatisation/
│   ├── local_gateway.py
│   ├── Compiler_LuxJobMarket_Gateway.bat
│   └── README_Automatisation.md
│
├── 06_Data/
│   └── geographic/
│       ├── cantons-lux-2026.geojson
│       └── cantons-lux-2026.topojson
│
└── 07_Assets/                      # ressources visuelles à ajouter
```

**Note :** cette arborescence décrit la structure cible après intégration des lots. Les dossiers vides ne sont pas suivis par Git. La passerelle et les scripts d'automatisation ne doivent être publiés qu'après revue de sécurité. L'exécutable Windows sera distribué dans GitHub Releases.

### Technologies

- Microsoft SQL Server et T-SQL
- Python
- Power BI Desktop et DAX
- Power Automate Desktop
- PyInstaller pour la distribution de la passerelle Windows

### Prérequis

- Windows pour les scripts et composants d'automatisation concernés
- Python 3.13 (version de l'environnement d'origine, à valider dans un environnement propre)
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server
- Power BI Desktop
- Power Automate Desktop pour les flux locaux concernés

### Démarrage

1. Cloner le dépôt.
2. Créer un environnement virtuel Python.
3. Installer les dépendances d'exécution avec `pip install -r requirements.txt`.
4. Pour compiler la passerelle, installer les dépendances de construction avec `pip install -r requirements-build.txt`.
5. Configurer l'accès à SQL Server et les paramètres de la passerelle dans l'environnement local, sans publier de secrets.
6. Télécharger la source ADEM depuis le portail officiel Open Data Luxembourg et la placer localement dans `data/raw/` (ce dossier local n'est pas versionné).
7. Exécuter les scripts SQL dans l'ordre prévu par la documentation.
8. Ouvrir `04_PowerBI/LuxJobMarket_Analytics.pbix` dans Power BI Desktop et configurer les connexions.

**Important :** certains paramètres de connexion et chemins locaux doivent encore être externalisés et testés. Le guide d'installation décrit les prérequis, mais l'installation sur une autre machine doit être validée avant de présenter le projet comme entièrement reproductible.

### Données

Le fichier CSV ADEM n'est pas inclus dans ce dépôt. Il est volumineux et doit être téléchargé séparément depuis la source officielle. Les données locales, exports de diagnostic et fichiers générés sont exclus du dépôt.

### Power BI et automatisation

`LuxJobMarket_Analytics.pbix` est le rapport principal. La version V0 est conservée dans `04_PowerBI/Archive/` à titre historique.

La passerelle Windows sera distribuée au moyen de **GitHub Releases**, et non commise dans l'historique Git. Le code source correspondant se trouve dans `05_Automatisation/` après revue de sécurité. Les URI de flux et jetons doivent être fournis par configuration locale.

### Licence

Aucune licence n'a encore été attribuée. Une licence devra être choisie avant la publication publique. En l'absence de licence explicite, les droits d'auteur restent réservés par défaut.

---

## 🇬🇧 English

### Overview

**LuxJobMarket** is a Business Intelligence project focused on analysing the Luxembourg labour market using public data from the Luxembourg Employment Development Agency (ADEM).

The project implements an analytics workflow combining data validation and preparation, a SQL Server Data Warehouse, Python scripts, automation, and Power BI reporting.

### Objectives

- Structure ADEM data in a SQL Server Data Warehouse.
- Validate data quality and identify anomalies.
- Monitor data loads and the availability of source publications.
- Analyse job vacancies, skills, occupations, industries, and cantons in Power BI.
- Automate selected ETL and monitoring operations using Python scripts and local automation components.

### Repository structure

```text
LuxJobMarket/
│
├── README.md
├── .gitignore
├── .gitattributes
├── .env.example
├── requirements.txt
├── requirements-build.txt
├── requirements.in                 # working dependency input, if maintained
├── PUBLICATION_REVIEW.md
├── CONTENTS_PREPARED.txt
│
├── 01_Documentation/
│   ├── data_quality_rules.md
│   ├── Installation_et_dependances.md
│   ├── Modèle de données LUXJOBMARKET.png
│   ├── Schéma en étoile LuxJobMarket.png
│   └── Schéma en étoile LuxJobMarket en français.png
│
├── 02_DataWarehouse_SQL/
│   └── SQL creation and loading scripts
│
├── 03_Python_ETL/
│   └── Python data analysis, validation, monitoring and loading scripts
│
├── 04_PowerBI/
│   ├── LuxJobMarket_Analytics.pbix
│   ├── README.md
│   └── Archive/
│       └── LuxJobMarket_Analytics_V0.pbix
│
├── 05_Automatisation/
│   ├── local_gateway.py
│   ├── Compiler_LuxJobMarket_Gateway.bat
│   └── README_Automatisation.md
│
├── 06_Data/
│   └── geographic/
│       ├── cantons-lux-2026.geojson
│       └── cantons-lux-2026.topojson
│
└── 07_Assets/                      # visual assets to be added
```

**Note:** this tree describes the target structure after the planned lots have been integrated. Git does not track empty folders. The gateway and automation scripts must only be published after a security review. The Windows executable will be distributed through GitHub Releases.

### Technology stack

- Microsoft SQL Server and T-SQL
- Python
- Power BI Desktop and DAX
- Power Automate Desktop
- PyInstaller for Windows gateway packaging

### Prerequisites

- Windows for the relevant scripts and automation components
- Python 3.13 (the original environment version; validate in a clean environment)
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server
- Power BI Desktop
- Power Automate Desktop for the relevant local flows

### Getting started

1. Clone the repository.
2. Create a Python virtual environment.
3. Install runtime dependencies with `pip install -r requirements.txt`.
4. To build the gateway, install build dependencies with `pip install -r requirements-build.txt`.
5. Configure SQL Server access and gateway settings locally, without publishing secrets.
6. Download the ADEM source dataset from the official Luxembourg Open Data portal and place it locally in `data/raw/` (this local folder is not versioned).
7. Run the SQL scripts in the order specified by the documentation.
8. Open `04_PowerBI/LuxJobMarket_Analytics.pbix` in Power BI Desktop and configure its connections.

**Important:** some connection settings and local paths still need to be externalised and tested. The installation guide documents prerequisites, but installation on another machine must be validated before the project can be described as fully reproducible.

### Data

The ADEM CSV file is not included in this repository. It is large and must be downloaded separately from the official source. Local data, diagnostic exports, and generated files are excluded from the repository.

### Power BI and automation

`LuxJobMarket_Analytics.pbix` is the main report. The V0 version is retained under `04_PowerBI/Archive/` for historical reference.

The Windows gateway will be distributed through **GitHub Releases**, rather than committed to Git history. Its source code is located in `05_Automatisation/` after security review. Flow URIs and tokens must be supplied through local configuration.

### Licence

No licence has been assigned yet. A licence should be selected before the repository is made public. Without an explicit licence, copyright remains reserved by default.

---

## Project status / État du projet

This repository is being prepared for public release. Review `PUBLICATION_REVIEW.md` before making it public.  
Ce dépôt est en cours de préparation pour une publication publique. Consulter `PUBLICATION_REVIEW.md` avant toute mise en ligne.
