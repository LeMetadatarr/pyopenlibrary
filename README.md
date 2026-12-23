# pyopenlibrary
<!-- agent-hint
covers: what pyopenlibrary is, how to install it and one first run
source: pyopenlibrary/harvest/openlibrary_books.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pyopenlibrary harvests book works from the [Open Library search API](https://openlibrary.org/dev/docs/api/search) into a JSONL file. It goes through a fixed list of subjects. The API needs no key.

It is not a client for single queries. It has no call to search by title or author, and none to read one book, edition or author.

You are responsible for the terms of [Open Library](https://openlibrary.org/developers/api).

## Install

You need Python 3.11 or later. pyopenlibrary is not on PyPI. Install from a clone.

```bash
git clone https://github.com/LeMetadatarr/pyopenlibrary
cd pyopenlibrary
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

Use harvestkit 0.1.3a1 or later. `pyproject.toml` also accepts older versions, and with those a second run of a completed harvest fails.

## Quickstart

This command stops after the first page that brings the file to 100 rows.

```bash
pyopenlibrary-harvest openlibrary_books --output data --limit 100
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Run a harvest](docs/harvest.md) | Commands, options, rate limit, resume, errors and publication |
| [Dataset fields](docs/dataset.md) | The fields of each row |

## License

Apache-2.0
