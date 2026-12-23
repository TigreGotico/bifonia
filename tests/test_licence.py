"""The installed package carries the notices of the dictionary data."""
from importlib.metadata import metadata
from importlib.resources import files

import pytest


def test_the_metadata_names_the_code_and_data_licences():
    expression = metadata("bifonia")["License-Expression"] or ""
    assert set(expression.split(" AND ")) == {"Apache-2.0", "CC-BY-NC-SA-4.0"}


@pytest.mark.parametrize("name, holder", [
    ("LICENSE.infopedia", "Porto Editora"),
    ("LICENSE.michaelis", "Editora Melhoramentos"),
])
def test_the_package_ships_the_notice(name, holder):
    assert f"bifonia/data/{name}" in (metadata("bifonia").get_all("License-File") or [])
    notice = files("bifonia").joinpath("data", name).read_text(encoding="utf-8")
    text = " ".join(notice.split())
    assert f"{holder} holds the rights to the dictionary and gave no licence" in text
    assert "https://creativecommons.org/licenses/by-nc-sa/4.0/" in text
    assert f"The label gives no permission from {holder}." in text
