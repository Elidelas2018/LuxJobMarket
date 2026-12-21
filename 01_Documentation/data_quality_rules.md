# LuxJobMarket — Référentiel de qualité des données / Data Quality Reference

**Version :** 1.0  
**Date :** 22 octobre 2026  
**Source / Source file:** `datasc-skills-vacancies-2025-2026.csv`

---

## 🇫🇷 Français

### 1. Objectif

Ce document définit les contrôles de qualité appliqués aux données du marché de l'emploi luxembourgeois avant leur chargement dans le Data Warehouse LuxJobMarket.

Les données brutes sont conservées afin de garantir la traçabilité. Les corrections et exclusions éventuelles sont réalisées dans les couches de préparation ou d'analyse.

### 2. Profil de la source

- Nombre de lignes : 545 357
- Identifiants `vacancy_id` distincts : 49 352
- Compétences distinctes (`skill_uri`) : 3 493
- Codes métiers distincts (`occupation_code`) : 389
- Codes NACE distincts (`nace_code`) : 18
- Périodes présentes : 2025 et 2026

### 3. Règles de qualité

| ID | Contrôle | Résultat initial | Traitement prévu |
|---|---|---|---|
| DQ-001 | Lignes entièrement identiques | 18 350 occurrences excédentaires | Déduplication dans la couche préparée, avec traçabilité |
| DQ-002 | Identifiants associés à plusieurs contextes | 682 identifiants, soit 1,38 % | Signalement et investigation ; aucune suppression automatique |
| DQ-003 | Champs manquants | Plusieurs champs concernés | Gestion explicite des valeurs inconnues et suivi des enregistrements |
| DQ-004 | Répétition des paires `vacancy_id + skill_uri` | 18 988 occurrences excédentaires | Contrôle des associations selon le grain métier défini |
| DQ-005 | Validité de `positions` | Aucune valeur non entière détectée | Vérification du caractère numérique et strictement positif |

### 4. Valeurs manquantes observées

- `skill` : 4 575
- `skill_uri` : 4 575
- `nace_code` : 6 104
- `nace_label` : 6 104
- `canton` : 599

Les valeurs manquantes ne sont pas remplacées par des valeurs inventées. Les traitements doivent distinguer les informations inconnues des informations réellement absentes dans la source.

### 5. Décisions d'architecture

1. Conserver le fichier brut sans modification.
2. Ne pas utiliser `vacancy_id` seul comme clé primaire du Data Warehouse avant validation du grain métier.
3. Utiliser des clés techniques pour les entités de l'entrepôt.
4. Tracer les lignes supprimées, rejetées ou mises en quarantaine.
5. Exécuter les contrôles de qualité à chaque chargement.
6. Ne pas assimiler un contexte différent à une erreur certaine sans investigation complémentaire.

### 6. Limites connues

Les statistiques initiales décrivent le fichier analysé. Elles ne prouvent pas à elles seules que les identifiants réutilisés correspondent à des offres distinctes.

Les règles devront être ajustées si la documentation officielle de la source ou les tests du pipeline apportent de nouvelles informations.

### 7. Statut

**Statut :** diagnostic initial terminé ; règles documentées ; implémentation des contrôles à réaliser dans le pipeline Python/SQL Server.

---

## 🇬🇧 English

### 1. Purpose

This document defines the data quality checks applied to Luxembourg labour-market data before loading it into the LuxJobMarket Data Warehouse.

Raw data is retained to support traceability. Any corrections or exclusions are performed in the preparation or analytics layers.

### 2. Source profile

- Number of rows: 545,357
- Distinct `vacancy_id` values: 49,352
- Distinct skills (`skill_uri`): 3,493
- Distinct occupation codes (`occupation_code`): 389
- Distinct NACE codes (`nace_code`): 18
- Available periods: 2025 and 2026

### 3. Data quality rules

| ID | Check | Initial result | Planned treatment |
|---|---|---|---|
| DQ-001 | Fully identical rows | 18,350 excess occurrences | Deduplicate in the prepared layer, while preserving traceability |
| DQ-002 | Identifiers associated with multiple contexts | 682 identifiers, or 1.38% | Flag and investigate; no automatic deletion |
| DQ-003 | Missing fields | Several fields affected | Handle unknown values explicitly and track affected records |
| DQ-004 | Repeated `vacancy_id + skill_uri` pairs | 18,988 excess occurrences | Validate associations against the defined business grain |
| DQ-005 | `positions` validity | No non-integer values detected | Check that values are numeric and strictly positive |

### 4. Observed missing values

- `skill`: 4,575
- `skill_uri`: 4,575
- `nace_code`: 6,104
- `nace_label`: 6,104
- `canton`: 599

Missing values must not be replaced with invented values. Processing should distinguish unknown information from information that is genuinely absent in the source.

### 5. Architecture decisions

1. Preserve the raw source file without modification.
2. Do not use `vacancy_id` alone as the Data Warehouse primary key until the business grain has been validated.
3. Use surrogate keys for warehouse entities.
4. Track deleted, rejected, or quarantined rows.
5. Run data quality checks during every load.
6. Do not treat a different context as a confirmed error without further investigation.

### 6. Known limitations

The initial statistics describe the analysed file. By themselves, they do not prove that reused identifiers correspond to distinct job vacancies.

The rules should be adjusted if official source documentation or pipeline tests provide additional evidence.

### 7. Status

**Status:** initial assessment completed; rules documented; implementation of the checks remains to be completed in the Python/SQL Server pipeline.
