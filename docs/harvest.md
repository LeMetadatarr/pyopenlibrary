# Run a harvest
<!-- agent-hint
covers: the openlibrary_books harvester, options, subjects, rate limit, resume, errors, publication
source: pyopenlibrary/harvest/__init__.py:main, pyopenlibrary/harvest/openlibrary_books.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: dataset.md
-->

`openlibrary_books` runs on [harvestkit](https://github.com/LeMetadatarr/harvestkit).

## Example

This call reads the first page of the first subject, `fiction`.

```python
from pyopenlibrary.harvest.openlibrary_books import OpenLibraryBooks

source = OpenLibraryBooks()
rows, cursor = source.fetch(source.initial_cursor())
print(rows[0]["olid"], rows[0]["title"], rows[0]["first_publish_year"])
```

```text
OL17508740W The Summer I Turned Pretty Trilogy 2009
```

## Command

```bash
pyopenlibrary-harvest --list
```

```bash
pyopenlibrary-harvest openlibrary_books --output data --limit 100
```

| Option | Default | Effect |
| :--- | :--- | :--- |
| `--output DIR` | `~/.cache/metadatarr/scrapers` | Folder of the data file and the checkpoint |
| `--delay SECS` | `1` | Minimum time between requests |
| `--limit N` | `0` (no limit) | Stop after the page that brings the file to `N` rows |
| `-v` | off | Debug messages |

## Subjects

The harvester has 64 subjects, from `fiction` to `satire`. It reads all pages of one subject, 100 works for each request, then goes to the next. There is no option to select a subject. A work that is in two subjects gives one row.

A large subject holds more than a million works, so a full harvest takes a very long time.

## Rate limit and user agent

The [Open Library API page](https://openlibrary.org/developers/api) gives 1 request per second, and 3 per second to a request with a `User-Agent` that names the application and a contact. The default delay of 1 second agrees with the first limit.

The command has no option for the `User-Agent`. From Python, set it before the first request.

```python
from pyopenlibrary.harvest.openlibrary_books import OpenLibraryBooks

source = OpenLibraryBooks()
source.user_agent = "my-app/1.0 (you@example.org)"
source.timeout = 60  # seconds, default 30
```

The harvester honours the `HTTP_PROXY` and `HTTPS_PROXY` variables.

## Run again

The checkpoint `openlibrary_books_checkpoint.json` holds the subject and the offset. Run the same command to continue. After a complete harvest, a run fetches nothing and names the file to delete. With harvestkit older than 0.1.3a1, that run fails ([harvestkit issue 4](https://github.com/LeMetadatarr/harvestkit/issues/4)).

## Errors

The harvester tries a failed request 4 times, and waits 10, 20 and 30 seconds between the tries. Then it raises the `requests` exception. A reply that is not JSON raises at once. A reply without a `docs` list raises `RuntimeError` at once, and the message gives the URL. The checkpoint stays on the failed page. A subject with no result is not an error: the harvester goes to the next subject.

## Publish to Hugging Face

The `hf` extra installs the publisher of harvestkit. `--dry-run` builds the dataset and uploads nothing.

```bash
uv pip install --prerelease=allow ".[hf]"
python -m harvestkit.publish --name openlibrary_books --output data --dry-run
```

An upload needs `--license`. For a licence that has no Hugging Face ID, give its name and a link:

```bash
python -m harvestkit.publish --name openlibrary_books --output data --license other --license-name open-library-licensing --license-link https://openlibrary.org/developers/licensing --source-name "Open Library" --source-url https://openlibrary.org
```

The command uploads a private dataset to `LeData/media-metadata-openlibrary-books`.

---
[← Prev](index.md) · [Home](index.md) · [Next →](dataset.md)
