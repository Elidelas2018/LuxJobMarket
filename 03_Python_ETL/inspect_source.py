
from pathlib import Path
import csv

# Emplacement du fichier source
project_dir = Path(__file__).resolve().parent.parent
file_path = (
    project_dir
    / "data"
    / "raw"
    / "datasc-skills-vacancies-2025-2026.csv"
)

if not file_path.exists():
    raise FileNotFoundError(
        f"Fichier introuvable : {file_path}"
    )

# Détecter l'encodage et lire un échantillon
for encoding in ("utf-8-sig", "cp1252", "latin-1"):
    try:
        with file_path.open(
            "r", encoding=encoding, newline=""
        ) as file:
            sample = file.read(100_000)
        break
    except UnicodeDecodeError:
        continue

# Détecter le séparateur
try:
    dialect = csv.Sniffer().sniff(
        sample, delimiters=";,\t|"
    )
    delimiter = dialect.delimiter
except csv.Error:
    delimiter = ";"

print("Fichier :", file_path.name)
print("Taille (Mo) :", round(file_path.stat().st_size / 1_048_576, 2))
print("Encodage :", encoding)
print("Séparateur :", repr(delimiter))

# Inspecter les colonnes et quelques lignes
with file_path.open(
    "r", encoding=encoding, newline=""
) as file:
    reader = csv.DictReader(file, delimiter=delimiter)

    columns = reader.fieldnames
    print("\nNombre de colonnes :", len(columns or []))
    print("\nNoms des colonnes :")
    for column in columns or []:
        print("-", column)

    print("\nAperçu des 5 premières lignes :")
    for i, row in enumerate(reader):
        print(row)
        if i == 4:
            break

# Compter les lignes de données
with file_path.open(
    "r", encoding=encoding, newline=""
) as file:
    reader = csv.reader(file, delimiter=delimiter)
    next(reader, None)  # Ignorer l'en-tête
    row_count = sum(1 for _ in reader)

print("\nNombre total de lignes :", row_count)

