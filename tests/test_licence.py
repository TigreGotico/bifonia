"""The installed package carries the notices of the dictionary data."""
from importlib.metadata import distribution

import pytest


def test_the_metadata_names_the_code_and_data_licences():
    expression = distribution("bifonia").metadata["License-Expression"] or ""
    assert set(expression.split(" AND ")) == {"Apache-2.0", "CC-BY-NC-SA-4.0"}


@pytest.mark.parametrize("name, holder", [
    ("LICENSE.infopedia", "Porto Editora"),
    ("LICENSE.michaelis", "Editora Melhoramentos"),
])
def test_the_package_ships_the_notice(name, holder):
    [notice] = [f for f in distribution("bifonia").files
                if f.as_posix().endswith(f".dist-info/licenses/bifonia/data/{name}")]
    text = " ".join(notice.read_text(encoding="utf-8").split())
    assert f"{holder} holds the rights to the dictionary and gave no licence" in text
    assert "https://creativecommons.org/licenses/by-nc-sa/4.0/" in text
    assert f"The label gives no permission from {holder}." in text
