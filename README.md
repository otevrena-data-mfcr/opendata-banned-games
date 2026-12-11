# opendata-banned-games

Převod Seznamu nepovolených internetových her do otevřeného formátu.

- Vstup: CSV v kódování Windows-1250 (přijímá i UTF-8), oddělovač `;`, české hlavičky.
- Výstup: CSV v UTF-8, oddělovač `,`, sloupce `URL, DATUM_ZAPISU, DATUM_VYMAZU, OBJEKT, APLIKACE, ID_APLIKACE, ID_UCET, DUVOD`.

## Použití jako knihovna

```bash
pip install git+https://github.com/otevrena-data-mfcr/opendata-banned-games
```

```python
from opendata_banned_games import ConversionError, convert

try:
    convert(Path("vstup.csv"), Path("vystup.csv"))
except ConversionError as exc:
    print(exc)  # srozumitelná zpráva pro člověka, např. „V souboru chybí sloupce: …“
```

Používá ho služba mail-attachment-processor (import dat e-mailem).

## Samostatné spuštění (Docker / devcontainer)

Převede `data/input.csv` na `data/output.csv`:

```bash
python -m opendata_banned_games      # DATA_ROOT=/data, lze přenastavit proměnnou prostředí
```

## Testy

```bash
pip install -e . pytest
pytest
```
