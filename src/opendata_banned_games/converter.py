"""Converts the list of banned internet games (Seznam nepovolených internetových her) to open data CSV.

Input:  CSV, cp1250 (UTF-8 is accepted too), separator ";", Czech headers.
Output: CSV, UTF-8, separator ",", headers URL, DATUM_ZAPISU, ...; dates as YYYY-MM-DD.

On invalid input `convert` raises ConversionError with a message meant for the person who sent the file.
"""

import csv
import io
import re
from datetime import date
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
DATE_FIELDS = {"DATUM_ZAPISU", "DATUM_VYMAZU"}

# 26.07.2017, 26.7.2017, "26. 7. 2017"; or already ISO 2017-07-26
_CZECH_DATE = re.compile(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})")
_ISO_DATE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")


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


def _to_iso_date(value: str) -> str | None:
    """Returns the date as YYYY-MM-DD, "" for an empty value, None if it is not a valid date."""
    value = value.strip()
    if not value:
        return ""
    if match := _CZECH_DATE.fullmatch(value):
        day, month, year = match.groups()
    elif match := _ISO_DATE.fullmatch(value):
        year, month, day = match.groups()
    else:
        return None
    try:
        return date(int(year), int(month), int(day)).isoformat()
    except ValueError:
        return None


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
        record = {out: row[index[name]] for name, out in COLUMNS.items()}
        for name, out in COLUMNS.items():
            if out in DATE_FIELDS:
                iso = _to_iso_date(record[out])
                if iso is None:
                    raise ConversionError(
                        f"Řádek {reader.line_num}, sloupec „{name}“: hodnota „{record[out]}“ "
                        "není platné datum ve tvaru DD.MM.RRRR."
                    )
                record[out] = iso
        rows.append(record)

    if not rows:
        raise ConversionError("Soubor neobsahuje žádné záznamy, jen hlavičku.")

    with Path(output_file).open("w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=OUTPUT_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Original name, kept for backwards compatibility.
convert_csv = convert
