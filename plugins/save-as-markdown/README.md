# Save as Markdown

**Type:** Action · **Version:** 0.1.0 · **Tested on:** Open WebUI v0.13.5

A button under each response that downloads **that one response** as a `.md` file,
named after the chat and the date:

```text
Weekly report draft_2026-11-29.md
```

Open WebUI's own **Download** (chat menu) exports the whole chat as text, PDF or JSON;
**Copy** puts one response on the clipboard but leaves the file to you. This fills the
gap between them.

## Install

1. **Admin Panel → Functions → +**, paste the contents of
   [`save_as_markdown.py`](save_as_markdown.py), and save.
2. Switch the function **on**.
3. Attach it to models, either:
   - for every model: the function's **⋯** menu → **Global**, or
   - per model: **Workspace → Models →** edit a model **→ Actions** → tick *Save as Markdown*.

The button (a download arrow) appears under responses from those models.

## What it saves

- The response's Markdown exactly as the model wrote it — the same text **Copy** gives
  you with its default settings.
- **Reasoning and tool-call blocks are left out** by default. Some models' responses
  carry them inline as `<details type="reasoning">` / `type="tool_calls"`; the
  *STRIP_DETAILS* valve (on by default) removes those blocks and nothing else. A
  `<details>` block the model wrote as part of its answer is kept.

## File name

`<chat title>_<YYYY-MM-DD>.md`

- **Date** is the day the response was written, in the browser's local time zone.
- **Title** is the saved chat's title. Characters that Windows, macOS or Linux refuse in
  a file name (`\ / : * ? " < > |`) become spaces, and the title is cut at 80 characters.
- A **temporary chat** has no saved title, so it is named `response_<date>.md`. The same
  fallback applies if the title cannot be read for any reason — the download still
  happens.

## Valves

| Valve | Default | What it does |
|---|---|---|
| `STRIP_DETAILS` | `true` | Leave out embedded reasoning and tool-call blocks |

## What it touches

- **Server:** reads the title of the chat the button was clicked in, and only if that
  chat belongs to the user who clicked. Nothing is written, no file is stored, no
  network request is made.
- **Browser:** the server sends a short script that builds the file from the message
  text and triggers the download. The message text crosses as a JSON string literal, so
  nothing in a response can run as code.

## Troubleshooting

- **"Could not save the file: Client session disconnected."** or **"… Event call timed
  out …"** — the tab that clicked the button stopped answering before the download ran
  (closed, reloaded, or asleep in the background). Click again from an open tab.
- **"Saved …" appears but no file arrives** — the browser may be blocking automatic
  downloads for the site, which the page cannot detect. Allow downloads for your Open
  WebUI address and click again.

## Changelog

See the repository [CHANGELOG](../../CHANGELOG.md).
