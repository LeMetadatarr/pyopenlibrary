"""Open Library book crawler.

Harvests the Open Library ``/search.json`` endpoint across 60+ subject seeds,
deduplicating by OLID. Captures authors, ISBNs, publishers, subjects, page
counts, languages, and ebook availability.

Run it::

    python -m harvestkit openlibrary_books [--output DIR] [--limit N] [--delay SECS]
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import urlencode

from harvestkit.engine import PartitionedJSONSource, register, run_cli

SUBJECTS = [
    "fiction", "non-fiction", "science fiction", "fantasy", "mystery",
    "thriller", "horror", "romance", "biography", "autobiography",
    "history", "science", "philosophy", "psychology", "religion",
    "politics", "economics", "sociology", "anthropology", "archaeology",
    "mathematics", "physics", "chemistry", "biology", "medicine",
    "technology", "computers", "art", "music", "film",
    "photography", "architecture", "cooking", "travel", "sports",
    "children", "young adult", "poetry", "drama", "short stories",
    "essays", "literary criticism", "graphic novels", "comics",
    "manga", "audiobooks", "self-help", "business", "law",
    "education", "language", "linguistics", "folklore", "mythology",
    "occult", "paranormal", "true crime", "nature", "environment",
    "animals", "gardening", "crafts", "humor", "satire",
]


def split_isbns(values: List[Any]) -> Tuple[List[str], List[str]]:
    """Return the valid ISBN-10s and ISBN-13s, without hyphens, spaces or repeats.

    A value with a wrong type, length, prefix or check digit is in neither list.
    979-0 is the prefix of the ISMN, the number of printed music.
    """
    tens: Dict[str, None] = {}
    thirteens: Dict[str, None] = {}
    for value in values:
        if isinstance(value, int):
            value = str(value)
        if not isinstance(value, str):
            continue
        isbn = re.sub(r"[\s-]", "", value).upper()
        if re.fullmatch(r"[0-9]{9}[0-9X]", isbn):
            digits = [10 if c == "X" else int(c) for c in isbn]
            if sum(w * d for w, d in zip(range(10, 0, -1), digits)) % 11 == 0:
                tens[isbn] = None
        elif re.fullmatch(r"97(8[0-9]|9[1-9])[0-9]{9}", isbn):
            if (sum(map(int, isbn[::2])) + 3 * sum(map(int, isbn[1::2]))) % 10 == 0:
                thirteens[isbn] = None
    return list(tens), list(thirteens)


@register
class OpenLibraryBooks(PartitionedJSONSource):
    name = "openlibrary_books"
    id_field = "olid"
    default_delay = 1.0

    base = "https://openlibrary.org/search.json"
    results_key = "docs"
    page_size = 100
    skip_param = "offset"
    limit_param = "limit"
    extra_params = {"fields": "*"}

    def partitions(self) -> List[Dict[str, Any]]:
        return [{"subject": s} for s in SUBJECTS]

    def get_json(self, url: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """A reply without a ``docs`` list is an error: the engine would read it
        as the last page of the subject."""
        data = super().get_json(url, params)
        if not (isinstance(data, dict) and isinstance(data.get("docs"), list)):
            raise RuntimeError(f"no docs list in the reply of {url}?{urlencode(params)}")
        return data

    def map_row(self, d: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        keys = d.get("key") or ""
        olid = keys.replace("/works/", "").strip() if keys else None
        if not olid:
            return None
        isbn_10, isbn_13 = split_isbns(d.get("isbn") or [])
        return {
            "olid": olid,
            "title": d.get("title"),
            "subtitle": d.get("subtitle"),
            "authors": d.get("author_name") or [],
            "author_key": d.get("author_key") or [],
            "first_publish_year": d.get("first_publish_year"),
            "subjects": (d.get("subject") or [])[:30],
            "isbn_10": isbn_10[:5],
            "isbn_13": isbn_13[:5],
            "publisher": (d.get("publisher") or [])[:5],
            "language": (d.get("language") or [])[:10],
            "number_of_pages_median": d.get("number_of_pages_median"),
            "ebook_access": d.get("ebook_access"),
            "has_fulltext": d.get("has_fulltext", False),
            "edition_count": d.get("edition_count"),
            "cover_i": d.get("cover_i"),
        }


if __name__ == "__main__":
    raise SystemExit(run_cli(OpenLibraryBooks))
