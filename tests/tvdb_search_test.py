"""TVDB /search tokenizes literally — a possessive apostrophe matches nothing.

"Mike Judge's Beavis and Butt-Head" exists on TVDB (422373) but the raw query
returns zero hits, so search_series must fall back to apostrophe-free spellings
before telling the user the show doesn't exist.
"""
import os
import sys
from pathlib import Path

W = Path(os.environ.get("EPID_TEST_DIR", "/tmp/epid_tvdb_search"))
os.environ.update(MEDIA_ROOT=str(W / "media"), CONFIG_DIR=str(W / "config"),
                  CACHE_DIR=str(W / "cache"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import tvdb  # noqa: E402

CALLS: list[str] = []

# The series only answers to the possessive-free spelling, like the live API.
HITS = {"Mike Judge Beavis and Butt-Head": "Mike Judge's Beavis and Butt-Head"}


def fake_get(client, path, params=None):
    assert path == "/search"
    q = params["query"]
    CALLS.append(q)
    if q in HITS:
        return {"data": [{"tvdb_id": 422373, "name": HITS[q], "year": "2020",
                          "remote_ids": []}]}
    return {"data": []}


tvdb._get = fake_get

# Possessive query finds the series on the second try, then stops.
hits = tvdb.search_series("Mike Judge's Beavis and Butt-Head")
assert len(hits) == 1 and hits[0]["tvdb_id"] == 422373, hits
assert CALLS == ["Mike Judge's Beavis and Butt-Head",
                 "Mike Judge Beavis and Butt-Head"], CALLS

# A query that already hits never burns fallback calls.
CALLS.clear()
hits = tvdb.search_series("Beavis and Butt-Head")
assert CALLS == ["Beavis and Butt-Head"], CALLS

# Curly apostrophes (typed by word processors) get the same treatment.
CALLS.clear()
hits = tvdb.search_series("Mike Judge’s Beavis and Butt-Head")
assert len(hits) == 1 and hits[0]["tvdb_id"] == 422373, hits
assert CALLS == ["Mike Judge’s Beavis and Butt-Head",
                 "Mike Judge Beavis and Butt-Head"], CALLS

# A truly unknown show returns empty without infinite variants.
CALLS.clear()
hits = tvdb.search_series("ZZZ QQQ nonexistent show")
assert hits == [] and len(CALLS) == 1, CALLS

print("tvdb search: possessive queries fall back and still find the series")
