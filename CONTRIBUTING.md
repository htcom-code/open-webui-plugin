# Contributing

Thanks for looking. This is a small collection kept by one person, so the process is
short — but it is followed for every change, including the maintainer's own.

## The flow

1. **Open an issue first.** Use the bug or feature template. A pull request without an
   issue is asked to open one; the issue is where "should this exist" gets decided, so
   the review can be about "is this right".
2. **Branch** from `main` as `<type>/<issue-number>-<short-description>`, for example
   `feat/1-save-as-markdown` or `fix/12-empty-title`. Lowercase, hyphens.
3. **Commit** in [Conventional Commits](https://www.conventionalcommits.org/) form:
   `feat(save-as-markdown): …`, `fix: …`, `docs: …`, `ci: …`. The scope is the plugin
   folder name when the change is inside one plugin.
4. **Open a pull request** that says `Closes #N` (or `Refs #N` when it only partly
   addresses the issue). Pull requests are squashed, so the title becomes the commit
   subject on `main` and the body is what survives into the history.
5. **`ci-complete` must pass.** `main` is protected for everyone, the maintainer
   included; nothing reaches it except through a pull request.

## Where things are

```text
plugins/<name>/
  <name with underscores>.py   the file a user pastes into Open WebUI
  README.md                    what it does, tested version, how to install
tests/                         pytest suites — repository rules and per-plugin logic
scripts/check.sh               the local gate; CI runs the same script
```

A plugin is **one self-contained file**. Users install it by pasting, so it cannot
import anything from this repository — shared code would have to be copied, and that is
accepted on purpose.

## Rules a plugin keeps

These are what `tests/test_repository.py` enforces or what review checks by hand:

1. **Header first.** The module docstring carries `title`, `author`, `version`,
   `required_open_webui_version`, `license` and `description`. Open WebUI reads it; the
   repository test reads it too.
2. **`required_open_webui_version` is a version it was actually run on.** Not a guess
   at the oldest one that might work.
3. **No third-party packages** unless the README explains why. A `requirements:` line
   makes Open WebUI `pip install` into the server on load.
4. **Only touch what the user asked for.** An Action works on the message it was clicked
   on and the chat it belongs to — never other users' data, never the network, unless
   the README says so up front.
5. **Fail visibly.** An error reaches the user as a notification, not only as a server
   log line.
6. **Logic that can be tested without Open WebUI is.** Import from `open_webui` inside
   the function that needs it, so the module loads under plain pytest.

## Checking locally

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
scripts/check.sh
```

`scripts/check.sh` runs `ruff check`, `ruff format --check`, a byte-compile of every
plugin and `pytest`. CI runs the same script on Python 3.11 and 3.12 — the versions
Open WebUI supports.

The tests cannot prove a plugin works inside Open WebUI. Before a plugin's version goes
up, it is installed on a real server of the version its README names and clicked
through; the pull request says what was tried.

## Releases

There are no packages. A plugin's `version` in its header is what users see in Open
WebUI, and [CHANGELOG.md](CHANGELOG.md) records each change per plugin.
