"""
Locale-aware vocabulary loader for bifonia.

Wordlists live as ``.voc`` files under ``bifonia/locale/<lang>/``: one term per
line, ``#`` comments and blank lines ignored.
"""
import pathlib
from functools import lru_cache

_LOCALE_ROOT = pathlib.Path(__file__).parent / "locale"
DEFAULT_LANG = "pt-PT"


@lru_cache(maxsize=None)
def portuguese_tag(lang: str) -> str:
    """Return the Portuguese lect tag *lang* in canonical case.

    The tag is read case-insensitively, with ``_`` read as ``-`` and surrounding
    whitespace ignored: ``pt_br`` gives ``pt-BR``. The ``Latn`` script subtag is
    dropped. A tag without a region gives ``pt-PT``. A tag of another language
    raises ``ValueError``.
    """
    parts = [p for p in lang.strip().replace("_", "-").lower().split("-")
             if p != "latn"]
    if parts[0] != "pt":
        raise ValueError(f"bifonia reads Portuguese only, not {lang!r}")
    if len(parts) == 1 or parts[1] == "x":
        parts.insert(1, "pt")
    parts[1] = parts[1].upper()
    return "-".join(parts)


def _lang_dir(lang: str) -> pathlib.Path:
    """Return the locale directory of the Portuguese tag *lang*: ``locale/pt-pt``."""
    portuguese_tag(lang)
    return _LOCALE_ROOT / "pt-pt"


@lru_cache(maxsize=None)
def voc(name: str, lang: str = DEFAULT_LANG) -> frozenset:
    """Return the terms in ``<locale>/<lang>/<name>.voc`` as a lowercased frozenset."""
    path = _lang_dir(lang) / f"{name}.voc"
    return frozenset(
        t.strip().lower()
        for t in path.read_text(encoding="utf-8").splitlines()
        if t.strip() and not t.strip().startswith("#")
    )
