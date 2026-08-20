import csv
from pathlib import Path

def convert_csv(input_file: Path, output_file: Path):
    with input_file.open("r", encoding="cp1250", newline="") as infile:
        reader = csv.DictReader(infile, delimiter=";")
        reader.fieldnames = [field.strip() for field in reader.fieldnames]

        rows = []

        for row in reader:
            rows.append(
                {
                    "URL": row["Adresa internetové stránky"],
                    "DATUM_ZAPISU": row["Datum zápisu a zveřejnění na Seznamu"],
                    "DATUM_VYMAZU": row["Datum výmazu a zveřejnění na Seznamu"],
                    "OBJEKT": row["Objekt blokace"],
                    "APLIKACE": row["Název aplikace"],
                    "ID_APLIKACE": row["Identifikátor aplikace; umístění aplikace"],
                    "ID_UCET": row["Jedinečný identifikátor platebního účtu"],
                    "DUVOD": row["Důvody zápisu na Seznam"],
                }
            )

    with output_file.open("w", encoding="utf-8", newline="") as outfile:
        fieldnames = [
            "URL",
            "DATUM_ZAPISU",
            "DATUM_VYMAZU",
            "OBJEKT",
            "APLIKACE",
            "ID_APLIKACE",
            "ID_UCET",
            "DUVOD",
        ]

        writer = csv.DictWriter(
            outfile,
            fieldnames=fieldnames,
            lineterminator="\n",
        )

        writer.writeheader()
        writer.writerows(rows)