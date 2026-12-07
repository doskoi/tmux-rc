import openbus.watcher as W
from openbus.watcher import Watcher


class _Pane:
    def __init__(self, pid="%1", label="work"):
        self.id = pid
        self.pid = None
        self.current_command = "bash"
        self.label = label
        self.title = self.display_title = label
        self.session = "work"
        self.window_index = "0"
        self.window_name = label
        self.session_active = True
        self.fit = ""


def _harness(monkeypatch, frame, clock, results=None):
    calls = {"n": 0}
    monkeypatch.setattr(W, "PARSE_VIEWED_SECONDS", 60.0)
    monkeypatch.setattr(W, "PARSE_IDLE_SECONDS", 1800.0)
    monkeypatch.setattr(W.time, "monotonic", lambda: clock[0])
    monkeypatch.setattr(W.time, "time", lambda: clock[0])
    monkeypatch.setattr(W.tmux, "capture_pane", lambda pid, mark_dim=False: frame[0])
    monkeypatch.setattr(W.tmux, "pane_uid", lambda pane: "srv:1:%1")

    def classify(pane, text, **_kw):
        calls["n"] += 1
        state = {"activity": "idle", "events": [], "label": pane.label, "tool": "shell"}
        if results is not None:
            state.update(results.pop(0))
        return state

    monkeypatch.setattr(W, "classify", classify)
    return Watcher(target=None, use_llm=False), calls


def test_viewed_pane_parses_at_most_once_a_minute(monkeypatch):
    frame = ["a"]
    clock = [1000.0]
    w, calls = _harness(monkeypatch, frame, clock)
    pane = _Pane()
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 1030.0
    frame[0] = "b"
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 1061.0
    frame[0] = "c"
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 2


def test_closed_page_parses_at_most_once_per_thirty_minutes(monkeypatch):
    frame = ["a"]
    clock = [1000.0]
    w, calls = _harness(monkeypatch, frame, clock)
    pane = _Pane()
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 1060.0
    frame[0] = "b"
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 2801.0
    frame[0] = "c"
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 2


def test_input_driven_reparse_ignores_the_window(monkeypatch):
    frame = ["a"]
    clock = [1000.0]
    w, calls = _harness(monkeypatch, frame, clock)
    pane = _Pane()
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 1030.0
    frame[0] = "b"
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane, since=clock[0])
    assert calls["n"] == 2


def test_failed_parse_still_retries_within_the_window(monkeypatch):
    frame = ["a"]
    clock = [1000.0]
    w, calls = _harness(monkeypatch, frame, clock, results=[{}, {"parse_ok": False}, {}])
    pane = _Pane()
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 1

    clock[0] = 1010.0
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane, since=clock[0])
    assert calls["n"] == 2

    clock[0] = 1011.0
    w.note_live_poll(pane.id)
    w._forced_this_tick = set()
    w._tick_pane(pane)
    assert calls["n"] == 3
