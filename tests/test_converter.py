import csv
from src.converter import convert_csv


def test_convert_csv(tmp_path):
    input_file = tmp_path / "input.csv"
    output_file = tmp_path / "output.csv"

    with input_file.open("w", encoding="cp1250", newline="") as file:
        writer = csv.writer(file, delimiter=";")

        writer.writerow(
            [
                "Objekt blokace",
                "Adresa internetové stránky",
                "Název aplikace",
                "Identifikátor aplikace; umístění aplikace",
                "Jedinečný identifikátor platebního účtu",
                "Důvody zápisu na Seznam",
                "Datum zápisu a zveřejnění na Seznamu",
                "Datum výmazu a zveřejnění na Seznamu",
            ]
        )

        writer.writerow(
            [
                "Internetová stránka",
                "1xbet.com",
                "",
                "",
                "",
                "§ 84a odst. 2 písm. a) ZHH",
                "26.07.2017",
                "04.01.2023",
            ]
        )

    convert_csv(input_file, output_file)

    with output_file.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)

        rows = list(reader)

    assert rows[0]["URL"] == "1xbet.com"
    assert rows[0]["DATUM_ZAPISU"] == "26.07.2017"
    assert rows[0]["DATUM_VYMAZU"] == "04.01.2023"
    assert rows[0]["OBJEKT"] == "Internetová stránka"
    assert rows[0]["DUVOD"] == "§ 84a odst. 2 písm. a) ZHH"