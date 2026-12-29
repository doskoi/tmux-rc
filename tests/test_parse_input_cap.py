from unittest.mock import Mock, patch

import pytest

from openbus import classify as parser
from openbus.config import env_int
from openbus.tmux import Pane

PANE = Pane("garden", "0", "codex", "0", "%0", "codex", "", "/tmp/garden")
SCREEN = "TMUXRC_PARSE_MAX_SCREEN_CHARS"
PRIOR = "TMUXRC_PARSE_MAX_PRIOR_CHARS"
COUNT = "TMUXRC_PARSE_MAX_EVENTS"
CHARS = "TMUXRC_PARSE_MAX_EVENTS_CHARS"


@pytest.mark.parametrize("raw", ["", " ", "true", "False", "1.5", "bad", "1e3"])
def test_invalid_integer(monkeypatch, raw):
    monkeypatch.setenv(SCREEN, raw)
    assert env_int(SCREEN, 7) == 7
    assert len(parser._with_prior("x" * 13000, [])) == 12000


def test_minimum_and_disabled_screen(monkeypatch):
    screen = "x" * 13000
    for raw in (" -4 ", "0"):
        monkeypatch.setenv(SCREEN, raw)
        assert env_int(SCREEN, 7, minimum=2) == 2
        assert parser._with_prior(screen, []) == screen
    monkeypatch.setenv(SCREEN, " 4 ")
    assert parser._with_prior("abcdef\n", []) == "def\n"
    assert parser._with_prior("abc\n", []) == "abc\n"
    assert parser._with_prior("abcdef\nok", []) == "ok"


def test_screen_tail(monkeypatch):
    monkeypatch.setenv(SCREEN, "70")
    screen = parser._with_prior("old" * 40 + "\nError\nContinue?\n1 yes\n2 no\n", [])
    assert screen.startswith("[... earlier screen output truncated ...]\n")
    assert screen.endswith("\nError\nContinue?\n1 yes\n2 no\n")
    assert len(screen) <= 70
    assert parser._with_prior("z" * 90, []).endswith("z" * 28)


def test_prior_budget_and_full_diff(monkeypatch):
    prior = ["ancient", "old\nnew\nshared"]
    monkeypatch.setenv(SCREEN, "4")
    monkeypatch.setenv(PRIOR, "4")
    assert parser._with_prior("shared\nnow", prior) == (
        "new\n\n[current frame — report state for THIS one]\nnow"
    )
    monkeypatch.setenv(PRIOR, "0")
    out = parser._with_prior("shared\nnow", prior)
    assert out.startswith("[earlier frame -2")
    assert "old\nnew\n\n[current frame" in out
    assert "shared" not in out


def test_events(monkeypatch):
    events = [str(i) for i in range(25)]
    render = parser._with_recent_events
    assert render("screen", events).splitlines()[3:] == [f"- {i}" for i in range(15, 25)]
    monkeypatch.setenv(COUNT, "2")
    assert render("screen", events).endswith("\n- 23\n- 24")
    monkeypatch.setenv(CHARS, "8")
    assert render("screen", events).splitlines()[3:] == ["- 24"]
    monkeypatch.setenv(CHARS, "3")
    assert render("screen", events) == "screen"
    monkeypatch.setenv(COUNT, "0")
    monkeypatch.setenv(CHARS, "0")
    assert render("screen", events).splitlines()[3:] == [f"- {i}" for i in range(25)]


@pytest.mark.parametrize("response", [None, {"tool": "codex", "activity": "idle"}])
def test_only_payload_is_capped(monkeypatch, response):
    monkeypatch.setenv(SCREEN, "4")
    screen = "orchard\nwait"
    llm = Mock(return_value=response)
    with (
        patch.object(parser, "_parser_context", return_value="context") as context,
        patch.object(parser, "_auto_mode_trailer", return_value="auto") as auto,
        patch.object(parser, "_pane_hints_trailer", return_value="hints") as hints,
        patch.object(parser, "_ground_visible_fields") as ground,
        patch.object(parser, "_obvious_idle", return_value=False) as idle,
    ):
        parser.classify(PANE, screen, llm)
    llm.assert_called_once_with(parser.parser_prompt(), "context\n\nwaitautohints")
    assert context.call_args.args[-1] == screen
    auto.assert_called_once_with(screen)
    assert hints.call_args.args[-1] == screen
    assert ground.call_args.args[1] == screen
    if response is None:
        idle.assert_called_once_with(screen)
