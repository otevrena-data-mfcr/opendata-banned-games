import csv

import pytest

from opendata_banned_games import ConversionError, convert

HEADER = [
    "Objekt blokace",
    "Adresa internetové stránky",
    "Název aplikace",
    "Identifikátor aplikace; umístění aplikace",
    "Jedinečný identifikátor platebního účtu",
    "Důvody zápisu na Seznam",
    "Datum zápisu a zveřejnění na Seznamu",
    "Datum výmazu a zveřejnění na Seznamu",
]
ROW = ["Internetová stránka", "1xbet.com", "", "", "", "§ 84a odst. 2 písm. a) ZHH", "26.07.2017", "04.01.2023"]


def write_csv(path, rows, encoding="cp1250", delimiter=";"):
    with path.open("w", encoding=encoding, newline="") as file:
        csv.writer(file, delimiter=delimiter).writerows(rows)


def read_output(path):
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@pytest.fixture
def paths(tmp_path):
    return tmp_path / "input.csv", tmp_path / "output.csv"


def test_convert_csv(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW])

    convert(input_file, output_file)

    rows = read_output(output_file)
    assert rows[0]["URL"] == "1xbet.com"
    assert rows[0]["DATUM_ZAPISU"] == "2017-07-26"
    assert rows[0]["DATUM_VYMAZU"] == "2023-01-04"
    assert rows[0]["OBJEKT"] == "Internetová stránka"
    assert rows[0]["DUVOD"] == "§ 84a odst. 2 písm. a) ZHH"
    assert output_file.read_text(encoding="utf-8").splitlines()[0] == (
        "URL,DATUM_ZAPISU,DATUM_VYMAZU,OBJEKT,APLIKACE,ID_APLIKACE,ID_UCET,DUVOD"
    )


@pytest.mark.parametrize("encoding", ["utf-8", "utf-8-sig"])
def test_accepts_utf8_input(paths, encoding):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW], encoding=encoding)
    convert(input_file, output_file)
    assert read_output(output_file)[0]["OBJEKT"] == "Internetová stránka"


@pytest.mark.parametrize(
    "value, expected",
    [("26.07.2017", "2017-07-26"), ("6.7.2017", "2017-07-06"), ("6. 7. 2017", "2017-07-06"),
     (" 26.07.2017 ", "2017-07-26"), ("2017-07-26", "2017-07-26"), ("", "")],
)
def test_dates_are_iso(paths, value, expected):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW[:-1] + [value]])
    convert(input_file, output_file)
    assert read_output(output_file)[0]["DATUM_VYMAZU"] == expected


@pytest.mark.parametrize("value", ["31.02.2017", "26/07/2017", "zítra", "26.07.17"])
def test_invalid_date(paths, value):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW[:-1] + [value]])
    with pytest.raises(ConversionError, match="Řádek 2, sloupec „Datum výmazu a zveřejnění na Seznamu“"):
        convert(input_file, output_file)
    assert not output_file.exists()


def test_skips_blank_lines(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW, [], ROW])
    convert(input_file, output_file)
    assert len(read_output(output_file)) == 2


def test_missing_column_lists_what_is_missing(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER[:-1], ROW[:-1]])
    with pytest.raises(ConversionError, match="chybí sloupce: „Datum výmazu a zveřejnění na Seznamu“"):
        convert(input_file, output_file)
    assert not output_file.exists()


def test_wrong_delimiter_gives_hint(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW], delimiter=",")
    with pytest.raises(ConversionError, match="středník"):
        convert(input_file, output_file)


def test_row_with_wrong_number_of_columns(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER, ROW, ROW + ["navíc"]])
    with pytest.raises(ConversionError, match="Řádek 3 má 9 sloupců"):
        convert(input_file, output_file)


@pytest.mark.parametrize("content, message", [(b"", "prázdný"), (b"  \r\n", "prázdný")])
def test_empty_file(paths, content, message):
    input_file, output_file = paths
    input_file.write_bytes(content)
    with pytest.raises(ConversionError, match=message):
        convert(input_file, output_file)


def test_header_only(paths):
    input_file, output_file = paths
    write_csv(input_file, [HEADER])
    with pytest.raises(ConversionError, match="žádné záznamy"):
        convert(input_file, output_file)


def test_backwards_compatible_name():
    from opendata_banned_games import convert_csv

    assert convert_csv is convert
