<!--
Pull requests are squashed, so this body is what survives into the history.
Write it for the reviewer and for whoever reads `git log` in a year.
-->

Closes #

## What this changes and why

<!-- Why, not what — the diff already says what. If it fixes something, say how the
     defect showed itself. -->

## Where to look first

<!-- The part you are least sure of. -->

## Verification

- [ ] `scripts/check.sh` passes
- [ ] Installed on a real Open WebUI server and clicked through — version: <!-- e.g. v0.13.5 -->
- [ ] The plugin's `version` and CHANGELOG are updated (when a plugin changed)

<!-- Say what you tried on the server: which chats, which models, what you expected and
     what you saw. The tests cannot see Open WebUI; this line is the only evidence that
     the plugin works there. -->

## Rules from CONTRIBUTING

Tick only what the change touches.

- [ ] Header carries the six keys, and `required_open_webui_version` is a version it ran on
- [ ] No new `requirements:` (or the README says why)
- [ ] Touches only the clicked message and its chat — no other users, no network
- [ ] Errors reach the user as a notification
- [ ] Logic that runs without Open WebUI has a test

## Follow-ups

<!-- Anything deliberately left out, and why it is safe to leave. Delete if none. -->
