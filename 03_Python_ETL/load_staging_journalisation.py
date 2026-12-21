
import csv
from datetime import datetime
from pathlib import Path

import pyodbc


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

CSV_PATH = PROJECT_ROOT / "data" / "raw" / (
    "datasc-skills-vacancies-2025-2026.csv"
)

BATCH_SIZE = 5_000
DATABASE = "LuxJobMarketDW"
SERVER = "ELIASCO"

# Type de traitement enregistré dans ETLExecutionLog
PROCESS_TYPE = "Ingestion des données"

CONNECTION_STRING = (
    "DRIVER={ODBC Driver 18 for SQL Server};"
    f"SERVER={SERVER};"
    f"DATABASE={DATABASE};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)


# ============================================================
# SQL
# ============================================================

INSERT_SQL = """
INSERT INTO stg.VacancySkills (
    VacancyID,
    SkillName,
    SkillURI,
    PositionsRaw,
    MonthRaw,
    YearRaw,
    CantonRaw,
    OccupationCode,
    OccupationLabel,
    NaceCode,
    NaceLabel
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
"""

# Création du journal avec le type de traitement
INSERT_LOG_SQL = """
INSERT INTO dbo.ETLExecutionLog (
    StartedAt,
    ExecutionStatus,
    SourceFile,
    RowsRead,
    RowsInserted,
    TypeProcess
)
OUTPUT INSERTED.ExecutionId
VALUES (?, 'RUNNING', ?, 0, 0, ?);
"""

UPDATE_LOG_SQL = """
UPDATE dbo.ETLExecutionLog
SET
    CompletedAt = ?,
    ExecutionStatus = ?,
    RowsRead = ?,
    RowsInserted = ?,
    ErrorMessage = ?
WHERE ExecutionId = ?;
"""

COLUMNS = [
    "vacancy_id",
    "skill",
    "skill_uri",
    "positions",
    "month",
    "year",
    "canton",
    "occupation_code",
    "occupation_label",
    "nace_code",
    "nace_label",
]


# ============================================================
# FONCTION PRINCIPALE
# ============================================================

def main():

    connection = None
    cursor = None
    execution_id = None

    started_at = datetime.now()

    rows_read = 0
    rows_inserted = 0

    try:

        print("Connexion à SQL Server...")

        connection = pyodbc.connect(
            CONNECTION_STRING,
            timeout=30
        )

        cursor = connection.cursor()

        print("Connexion réussie.")

        # Création de l'entrée dans le journal ETL
        cursor.execute(
            INSERT_LOG_SQL,
            started_at,
            CSV_PATH.name,
            PROCESS_TYPE
        )

        execution_id = cursor.fetchone()[0]
        connection.commit()

        print(f"Exécution ETL enregistrée : {execution_id}")
        print(f"Type de traitement : {PROCESS_TYPE}")

        # Vérification du fichier CSV
        if not CSV_PATH.exists():
            raise FileNotFoundError(
                f"Fichier introuvable : {CSV_PATH}"
            )

        print(f"Fichier source : {CSV_PATH}")

        # Vérification de la table staging
        cursor.execute("""
            SELECT COUNT_BIG(*)
            FROM stg.VacancySkills;
        """)

        existing_rows = cursor.fetchone()[0]

        if existing_rows > 0:

            message = (
                f"Import annulé : la table contient déjà "
                f"{existing_rows:,} lignes."
            )

            cursor.execute(
                UPDATE_LOG_SQL,
                datetime.now(),
                "SKIPPED",
                0,
                0,
                message,
                execution_id
            )

            connection.commit()

            print(message)
            print("Aucun nouvel import effectué.")

            return

        # Préparation du chargement
        cursor.fast_executemany = True

        batch = []

        print("Début de l'import CSV...")

        with CSV_PATH.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as csv_file:

            reader = csv.DictReader(csv_file)

            missing = set(COLUMNS) - set(
                reader.fieldnames or []
            )

            if missing:
                raise ValueError(
                    f"Colonnes absentes du CSV : {sorted(missing)}"
                )

            for row in reader:

                rows_read += 1

                values = tuple(
                    row[column] if row[column] != "" else None
                    for column in COLUMNS
                )

                batch.append(values)

                if len(batch) >= BATCH_SIZE:

                    cursor.executemany(
                        INSERT_SQL,
                        batch
                    )

                    connection.commit()

                    rows_inserted += len(batch)
                    batch.clear()

                    print(
                        f"Lignes importées : "
                        f"{rows_inserted:,}"
                    )

            # Dernier lot
            if batch:

                cursor.executemany(
                    INSERT_SQL,
                    batch
                )

                connection.commit()

                rows_inserted += len(batch)

        # Enregistrement du succès
        cursor.execute(
            UPDATE_LOG_SQL,
            datetime.now(),
            "SUCCESS",
            rows_read,
            rows_inserted,
            None,
            execution_id
        )

        connection.commit()

        print("\nIMPORT TERMINE AVEC SUCCES")
        print(f"Lignes lues : {rows_read:,}")
        print(f"Lignes importées : {rows_inserted:,}")
        print(f"Type de traitement : {PROCESS_TYPE}")
        print(f"Exécution ETL : {execution_id}")

    except Exception as error:

        print(f"\nERREUR DURANT L'IMPORT : {error}")

        if connection is not None and execution_id is not None:

            try:

                connection.rollback()

                cursor.execute(
                    UPDATE_LOG_SQL,
                    datetime.now(),
                    "FAILED",
                    rows_read,
                    rows_inserted,
                    str(error)[:4000],
                    execution_id
                )

                connection.commit()

                print("Erreur enregistrée dans le journal ETL.")

            except Exception as log_error:

                print(
                    "Impossible de mettre à jour le journal : "
                    f"{log_error}"
                )

        raise

    finally:

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
