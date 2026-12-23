"""A reply without ``docs`` stops the harvest; an empty ``docs`` list does not."""
import json

import pytest

from pyopenlibrary.harvest.openlibrary_books import SUBJECTS, OpenLibraryBooks


class Site:
    def __init__(self, answer):
        self.answer, self.asked = answer, []

    def get(self, url, params=None, **kwargs):
        self.asked.append(dict(params))
        body = self.answer(params)

        class Reply:
            status_code, headers, text = 200, {}, json.dumps(body)

            def raise_for_status(self):
                pass

            def json(self):
                return body

        return Reply()


def source(answer):
    src = OpenLibraryBooks(delay=0)
    src._session = Site(answer)
    return src


@pytest.mark.parametrize("reply", [{"error": "busy"}, [], {"docs": None}], ids=["error", "list", "null"])
def test_a_reply_without_docs_keeps_the_checkpoint_on_its_page(tmp_path, reply):
    def site(params):
        return reply if params["subject"] == SUBJECTS[1] else {"docs": []}

    for _ in range(2):  # the second run asks for the same page again
        src = source(site)
        with pytest.raises(RuntimeError, match="search.json.*subject=non-fiction"):
            src.run(tmp_path)
        assert src._session.asked[-1]["subject"] == SUBJECTS[1]
    assert len(src._session.asked) == 1


def test_empty_docs_lists_complete_the_harvest(tmp_path):
    src = source(lambda params: {"docs": []})
    assert src.run(tmp_path) == 0
    assert len(src._session.asked) == len(SUBJECTS)
