"""The installed package credits the dictionaries that its readings come from."""
from importlib.metadata import metadata
from importlib.resources import files

import pytest


def test_the_metadata_names_the_licence():
    assert metadata("bifonia")["License-Expression"] == "Apache-2.0"


@pytest.mark.parametrize("name, url", [
    ("CREDITS.infopedia", "https://www.infopedia.pt/"),
    ("CREDITS.michaelis", "https://michaelis.uol.com.br/"),
])
def test_the_package_ships_the_credit(name, url):
    assert url in files("bifonia").joinpath("data", name).read_text(encoding="utf-8")


def test_the_credit_names_the_shipped_entries():
    data = files("bifonia").joinpath("data")
    assert data.joinpath("infopedia_pt.csv").is_file()
    assert "infopedia_pt.csv" in data.joinpath("CREDITS.infopedia").read_text(encoding="utf-8")
