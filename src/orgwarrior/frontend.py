"""What orgwarrior's front ends share (the web page, the terminal app): the
agenda's lines with their fields apart, the tabs, and the keys.  Their
settings, [tabs], counts and [keys], are checked here, when a front end
starts: a mistake in them never stops the command line."""

import dataclasses
import os
import re
from pathlib import Path

from orgwarrior import OrgwarriorError, keymap
from orgwarrior.api import Orgwarrior
from orgwarrior.config import Config, ConfigError
from orgwarrior.jsonfile import JsonFile

# Org fills in the fields a front end lays out itself: category, time of day,
# the "Scheduled:"-style label, then the heading.  \x1f never occurs in org text.
PREFIX = "%c\x1f%t\x1f%s\x1f"


def shaped(ow: Orgwarrior) -> Orgwarrior:
    """OW, with the agenda shaped for a front end instead of the CLI.  The
    time grid is on for its now line; the front end drops the empty hours."""
    ow.config = dataclasses.replace(ow.config, prefix_format=PREFIX, tags="inline",
                                    time_grid=True)
    return ow


def setting(config: Config, key: str) -> tuple[object, str]:
    """(value, where it is, for messages) of a shared setting, None if unset.
    Each may also be under [web], orgwarrior-web's own table."""
    value, old = getattr(config, key), config.web.get(key)
    here, there = ("counts", "[web] counts") if key == "counts" else (f"[{key}]", f"[web.{key}]")
    if value is not None and old is not None:
        raise ConfigError(f"{here} and {there} are the same setting. Keep {here} and remove {there}")
    return (old, there) if value is None and old is not None else (value, here)


def key_table(ow: Orgwarrior) -> dict:
    """[keys] (a preset, and keys of one's own) over org agenda's."""
    keys, where = setting(ow.config, "keys")
    if keys is None:
        keys = {}
    if not isinstance(keys, dict):
        raise ConfigError(f'{where} has to be a table, like preset = "evil" or kill = "d d"')
    try:
        return keymap.resolve(keys, where)
    except keymap.KeysError as e:
        raise ConfigError(str(e)) from None


def is_file_query(query: str) -> bool:
    """A file's outline (projects.org, projects.org::ID), not an agenda view."""
    return bool(re.fullmatch(r"\S+\.org(::\S+)?", query.strip()))


def tab_row(ow: Orgwarrior) -> list[dict]:
    """The tabs, [{"label", "query", "count"}]: [tabs] in the config (label =
    anything orgwarrior takes, in order), else orgwarrior's views; count,
    from counts, whether the tab shows how many tasks it lists."""
    tabs, where = setting(ow.config, "tabs")
    if tabs is None:
        row = [{"label": v, "query": v} for v in ow.views()]
    else:
        if not isinstance(tabs, dict) or not tabs or not all(
                isinstance(q, str) and q.strip() for q in tabs.values()):
            raise ConfigError(f'{where} has to map tab labels to queries, like next = "next"')
        row = [{"label": label, "query": query.strip()} for label, query in tabs.items()]
    counts, where = setting(ow.config, "counts")
    if counts is None:
        counts = []
    if not isinstance(counts, list) or not all(isinstance(c, str) for c in counts):
        raise ConfigError(f'{where} has to be a list of tab labels, like counts = ["inbox"]')
    by_label = {t["label"]: t for t in row}
    for label in counts:
        if label not in by_label:
            raise ConfigError(f"{where} has {label!r}, which isn't one of the tabs")
        if is_file_query(by_label[label]["query"]):
            raise ConfigError(f"{where} has {label!r}, a file's outline: counts are for agenda views")
        by_label[label]["count"] = True
    return row


def saved_tabs_path() -> Path:
    """One file for every front end.  In orgwarrior-web's state folder, where
    its other state (tokens.json) is and older versions look."""
    state = os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state"
    return Path(state) / "orgwarrior-web/tabs.json"


class SavedTabs:
    """Tabs saved from a front end, [{"label", "query"}], after the config's
    (for someone who edits no files), reread when the file changes.  Not
    written into config.toml: it's often in a dotfiles repo, whose manager
    would undo it, and the stdlib reads TOML but can't write it.  PATH None:
    kept in memory only (tests)."""

    def __init__(self, path: Path | None = None):
        self.file, self._tabs = path and JsonFile(path, list), []

    def load(self) -> list[dict]:
        return self.file.load() if self.file else self._tabs

    def change(self, op: str, label: str, config: list[dict], query: str | None = None,
               to: str | None = None, step: int = 0, count: bool = False) -> list[dict]:
        """Add (LABEL, QUERY), rename (LABEL to TO), move (LABEL by STEP),
        count (show how many tasks it lists, or not) or remove a saved tab;
        CONFIG's tabs are the config's, not changed here."""
        tabs = [dict(t) for t in self.load()]
        taken = {t["label"] for t in config} | {t["label"] for t in tabs}
        label, to = (label or "").strip(), (to or "").strip()
        at = next((i for i, t in enumerate(tabs) if t["label"] == label), None)
        if op == "add":
            query = (query or "").strip()
            if not label:
                raise OrgwarriorError("A tab needs a label")
            if label in taken:
                raise OrgwarriorError(f"There's a tab {label!r} already")
            if not query:
                raise OrgwarriorError("A tab needs a query")
            tabs.append({"label": label, "query": query})
        elif at is None:
            if label in {t["label"] for t in config}:
                raise OrgwarriorError(f"{label!r} comes from config.toml, so change it there")
            raise OrgwarriorError(f"There's no saved tab {label!r}")
        elif op == "rename":
            if not to:
                raise OrgwarriorError("A tab needs a label")
            if to != label and to in taken:
                raise OrgwarriorError(f"There's a tab {to!r} already")
            tabs[at]["label"] = to
        elif op == "move":
            j = at + (1 if step > 0 else -1)
            if 0 <= j < len(tabs):
                tabs[at], tabs[j] = tabs[j], tabs[at]
        elif op == "remove":
            del tabs[at]
        elif op == "count":
            if is_file_query(tabs[at]["query"]):
                raise OrgwarriorError("A count is for an agenda view, not a file's outline")
            tabs[at]["count"] = bool(count)
        else:
            raise OrgwarriorError(f"{op!r} isn't a change to a tab")
        if self.file:
            self.file.save(tabs)
        else:
            self._tabs = tabs
        return tabs
