"""Helpers shared by the pm-* skill scripts.

Skill scripts import this module by adding the repo's top-level `scripts/`
directory to sys.path.
"""

import re
import unicodedata
from pathlib import Path

SLUG_MAX_LEN = 50


def slugify(title: str) -> str:
    """Lowercase ASCII kebab-case, cut at a word boundary to SLUG_MAX_LEN chars."""
    ascii_title = unicodedata.normalize("NFKD", title).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_title.lower()).strip("-")
    if len(slug) > SLUG_MAX_LEN:
        slug = slug[: SLUG_MAX_LEN + 1].rsplit("-", 1)[0]
    return slug


ID_RE = re.compile(r"\b([A-Z]+)-(\d{4,})\b")
FRONTMATTER_ID_RE = re.compile(r"^id:\s*([A-Z]+)-(\d{4,})\s*$", re.MULTILINE)


def used_numbers(product_dir: Path, prefix: str) -> set[int]:
    """The numbers used with `prefix` (e.g. `F`, `PDR`) by any file under `product_dir`,
    in file names and in frontmatter `id:` fields."""
    numbers: set[int] = set()
    for path in product_dir.rglob("*"):
        if not path.is_file():
            continue
        for p, n in ID_RE.findall(path.name):
            if p == prefix:
                numbers.add(int(n))
        if path.suffix == ".md":
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            for p, n in FRONTMATTER_ID_RE.findall(text):
                if p == prefix:
                    numbers.add(int(n))
    return numbers
