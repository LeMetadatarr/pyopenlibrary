# Dataset fields
<!-- agent-hint
covers: the fields of one openlibrary_books row and the API field of each
source: pyopenlibrary/harvest/openlibrary_books.py (map_row)
generated: no
verify: python ../.github/scripts/check_examples.py
see: harvest.md
-->

The harvester writes one JSON object for each work to `openlibrary_books.jsonl`. `olid` is the unique key. A work with no `key` gives no row.

| Field | Type | API field |
| :--- | :--- | :--- |
| `olid` | string | `key`, without `/works/` |
| `title` | string or null | `title` |
| `subtitle` | string or null | `subtitle` |
| `authors` | list | `author_name` |
| `author_key` | list | `author_key` |
| `first_publish_year` | integer or null | `first_publish_year` |
| `subjects` | list | the first 30 of `subject` |
| `isbn_10` | list | the first 5 valid ISBN-10 values of `isbn`, without hyphens |
| `isbn_13` | list | the first 5 valid ISBN-13 values of `isbn`, without hyphens |
| `publisher` | list | the first 5 of `publisher` |
| `language` | list | the first 10 of `language`, as three-letter codes |
| `number_of_pages_median` | integer or null | `number_of_pages_median` |
| `ebook_access` | string or null | `ebook_access` |
| `has_fulltext` | boolean | `has_fulltext`, `false` if absent |
| `edition_count` | integer or null | `edition_count` |
| `cover_i` | integer or null | `cover_i` |

A value is valid when its length and check digit are correct. Spaces are also removed, and no value occurs two times in a list.

A run does not change rows that the file already holds. Rows from pyopenlibrary older than 0.1.3a1 have ISBN-13 values in `isbn_10` and an empty `isbn_13`. To correct them, harvest again into a new `--output` folder.

---
[← Prev](harvest.md) · [Home](index.md)
