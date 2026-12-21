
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

OUTPUT_FILE = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "inconsistent_vacancies.csv"
)


def main():
    contexts_by_vacancy = defaultdict(set)
    rows_by_vacancy = defaultdict(list)

    with SOURCE_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            vacancy_id = (row.get("vacancy_id") or "").strip()

            if not vacancy_id:
                continue

            context = (
                (row.get("month") or "").strip(),
                (row.get("year") or "").strip(),
                (row.get("canton") or "").strip(),
                (row.get("occupation_code") or "").strip(),
                (row.get("nace_code") or "").strip(),
            )

            contexts_by_vacancy[vacancy_id].add(context)
            rows_by_vacancy[vacancy_id].append(row)

    inconsistent_ids = {
        vacancy_id
        for vacancy_id, contexts in contexts_by_vacancy.items()
        if len(contexts) > 1
    }

    if not inconsistent_ids:
        print("Aucune offre incohérente détectée.")
        return

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        fieldnames = [
            "vacancy_id",
            "month",
            "year",
            "canton",
            "occupation_code",
            "occupation_label",
            "nace_code",
            "nace_label",
            "positions",
            "skill",
            "skill_uri",
        ]

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
            extrasaction="ignore",
        )
        writer.writeheader()

        for vacancy_id in sorted(inconsistent_ids):
            for row in rows_by_vacancy[vacancy_id]:
                writer.writerow(row)

    print(f"Offres incohérentes : {len(inconsistent_ids):,}")
    print(f"Fichier exporté : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
