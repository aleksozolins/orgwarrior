"""frontend.py: the settings the front ends share, under their own names or [web]'s."""

import pytest

from orgwarrior import themes
from orgwarrior.api import Orgwarrior
from orgwarrior.config import Config, ConfigError
from orgwarrior.frontend import PREFIX, SavedTabs, key_table, saved_tabs_path, shaped, tab_row


def ow(**settings):
    return Orgwarrior(Config(**settings))


def both(key, value):
    """A setting under its own name, then under [web]."""
    return ow(**{key: value}), ow(web={key: value})


def test_shaped():
    o = shaped(ow(tags="right", prefix_format=" %c"))
    assert o.config.prefix_format == PREFIX and o.config.tags == "inline" and o.config.time_grid


def test_tab_row():
    assert [t["query"] for t in tab_row(ow(views={"dash": "d"}))] == ["today", "week", "all", "dash"]
    for o in both("tabs", {"today": "today", "home": " +@home "}):
        assert tab_row(o) == [{"label": "today", "query": "today"}, {"label": "home", "query": "+@home"}]
    for bad in ({}, {"x": 1}, {"x": " "}, ["today"]):
        for o, where in zip(both("tabs", bad), (r"^\[tabs\]", r"^\[web.tabs\]")):
            with pytest.raises(ConfigError, match=where):
                tab_row(o)


def test_counts():
    tabs = {"today": "today", "inbox": "inbox", "projects": "projects.org"}
    for o in (ow(tabs=tabs, counts=["inbox"]), ow(web={"tabs": tabs, "counts": ["inbox"]}),
              ow(tabs=tabs, web={"counts": ["inbox"]})):
        assert [t.get("count", False) for t in tab_row(o)] == [False, True, False]
    for bad in (["nope"], ["projects"], "inbox"):
        with pytest.raises(ConfigError, match="^counts has"):
            tab_row(ow(tabs=tabs, counts=bad))
        with pytest.raises(ConfigError, match=r"^\[web\] counts has"):
            tab_row(ow(tabs=tabs, web={"counts": bad}))


def test_key_table():
    for o in both("keys", {"preset": "evil", "kill": "C-d"}):
        assert {a["name"]: a["keys"] for a in key_table(o)["actions"]}["kill"] == ["C-d"]
    for bad in ({"kil": "x"}, {"kill": "C-w"}, "evil", {"preset": "vim"}):
        for o, where in zip(both("keys", bad), (r"^\[keys\]", r"^\[web.keys\]")):
            with pytest.raises(ConfigError, match=where):
                key_table(o)


@pytest.mark.parametrize("key, read", [("tabs", tab_row), ("counts", tab_row), ("keys", key_table)])
def test_both_names_is_an_error(key, read):
    value = ["today"] if key == "counts" else {"down": "j"}
    with pytest.raises(ConfigError, match="are the same setting"):
        read(ow(**{key: value}, web={key: value}))


def test_saved_tabs(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_STATE_HOME", str(tmp_path))
    saved, config = SavedTabs(saved_tabs_path()), [{"label": "today", "query": "today"}]
    saved.change("add", "a", config, "+a")
    saved.change("add", "b", config, "+b")
    saved.change("move", "b", config, step=-1)
    saved.change("rename", "a", config, to="c")
    saved.change("count", "c", config, count=True)
    # Another front end's, from the same file.
    assert SavedTabs(saved_tabs_path()).load() == [{"label": "b", "query": "+b"},
                                                   {"label": "c", "query": "+a", "count": True}]


def test_themes():
    names = {n for _, light, dark in themes.FAMILIES.values() for n in (light, dark) if n}
    assert names == set(themes.THEMES)
    assert all(len(t) == 22 for t in themes.THEMES.values())
