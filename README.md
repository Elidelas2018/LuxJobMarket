# LuxJobMarket — Luxembourg Job Market Intelligence

**Version de documentation / Documentation version:** 1.0  
**Langues / Languages:** Français | English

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

| Dossier | Contenu |
|---|---|
| `01_Documentation/` | Documentation, règles de qualité et schémas |
| `02_DataWarehouse_SQL/` | Scripts SQL de création et de chargement du Data Warehouse |
| `03_Python_ETL/` | Scripts Python d'analyse, de validation, de surveillance et de chargement |
| `04_PowerBI/` | Rapport Power BI principal |
| `05_Automatisation/` | Composants d'automatisation (publication après revue de sécurité) |
| `06_Data/geographic/` | Fichiers géographiques des cantons |
| `07_Assets/` | Ressources visuelles complémentaires |

### Technologies

- Microsoft SQL Server et T-SQL
- Python
- Power BI Desktop et DAX
- Power Automate Desktop
- PyInstaller pour la distribution de la passerelle Windows

### Prérequis

- Windows pour les scripts et composants d'automatisation concernés
- Python 3.x
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server
- Power BI Desktop
- Power Automate Desktop pour les flux locaux concernés

### Démarrage

1. Cloner le dépôt.
2. Créer un environnement virtuel Python.
3. Installer les dépendances après validation du fichier `requirements.txt`.
4. Configurer l'accès à SQL Server dans l'environnement local.
5. Télécharger la source ADEM depuis le portail officiel Open Data Luxembourg et la placer localement dans `data/raw/`.
6. Exécuter les scripts SQL dans l'ordre prévu par la documentation.
7. Ouvrir `04_PowerBI/LuxJobMarket_Analytics.pbix` dans Power BI Desktop et configurer les connexions.

**Important :** certains paramètres de connexion et chemins locaux doivent encore être externalisés. Cette préparation ne constitue pas encore une procédure d'installation entièrement validée.

### Données

Le fichier CSV ADEM n'est pas inclus dans ce dépôt. Il est volumineux et doit être téléchargé séparément depuis la source officielle. Les données locales, exports de diagnostic et fichiers générés sont exclus du dépôt.

### Automatisation et versions

La passerelle Windows sera distribuée au moyen de **GitHub Releases**, et non commise dans l'historique Git. Le code source correspondant sera publié après revue de sécurité et externalisation des paramètres propres à l'environnement.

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

| Folder | Contents |
|---|---|
| `01_Documentation/` | Documentation, data quality rules, and architecture diagrams |
| `02_DataWarehouse_SQL/` | SQL scripts for Data Warehouse creation and loading |
| `03_Python_ETL/` | Python scripts for analysis, validation, monitoring, and loading |
| `04_PowerBI/` | Main Power BI report |
| `05_Automatisation/` | Automation components (to be published after security review) |
| `06_Data/geographic/` | Canton geographic files |
| `07_Assets/` | Additional visual assets |

### Technology stack

- Microsoft SQL Server and T-SQL
- Python
- Power BI Desktop and DAX
- Power Automate Desktop
- PyInstaller for Windows gateway packaging

### Prerequisites

- Windows for the relevant scripts and automation components
- Python 3.x
- Microsoft SQL Server
- Microsoft ODBC Driver 18 for SQL Server
- Power BI Desktop
- Power Automate Desktop for the relevant local flows

### Getting started

1. Clone the repository.
2. Create a Python virtual environment.
3. Install dependencies after validating `requirements.txt`.
4. Configure the local SQL Server connection.
5. Download the ADEM source dataset from the official Luxembourg Open Data portal and place it locally in `data/raw/`.
6. Run the SQL scripts in the order specified by the documentation.
7. Open `04_PowerBI/LuxJobMarket_Analytics.pbix` in Power BI Desktop and configure its connections.

**Important:** some connection settings and local paths still need to be externalised. This initial preparation is not yet a fully validated installation procedure.

### Data

The ADEM CSV file is not included in this repository. It is large and must be downloaded separately from the official source. Local data, diagnostic exports, and generated files are excluded from the repository.

### Automation and releases

The Windows gateway will be distributed through **GitHub Releases**, rather than committed to Git history. Its source code will be published after a security review and after environment-specific settings have been externalised.

### Licence

No licence has been assigned yet. A licence should be selected before the repository is made public. Without an explicit licence, copyright remains reserved by default.

---

## Project status / État du projet

This repository is an initial publication preparation. Review `PUBLICATION_REVIEW.md` before making it public.  
Ce dépôt constitue une première préparation à la publication. Consulter `PUBLICATION_REVIEW.md` avant toute mise en ligne publique.
