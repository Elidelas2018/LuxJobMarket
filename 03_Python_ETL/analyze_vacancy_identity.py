
from pathlib import Path
import csv
from collections import defaultdict

PROJECT_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "datasc-skills-vacancies-2025-2026.csv"
)

TARGET_IDS = {
    "-1018305162",
    "-1018312330",
    "189421942",
    "-246849162",
}


def main():
    records = defaultdict(list)

    with SOURCE_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            vacancy_id = (row.get("vacancy_id") or "").strip()

            if vacancy_id in TARGET_IDS:
                records[vacancy_id].append(row)

    for vacancy_id in sorted(TARGET_IDS):
        rows = records[vacancy_id]

        print("\n" + "=" * 70)
        print(f"VACANCY ID : {vacancy_id}")
        print(f"Nombre de lignes : {len(rows)}")

        contexts = defaultdict(set)

        for row in rows:
            context = (
                row.get("year", ""),
                row.get("month", ""),
                row.get("canton", ""),
                row.get("occupation_code", ""),
                row.get("nace_code", ""),
                row.get("positions", ""),
            )

            skill_uri = (row.get("skill_uri") or "").strip()
            skill = (row.get("skill") or "").strip()

            contexts[context].add((skill_uri, skill))

        for context, skills in sorted(contexts.items()):
            print("\nContexte :", context)
            print("Nombre de compétences distinctes :", len(skills))

            for skill_uri, skill in sorted(skills)[:10]:
                print(f"  - {skill} | {skill_uri}")

    print("\nAnalyse terminée.")


if __name__ == "__main__":
    main()
