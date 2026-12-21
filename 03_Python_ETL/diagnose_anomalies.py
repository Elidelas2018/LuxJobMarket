
from pathlib import Path
import csv
from collections import defaultdict, Counter

PROJECT_DIR = Path(__file__).resolve().parent.parent

FILE_PATH = (
    PROJECT_DIR
    / "data"
    / "raw"
    / "datasc-skills-vacancies-2025-2026.csv"
)


def diagnose():
    # Première occurrence de chaque paire offre-compétence
    first_pairs = {}
    duplicate_examples = []

    # Valeurs de positions et contexte par offre
    positions_by_vacancy = defaultdict(set)
    vacancy_context = {}

    # Nombre d'offres distinctes par compétence
    vacancies_by_skill = defaultdict(set)
    skill_labels = Counter()

    with FILE_PATH.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        reader = csv.DictReader(file)

        for row in reader:
            vacancy_id = (row.get("vacancy_id") or "").strip()
            skill_uri = (row.get("skill_uri") or "").strip()
            skill = (row.get("skill") or "").strip()
            positions = (row.get("positions") or "").strip()

            # 1. Détecter les répétitions offre-compétence
            if vacancy_id and skill_uri:
                pair = (vacancy_id, skill_uri)

                if pair in first_pairs:
                    if len(duplicate_examples) < 10:
                        duplicate_examples.append({
                            "vacancy_id": vacancy_id,
                            "skill_uri": skill_uri,
                            "premiere_ligne": first_pairs[pair],
                            "ligne_repetee": row.copy()
                        })
                else:
                    first_pairs[pair] = row.copy()

            # 2. Contrôler positions pour chaque offre
            if vacancy_id:
                if positions:
                    positions_by_vacancy[vacancy_id].add(
                        positions
                    )

                vacancy_context[vacancy_id] = {
                    "occupation": row.get("occupation_label"),
                    "canton": row.get("canton"),
                    "year": row.get("year"),
                    "month": row.get("month"),
                }

            # 3. Compter les offres distinctes par compétence
            if vacancy_id and skill_uri:
                vacancies_by_skill[skill_uri].add(vacancy_id)

                if skill:
                    skill_labels[skill_uri] = skill

    print("=" * 65)
    print("LUXJOBMARKET - DIAGNOSTIC DES ANOMALIES")
    print("=" * 65)

    print("\n1. EXEMPLES DE PAIRES RÉPÉTÉES")

    if not duplicate_examples:
        print("Aucune répétition détectée.")
    else:
        for index, example in enumerate(
            duplicate_examples, start=1
        ):
            print(f"\nExemple {index}")
            print("Offre :", example["vacancy_id"])
            print("Skill URI :", example["skill_uri"])
            print("Première ligne :", example["premiere_ligne"])
            print("Ligne répétée :", example["ligne_repetee"])

    print("\n2. OFFRES AVEC PLUSIEURS VALEURS DE POSITIONS")

    inconsistent = [
        vacancy_id
        for vacancy_id, values in positions_by_vacancy.items()
        if len(values) > 1
    ]

    print("Nombre d'offres concernées :", len(inconsistent))

    for vacancy_id in inconsistent[:10]:
        print({
            "vacancy_id": vacancy_id,
            "positions": sorted(
                positions_by_vacancy[vacancy_id]
            ),
            **vacancy_context[vacancy_id]
        })

    print("\n3. TOP 10 DES COMPÉTENCES PAR OFFRES DISTINCTES")

    ranked_skills = sorted(
        vacancies_by_skill.items(),
        key=lambda item: len(item[1]),
        reverse=True
    )

    for skill_uri, vacancy_ids in ranked_skills[:10]:
        print({
            "skill": skill_labels.get(skill_uri, "(nom absent)"),
            "skill_uri": skill_uri,
            "offres_distinctes": len(vacancy_ids)
        })

    print("\nDiagnostic terminé.")


if __name__ == "__main__":
    diagnose()
