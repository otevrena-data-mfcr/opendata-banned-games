"""Converts the list of banned internet games (Seznam nepovolených internetových her) to open data CSV.

Input:  CSV, cp1250 (UTF-8 is accepted too), separator ";", Czech headers.
Output: CSV, UTF-8, separator ",", headers URL, DATUM_ZAPISU, ...

On invalid input `convert` raises ConversionError with a message meant for the person who sent the file.
"""

import csv
import io
from pathlib import Path

# input header -> output header (output columns are written in this order)
COLUMNS = {
    "Adresa internetové stránky": "URL",
    "Datum zápisu a zveřejnění na Seznamu": "DATUM_ZAPISU",
    "Datum výmazu a zveřejnění na Seznamu": "DATUM_VYMAZU",
    "Objekt blokace": "OBJEKT",
    "Název aplikace": "APLIKACE",
    "Identifikátor aplikace; umístění aplikace": "ID_APLIKACE",
    "Jedinečný identifikátor platebního účtu": "ID_UCET",
    "Důvody zápisu na Seznam": "DUVOD",
}
OUTPUT_FIELDS = list(COLUMNS.values())


class ConversionError(Exception):
    """Invalid input data. The message is written for a human and may be shown to the sender."""


def _decode(data: bytes) -> str:
    # Excel exports cp1250 by default, but "CSV UTF-8" is common too. A cp1250 file with Czech
    # characters is practically never valid UTF-8, so trying UTF-8 first is safe.
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        pass
    try:
        return data.decode("cp1250")
    except UnicodeDecodeError:
        raise ConversionError("Soubor nemá očekávané kódování (Windows-1250 nebo UTF-8).") from None


def convert(input_file: Path, output_file: Path) -> None:
    text = _decode(Path(input_file).read_bytes())
    if not text.strip():
        raise ConversionError("Soubor je prázdný.")

    reader = csv.reader(io.StringIO(text, newline=""), delimiter=";")
    header = [field.strip() for field in next(reader)]

    missing = [name for name in COLUMNS if name not in header]
    if missing:
        if len(missing) == len(COLUMNS) and any("," in h for h in header):
            raise ConversionError(
                "Soubor nepoužívá jako oddělovač středník (;), ale zřejmě čárku. "
                "Uložte ho prosím jako „CSV (oddělený středníkem)“."
            )
        found = ", ".join(f"„{h}“" for h in header if h)
        raise ConversionError(
            f"V souboru chybí sloupce: {', '.join(f'„{m}“' for m in missing)}. Nalezené sloupce: {found}."
        )

    index = {name: header.index(name) for name in COLUMNS}
    rows = []
    for row in reader:
        if not any(cell.strip() for cell in row):
            continue  # blank line
        if len(row) != len(header):
            raise ConversionError(
                f"Řádek {reader.line_num} má {len(row)} sloupců, hlavička jich má {len(header)}. "
                "Zkontrolujte, zda jsou hodnoty obsahující středník v uvozovkách."
            )
        rows.append({out: row[index[name]] for name, out in COLUMNS.items()})

    if not rows:
        raise ConversionError("Soubor neobsahuje žádné záznamy, jen hlavičku.")

    with Path(output_file).open("w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Original name, kept for backwards compatibility.
convert_csv = convert
