
from pathlib import Path
import csv
from collections import defaultdict, Counter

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
    / "vacancy_context_anomalies.csv"
)


def main():
    context_by_id = defaultdict(set)
    rows_by_id = Counter()
    total_rows = 0

    with SOURCE_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            total_rows += 1

            vacancy_id = (row.get("vacancy_id") or "").strip()

            if not vacancy_id:
                continue

            rows_by_id[vacancy_id] += 1

            context = (
                row.get("year", "").strip(),
                row.get("month", "").strip(),
                row.get("canton", "").strip(),
                row.get("occupation_code", "").strip(),
                row.get("nace_code", "").strip(),
                row.get("positions", "").strip(),
            )

            context_by_id[vacancy_id].add(context)

    distribution = Counter(
        len(contexts)
        for contexts in context_by_id.values()
    )

    anomalous_ids = {
        vacancy_id: contexts
        for vacancy_id, contexts in context_by_id.items()
        if len(contexts) > 1
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            "vacancy_id",
            "row_count",
            "context_count",
            "contexts",
        ])

        for vacancy_id, contexts in sorted(
            anomalous_ids.items()
        ):
            context_text = " || ".join(
                " / ".join(context)
                for context in sorted(contexts)
            )

            writer.writerow([
                vacancy_id,
                rows_by_id[vacancy_id],
                len(contexts),
                context_text,
            ])

    print("=" * 55)
    print("STATISTIQUES DES CONTEXTES")
    print("=" * 55)
    print(f"Nombre total de lignes : {total_rows:,}")
    print(f"Identifiants distincts : {len(context_by_id):,}")
    print(
        "Identifiants avec plusieurs contextes : "
        f"{len(anomalous_ids):,}"
    )

    percentage = (
        len(anomalous_ids) / len(context_by_id) * 100
        if context_by_id else 0
    )

    print(f"Pourcentage concerné : {percentage:.2f}%")
    print("\nDistribution des identifiants selon le nombre de contextes :")

    for count, number_of_ids in sorted(distribution.items()):
        print(
            f"  {count} contexte(s) : "
            f"{number_of_ids:,} identifiants"
        )

    print(f"\nFichier exporté : {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
