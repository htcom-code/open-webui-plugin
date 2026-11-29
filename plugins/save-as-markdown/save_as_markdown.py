"""
title: Save as Markdown
author: htcom-code
author_url: https://github.com/htcom-code/open-webui-plugin
version: 0.1.0
required_open_webui_version: 0.13.5
license: MIT
description: Download one response as a .md file, named after the chat title and the date.
icon_url: data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgc3Ryb2tlPSJjdXJyZW50Q29sb3IiIHN0cm9rZS13aWR0aD0iMS41IiBzdHJva2UtbGluZWNhcD0icm91bmQiIHN0cm9rZS1saW5lam9pbj0icm91bmQiPjxwYXRoIGQ9Ik0xMiAzdjEybTAgMC00LTRtNCA0IDQtNCIvPjxwYXRoIGQ9Ik00IDE3djJhMiAyIDAgMCAwIDIgMmgxMmEyIDIgMCAwIDAgMi0ydi0yIi8+PC9zdmc+
"""

from __future__ import annotations

import inspect
import json
import logging
import re
from collections.abc import Awaitable, Callable
from typing import Any

from pydantic import BaseModel, Field

log = logging.getLogger(__name__)

# Chat IDs that never have a row in the chats table, so there is no saved title to read.
# Mirrors open_webui/utils/chat_id.py (NON_SAVED_CHAT_ID_PREFIXES) in v0.13.5.
UNSAVED_CHAT_PREFIXES = ("temporary:", "local:", "channel:", "folder:")

FALLBACK_STEM = "response"
MAX_STEM_LENGTH = 80

# Characters Windows, macOS or Linux refuse in a file name, plus control characters.
_FORBIDDEN = re.compile(r'[\\/:*?"<>|\x00-\x1f\x7f]')
_WINDOWS_RESERVED = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}

# Blocks Open WebUI embeds in a response's text for reasoning and tool activity. Newer
# servers keep these out of the text a button receives, but responses saved by older
# versions still carry them.
_DETAILS_BLOCK = re.compile(
    r'<details\s+type="(?:reasoning|code_interpreter|tool_calls)"[^>]*>.*?</details>\s*',
    re.DOTALL,
)


def safe_filename_stem(title: str | None, max_length: int = MAX_STEM_LENGTH) -> str:
    """Turn a chat title into something every common OS accepts as a file name."""
    stem = _FORBIDDEN.sub(" ", title or "")
    stem = re.sub(r"\s+", " ", stem).strip().strip(".")
    stem = stem[:max_length].rstrip(" .")
    if not stem:
        return FALLBACK_STEM
    if stem.split(".")[0].upper() in _WINDOWS_RESERVED:
        stem = f"_{stem}"
    return stem


def strip_details(markdown: str) -> str:
    """Remove embedded reasoning and tool-call blocks, keeping the answer itself."""
    return _DETAILS_BLOCK.sub("", markdown).strip()


def find_message(body: dict) -> dict | None:
    """The message whose button was clicked: `body["id"]` among `body["messages"]`."""
    target = body.get("id")
    for message in body.get("messages") or []:
        if message.get("id") == target:
            return message
    return None


def download_script(content: str, stem: str, timestamp: int | float | None) -> str:
    """JavaScript that saves `content` in the browser as `<stem>_<YYYY-MM-DD>.md`.

    Every value crosses into the script as a JSON literal, so message text cannot end
    the string it sits in. The date is formatted in the browser so it is the user's
    local date, not the server's.
    """
    return f"""
try {{
  const content = {json.dumps(content)};
  const stem = {json.dumps(stem)};
  const ts = {json.dumps(timestamp)};
  const d = typeof ts === "number" ? new Date(ts * 1000) : new Date();
  const pad = (n) => String(n).padStart(2, "0");
  const date = `${{d.getFullYear()}}-${{pad(d.getMonth() + 1)}}-${{pad(d.getDate())}}`;
  const filename = `${{stem}}_${{date}}.md`;
  const blob = new Blob([content], {{ type: "text/markdown;charset=utf-8" }});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.style.display = "none";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 10000);
  return {{ ok: true, filename }};
}} catch (e) {{
  return {{ ok: false, error: String(e) }};
}}
"""


async def chat_title(chat_id: str | None, user_id: str | None) -> str | None:
    """The saved chat's title, read only if the chat belongs to the user who clicked."""
    if not chat_id or not user_id or chat_id.startswith(UNSAVED_CHAT_PREFIXES):
        return None
    try:
        from open_webui.models.chats import Chats

        chat = Chats.get_chat_by_id_and_user_id(chat_id, user_id)
        if inspect.isawaitable(chat):
            chat = await chat
        return chat.title if chat else None
    except Exception:
        log.exception("save-as-markdown: could not read the chat title")
        return None


class Action:
    class Valves(BaseModel):
        STRIP_DETAILS: bool = Field(
            default=True,
            description=(
                "Leave out reasoning and tool-call blocks that some models embed in the "
                "response text."
            ),
        )

    def __init__(self):
        self.valves = self.Valves()

    async def action(
        self,
        body: dict,
        __user__: dict | None = None,
        __event_emitter__: Callable[[dict], Awaitable[Any]] | None = None,
        __event_call__: Callable[[dict], Awaitable[Any]] | None = None,
    ) -> None:
        async def notify(kind: str, text: str) -> None:
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "notification", "data": {"type": kind, "content": text}}
                )

        message = find_message(body)
        content = (message or {}).get("content") or ""
        if self.valves.STRIP_DETAILS:
            content = strip_details(content)
        if not content.strip():
            await notify("warning", "This response has no text to save.")
            return None

        if __event_call__ is None:
            await notify("error", "Save as Markdown needs a browser session to download into.")
            return None

        title = await chat_title(body.get("chat_id"), (__user__ or {}).get("id"))
        stem = safe_filename_stem(title)
        result = await __event_call__(
            {
                "type": "execute",
                "data": {"code": download_script(content, stem, message.get("timestamp"))},
            }
        )

        if isinstance(result, dict) and result.get("ok"):
            await notify("success", f"Saved {result.get('filename')}")
        else:
            reason = result.get("error") if isinstance(result, dict) else None
            log.warning("save-as-markdown: browser download failed: %s", reason or result)
            await notify(
                "error", f"Could not save the file: {reason or 'no reply from the browser'}"
            )
        return None
