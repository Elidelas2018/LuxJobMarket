
from pathlib import Path
import csv
import hashlib
from collections import Counter, defaultdict

PROJECT_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "datasc-skills-vacancies-2025-2026.csv"
)


def validate_duplicates():
    total_rows = 0

    # Empreintes des lignes complètes
    unique_row_hashes = set()

    # Occurrences et variantes de chaque paire offre-compétence
    pair_counts = Counter()
    unique_pair_rows = set()

    # Valeurs de positions par offre
    positions_by_vacancy = defaultdict(set)
    position_examples = {}

    # Contrôle de cohérence des autres attributs d'une offre
    context_by_vacancy = defaultdict(set)

    with FILE_PATH.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        columns = reader.fieldnames or []

        for row in reader:
            total_rows += 1

            # 1. Empreinte de la ligne complète
            normalized_row = tuple(
                (row.get(column) or "").strip()
                for column in columns
            )

            row_hash = hashlib.sha256(
                repr(normalized_row).encode("utf-8")
            ).hexdigest()

            unique_row_hashes.add(row_hash)

            vacancy_id = (row.get("vacancy_id") or "").strip()
            skill_uri = (row.get("skill_uri") or "").strip()

            # 2. Paires offre-compétence
            if vacancy_id and skill_uri:
                pair = (vacancy_id, skill_uri)
                pair_counts[pair] += 1

                unique_pair_rows.add((pair, row_hash))

            # 3. Valeurs de positions
            positions = (row.get("positions") or "").strip()

            if vacancy_id and positions:
                positions_by_vacancy[vacancy_id].add(positions)

                if len(positions_by_vacancy[vacancy_id]) > 1:
                    position_examples[vacancy_id] = True

            # 4. Attributs qui devraient être cohérents
            # pour une même offre, indépendamment de la compétence
            if vacancy_id:
                context = (
                    (row.get("month") or "").strip(),
                    (row.get("year") or "").strip(),
                    (row.get("canton") or "").strip(),
                    (row.get("occupation_code") or "").strip(),
                    (row.get("nace_code") or "").strip(),
                )
                context_by_vacancy[vacancy_id].add(context)

    exact_duplicate_rows = total_rows - len(unique_row_hashes)

    repeated_pairs = sum(
        1 for count in pair_counts.values() if count > 1
    )

    repeated_pair_occurrences = sum(
        count - 1 for count in pair_counts.values() if count > 1
    )

    pair_variant_count = len(pair_counts) - len(
        {
            pair
            for pair, _ in unique_pair_rows
        }
    )

    inconsistent_context = sum(
        1 for contexts in context_by_vacancy.values()
        if len(contexts) > 1
    )

    print("=" * 60)
    print("LUXJOBMARKET - VALIDATION DES DOUBLONS")
    print("=" * 60)

    print(f"Lignes totales : {total_rows:,}")
    print(f"Lignes distinctes exactes : {len(unique_row_hashes):,}")
    print(f"Occurrences excédentaires de lignes exactes : {exact_duplicate_rows:,}")

    print("\n--- PAIRES OFFRE-COMPÉTENCE ---")
    print(f"Paires distinctes : {len(pair_counts):,}")
    print(f"Paires apparaissant plusieurs fois : {repeated_pairs:,}")
    print(f"Occurrences excédentaires de paires : {repeated_pair_occurrences:,}")
    print(f"Paires avec plusieurs variantes de ligne : {pair_variant_count:,}")

    print("\n--- COHÉRENCE DES OFFRES ---")
    print(
        "Offres avec plusieurs valeurs de positions :",
        len(position_examples)
    )
    print(
        "Offres avec plusieurs combinaisons de mois, "
        "canton, métier ou secteur :",
        inconsistent_context
    )

    print("\nExemples d'offres incohérentes :")

    shown = 0
    for vacancy_id, contexts in context_by_vacancy.items():
        if len(contexts) > 1:
            print({
                "vacancy_id": vacancy_id,
                "contextes_distincts": list(contexts)[:5]
            })
            shown += 1

            if shown == 10:
                break

    print("\nValidation terminée.")


if __name__ == "__main__":
    validate_duplicates()
