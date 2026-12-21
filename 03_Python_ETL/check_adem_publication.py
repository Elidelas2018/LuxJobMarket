import truststore
truststore.inject_into_ssl()
import json
import re
import urllib.request
from datetime import datetime
from pathlib import Path

import pyodbc


# ============================================================
# CONFIGURATION
# ============================================================

DATABASE = "LuxJobMarketDW"
SERVER = "ELIASCO"

DATASET_SLUG = "skills-required-in-adem-job-vacancies"

DATASET_ID = "e570a902-58e1-4ddd-82d3-3fec235ceeab"

SOURCE_FILE = "datasc-skills-vacancies-2025-2026.csv"

API_URL = (
    "https://data.public.lu/api/1/datasets/"
    f"{DATASET_SLUG}/"
)

PROCESS_TYPE = "Surveillance publication ADEM"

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

INSERT_LOG_SQL = """
INSERT INTO dbo.ETLExecutionLog
(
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

UPDATE_CHECK_SQL = """
UPDATE dbo.ADEMPublicationMonitor
SET LastCheckedAt = ?
WHERE DatasetId = ?
  AND FileMD5 = ?;
"""

INSERT_PUBLICATION_SQL = """
INSERT INTO dbo.ADEMPublicationMonitor
(
    DatasetId,
    DatasetTitle,
    SourceFile,
    ResourceUrl,
    StableUrl,
    PublishedAt,
    FileMD5,
    FileSizeBytes,
    FirstDetectedAt,
    LastCheckedAt,
    PublicationStatus
)
VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'A_INTEGRER');
"""

CHECK_PUBLICATION_SQL = """
SELECT COUNT(*)
FROM dbo.ADEMPublicationMonitor
WHERE DatasetId = ?
  AND FileMD5 = ?;
"""


# ============================================================
# FONCTIONS UTILITAIRES
# ============================================================

def get_api_metadata():

    print("Interrogation du portail Open Data Luxembourg...")

    request = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "LuxJobMarket-AD E M-Monitor/1.0",
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=30
    ) as response:

        return json.loads(
            response.read().decode("utf-8")
        )


def get_resource_id(resource):

    resource_id = resource.get("id")

    if resource_id:
        return str(resource_id)

    permalink = resource.get("permalink") or ""

    match = re.search(
        r"/datasets/r/([0-9a-f-]{36})",
        permalink,
        re.IGNORECASE
    )

    if match:
        return match.group(1)

    raise ValueError(
        "Identifiant de ressource introuvable."
    )


def get_resource_md5(resource):

    md5 = resource.get("md5")

    if not md5:
        checksum = resource.get("checksum")

        if isinstance(checksum, dict):
            md5 = checksum.get("value")

        elif isinstance(checksum, str):
            md5 = checksum

    if not md5:
        raise ValueError(
            "Empreinte MD5 absente des métadonnées."
        )

    return str(md5).lower()


def get_resource_date(resource, dataset):

    value = (
        resource.get("modified")
        or resource.get("last_modified")
        or dataset.get("last_modified")
        or dataset.get("created_at")
    )

    if not value:
        return None

    if isinstance(value, datetime):
        return value

    return datetime.fromisoformat(
        str(value).replace("Z", "+00:00")
    ).replace(tzinfo=None)



def find_target_resource(dataset):

    resources = dataset.get("resources", [])

    for resource in resources:

        # Identification stable par ID de ressource
        if resource.get("id") == DATASET_ID:
            return resource

        # Vérification complémentaire par nom du fichier
        url = resource.get("url") or ""
        filename = url.split("/")[-1]

        if filename == SOURCE_FILE:
            return resource

    raise ValueError(
        f"Ressource ADEM introuvable : {DATASET_ID}"
    )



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

        print("=" * 55)
        print("LUXJOBMARKET - SURVEILLANCE PUBLICATION ADEM")
        print("=" * 55)

        # Connexion SQL Server
        connection = pyodbc.connect(
            CONNECTION_STRING,
            timeout=30
        )

        cursor = connection.cursor()

        # Démarrage de la journalisation ETL
        cursor.execute(
            INSERT_LOG_SQL,
            started_at,
            SOURCE_FILE,
            PROCESS_TYPE
        )

        execution_id = cursor.fetchone()[0]
        connection.commit()

        print(f"ExecutionId : {execution_id}")

        # Récupération des métadonnées
        dataset = get_api_metadata()

        rows_read = 1

        resource = find_target_resource(dataset)

        resource_id = get_resource_id(resource)
        md5 = get_resource_md5(resource)

        resource_title = (
            dataset.get("title")
            or "Skills required in ADEM job vacancies"
        )

        resource_url = resource.get("url")

        stable_url = (
            resource.get("permalink")
            or f"https://data.public.lu/fr/datasets/r/{resource_id}"
        )

        published_at = get_resource_date(
            resource,
            dataset
        )

        file_size = resource.get("filesize")

        if file_size is not None:
            file_size = int(file_size)

        checked_at = datetime.now()

        print(f"Fichier : {SOURCE_FILE}")
        print(f"MD5 détecté : {md5}")
        print(f"Identifiant ressource : {resource_id}")

        # Vérification de l'existence de la version
        cursor.execute(
            CHECK_PUBLICATION_SQL,
            resource_id,
            md5
        )

        exists = cursor.fetchone()[0] > 0

        if exists:

            cursor.execute(
                UPDATE_CHECK_SQL,
                checked_at,
                resource_id,
                md5
            )

            connection.commit()

            print("\nAUCUNE NOUVELLE PUBLICATION")
            print("La version connue est toujours disponible.")

            status = "SUCCESS"
            message = "Vérification terminée : aucune nouvelle publication."

        else:

            # Enregistrement d'une nouvelle version
            cursor.execute(
                INSERT_PUBLICATION_SQL,
                resource_id,
                resource_title,
                SOURCE_FILE,
                resource_url,
                stable_url,
                published_at,
                md5,
                file_size,
                checked_at,
                checked_at
            )

            connection.commit()

            rows_inserted = 1

            print("\nNOUVELLE PUBLICATION DETECTEE")
            print(f"Nouvelle empreinte : {md5}")
            print("Statut : A_INTEGRER")

            status = "SUCCESS"
            message = (
                "Nouvelle publication ADEM détectée. "
                "En attente de téléchargement et d'intégration."
            )

        # Mise à jour du journal ETL
        cursor.execute(
            UPDATE_LOG_SQL,
            datetime.now(),
            status,
            rows_read,
            rows_inserted,
            message,
            execution_id
        )

        connection.commit()

        print("\nSURVEILLANCE TERMINEE")
        print(f"Exécution ETL : {execution_id}")

    except Exception as error:

        print(f"\nERREUR DE SURVEILLANCE : {error}")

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

                print("Erreur enregistrée dans ETLExecutionLog.")

            except Exception as log_error:

                print(
                    f"Erreur de journalisation : {log_error}"
                )

        raise

    finally:

        if connection is not None:
            connection.close()


if __name__ == "__main__":
    main()
