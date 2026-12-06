"""Explicit per-file rescans should force their title-card pass.

The normal series scan intentionally avoids OCR for files the dialogue already
settled. A user selecting one file is making a direct request, so that file must
still be checked even when its dialogue result is OK or the series auto-probe
previously said it had no cards.
"""
import os
import sys
from pathlib import Path

W = Path(os.environ.get("EPID_TEST_DIR", "/tmp/epid_titlecard_forced"))
os.environ.update(MEDIA_ROOT=str(W / "media"), CONFIG_DIR=str(W / "config"),
                  CACHE_DIR=str(W / "cache"), TITLECARD_ENABLED="true")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import pipeline  # noqa: E402


class Ctx:
    def __init__(self):
        self.messages = []

    def check_cancel(self):
        pass

    def progress(self, value, message):
        pass

    def log(self, message):
        self.messages.append(message)


calls = []


def fake_titlecard(**enabled):
    calls.clear()
    pipeline.titlecard.available = lambda: True
    pipeline.titlecard.acceleration_status = lambda: {"decode": "test"}
    pipeline.titlecard.series_names = lambda _series: []
    pipeline.titlecard._accel = {}
    pipeline.titlecard.episode_starts = lambda *_args, **_kwargs: [0.0]
    pipeline.titlecard.detect = lambda path, duration, *_args: (
        calls.append((str(path), duration)) or [])
    pipeline._apply_title_cards = lambda *_args, **_kwargs: []


root = W / "media" / "Forced Show"
root.mkdir(parents=True, exist_ok=True)
episode = {"season": 1, "episode": 1, "title": "Time Test", "runtime": 15}
eps = {"S01E01": episode}
series = {"id": 1, "path": str(root), "episodes": [episode],
          "options": {"title_cards": "auto",
                      "title_cards_status": {"has_cards": True, "window": [0, 75]}}}
settled = {"rel": "S01E01.mkv", "status": "OK", "expected": ["S01E01"],
           "segments": [], "duration": 600, "file_duration": 1200}

fake_titlecard()
pipeline._titlecard_pass(series, [settled], eps, Ctx())
assert calls == [], calls

calls.clear()
pipeline._titlecard_pass(series, [settled], eps, Ctx(), forced={"S01E01.mkv"})
assert calls == [(str(root / settled["rel"]), 1200.0)], calls

series["options"] = {"title_cards": "auto",
                     "title_cards_status": {"has_cards": False, "probed": 6, "hits": 0}}
calls.clear()
pipeline._titlecard_pass(series, [settled], eps, Ctx(), forced={"S01E01.mkv"})
assert calls == [(str(root / settled["rel"]), 1200.0)], calls

print("forced title cards: explicit rescan overrides already-settled and auto-skip decisions")
