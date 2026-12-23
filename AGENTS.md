# AGENTS.md

pyopenlibrary is a harvestkit source for Open Library book works.

| Path | Content |
| :--- | :--- |
| `pyopenlibrary/harvest/openlibrary_books.py` | subjects, request and row mapping |
| `pyopenlibrary/harvest/__init__.py` | the `pyopenlibrary-harvest` command |
| `docs/` | user documentation and the response fixture |

## Commands

```bash
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow -e ".[test]"
pytest tests/ -q
git clone https://github.com/LeMetadatarr/.github ../.github  # once
python ../.github/scripts/check_examples.py
```

The checker runs the Python examples of the README and the docs against `docs/fixtures/responses.json`, without network.

## Rules

- Do not edit `version.py`.
- Do not send test requests to Open Library. Add a fixture.
- Do not reorder `SUBJECTS`: a checkpoint holds the index of a subject.
- When you change `map_row`, change `docs/dataset.md`.
