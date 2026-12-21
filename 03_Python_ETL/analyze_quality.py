
from pathlib import Path
import csv
from collections import Counter, defaultdict

PROJECT_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "datasc-skills-vacancies-2025-2026.csv"
)


def analyze_quality():
    if not FILE_PATH.exists():
        raise FileNotFoundError(FILE_PATH)

    missing = Counter()
    unique_values = {
        "vacancy_id": set(),
        "skill_uri": set(),
        "occupation_code": set(),
        "nace_code": set(),
        "canton": set(),
    }

    vacancy_rows = Counter()
    vacancy_positions = defaultdict(set)
    vacancy_skill_pairs = set()
    duplicate_pairs = 0

    top_skills = Counter()
    years = Counter()
    months = Counter()

    total_rows = 0
    empty_skill_rows = 0
    empty_skill_uri_rows = 0
    invalid_positions = 0

    with FILE_PATH.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            total_rows += 1

            # 1. Valeurs manquantes
            for column, value in row.items():
                if value is None or not value.strip():
                    missing[column] += 1

            # 2. Identifiants distincts
            for column in unique_values:
                value = (row.get(column) or "").strip()
                if value:
                    unique_values[column].add(value)

            # 3. Nombre de lignes par offre
            vacancy_id = (row.get("vacancy_id") or "").strip()

            if vacancy_id:
                vacancy_rows[vacancy_id] += 1

                # Vérifier la cohérence du nombre de postes
                positions = (row.get("positions") or "").strip()

                if positions:
                    try:
                        vacancy_positions[vacancy_id].add(
                            int(positions)
                        )
                    except ValueError:
                        invalid_positions += 1

                # Détecter les doublons offre-compétence
                skill_uri = (row.get("skill_uri") or "").strip()

                if skill_uri:
                    pair = (vacancy_id, skill_uri)

                    if pair in vacancy_skill_pairs:
                        duplicate_pairs += 1
                    else:
                        vacancy_skill_pairs.add(pair)

            # 4. Compétences
            skill = (row.get("skill") or "").strip()
            skill_uri = (row.get("skill_uri") or "").strip()

            if not skill:
                empty_skill_rows += 1
            else:
                top_skills[skill] += 1

            if not skill_uri:
                empty_skill_uri_rows += 1

            # 5. Période couverte
            years[(row.get("year") or "").strip()] += 1
            months[(row.get("month") or "").strip()] += 1

    inconsistent_positions = sum(
        1
        for values in vacancy_positions.values()
        if len(values) > 1
    )

    print("\n" + "=" * 60)
    print("LUXJOBMARKET - AUDIT QUALITÉ")
    print("=" * 60)

    print(f"\nNombre de lignes : {total_rows:,}")
    print(f"Offres distinctes : {len(unique_values['vacancy_id']):,}")
    print(f"Skill URI distinctes : {len(unique_values['skill_uri']):,}")
    print(
        "Codes métiers distincts :",
        len(unique_values["occupation_code"])
    )
    print("Codes NACE distincts :", len(unique_values["nace_code"]))
    print("Cantons distincts :", len(unique_values["canton"]))

    print("\n--- VALEURS MANQUANTES ---")
    for column, count in missing.most_common():
        print(f"{column}: {count:,}")

    print("\n--- COMPÉTENCES ---")
    print(f"Lignes sans skill : {empty_skill_rows:,}")
    print(f"Lignes sans skill_uri : {empty_skill_uri_rows:,}")

    print("\n--- DOUBLONS ---")
    print(
        "Doublons de paires vacancy_id + skill_uri :",
        f"{duplicate_pairs:,}"
    )

    print("\n--- COHÉRENCE DES POSTES ---")
    print("Valeurs positions non entières :", invalid_positions)
    print(
        "Offres avec plusieurs valeurs de positions :",
        inconsistent_positions
    )

    print("\n--- ANNÉES ---")
    for year, count in sorted(years.items()):
        print(f"{year}: {count:,}")

    print("\n--- 10 COMPÉTENCES LES PLUS FRÉQUENTES ---")
    for skill, count in top_skills.most_common(10):
        print(f"{skill}: {count:,}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    analyze_quality()
