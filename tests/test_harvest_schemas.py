"""Row-schema equivalence tests for the Open Library scraper.

Relocated verbatim (assertions untouched) from metadatarr's
test_scrapers_migrated.py, keeping only the tests for the scraper that
lives in this package, re-pointed at pyopenlibrary.harvest.*. These lock
the exact flat-row shape the scraper emits (the contract the LeData
datasets depend on) against a realistic upstream sample, so a future
engine change can't silently alter the output schema.
"""
from __future__ import annotations

import pytest
from harvestkit.engine import all_sources

from pyopenlibrary.harvest.openlibrary_books import OpenLibraryBooks

# Printed on the books, as Open Library lists them.
ISBN_10 = ["1481456202", "840825944X", "0141353821", "1665928018", "8417918035", "3426453967"]
ISBN_13 = ["9781665928014", "9781442442283", "9781250301703", "9783426453964", "9781250301710", "9780306406157"]


def test_openlibrary_map_row_schema():
    src = OpenLibraryBooks()
    doc = {
        "key": "/works/OL45804W",
        "title": "Fantastic Mr Fox",
        "subtitle": "a story",
        "author_name": ["Roald Dahl"],
        "author_key": ["OL34184A"],
        "first_publish_year": 1970,
        "subject": [f"s{i}" for i in range(40)],
        "isbn": ISBN_10 + ISBN_13,
        "publisher": [f"p{i}" for i in range(9)],
        "language": [f"l{i}" for i in range(20)],
        "number_of_pages_median": 96,
        "ebook_access": "borrowable",
        "has_fulltext": True,
        "edition_count": 120,
        "cover_i": 8739161,
    }
    row = src.map_row(doc)
    assert row["olid"] == "OL45804W"
    assert row["title"] == "Fantastic Mr Fox"
    assert row["authors"] == ["Roald Dahl"]
    # truncation contracts preserved from the original scraper
    assert len(row["subjects"]) == 30
    assert row["isbn_10"] == ISBN_10[:5]
    assert row["isbn_13"] == ISBN_13[:5]
    assert len(row["publisher"]) == 5
    assert len(row["language"]) == 10
    assert row["has_fulltext"] is True
    assert set(row) == {
        "olid", "title", "subtitle", "authors", "author_key",
        "first_publish_year", "subjects", "isbn_10", "isbn_13", "publisher",
        "language", "number_of_pages_median", "ebook_access", "has_fulltext",
        "edition_count", "cover_i",
    }


@pytest.mark.parametrize("isbn, isbn_10, isbn_13", [
    (["9781250301703", "125030170X", "9783426453964", "3426453967"],
     ["125030170X", "3426453967"], ["9781250301703", "9783426453964"]),
    (["1481456202"], ["1481456202"], []),
    (["9781442442283"], [], ["9781442442283"]),
    (["0-306-40615-2", "978 0 306 40615 7", "0-8044-2957-x"], ["0306406152", "080442957X"], ["9780306406157"]),
    (["0-306-40615-2", "0306406152"], ["0306406152"], []),
    (["979-10-90636-07-1"], [], ["9791090636071"]),
    ([1481456202, 9780306406157], ["1481456202"], ["9780306406157"]),
    ([], [], []),
    (None, [], []),
])
def test_openlibrary_isbns_go_to_the_field_of_their_kind(isbn, isbn_10, isbn_13):
    row = OpenLibraryBooks().map_row({"key": "/works/OL1W", "isbn": isbn})
    assert (row["isbn_10"], row["isbn_13"]) == (isbn_10, isbn_13)


@pytest.mark.parametrize("bad", [
    "0306406153",  # check digit
    "9780306406158",  # check digit
    "030640615",  # length
    "03064X6152",  # X is only a check digit
    "4006381333931",  # EAN of another product
    "979-0-2600-0043-8",  # ISMN
    "",
    "n/a",
    None,
    True,
    12345,
    1481456203,  # check digit
    9780306406157.0,
    ["0306406152"],
    {"isbn": "0306406152"},
])
def test_openlibrary_invalid_isbn_is_left_out_and_the_row_stays(bad):
    row = OpenLibraryBooks().map_row({"key": "/works/OL1W", "title": "A book", "isbn": [bad, "0306406152"]})
    assert row["title"] == "A book"
    assert (row["isbn_10"], row["isbn_13"]) == (["0306406152"], [])


def test_openlibrary_map_row_drops_records_without_olid():
    assert OpenLibraryBooks().map_row({"key": "", "title": "x"}) is None


def test_openlibrary_partitions_stable_and_seeded():
    parts = OpenLibraryBooks().partitions()
    assert parts[0] == {"subject": "fiction"}
    assert len(parts) == 64
    assert all(set(p) == {"subject"} for p in parts)


def test_openlibrary_scraper_is_registered():
    reg = all_sources()
    assert reg.get("openlibrary_books") is OpenLibraryBooks
