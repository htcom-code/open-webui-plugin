"""save-as-markdown: file naming, content cleanup, and the script handed to the browser."""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess

import pytest
from conftest import load_plugin

plugin = load_plugin("save-as-markdown")


# --- file names --------------------------------------------------------------------


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Weekly report draft", "Weekly report draft"),
        ("주간 보고서 초안", "주간 보고서 초안"),
        ('a/b\\c:d*e?f"g<h>i|j', "a b c d e f g h i j"),
        ("  tabs\tand\nnewlines  ", "tabs and newlines"),
        ("...hidden", "hidden"),
        ("trailing dots...", "trailing dots"),
        ("", "response"),
        (None, "response"),
        ("///", "response"),
        ("CON", "_CON"),
        ("nul.txt", "_nul.txt"),
        ("x" * 200, "x" * 80),
    ],
)
def test_safe_filename_stem(title, expected):
    assert plugin.safe_filename_stem(title) == expected


def test_stem_cut_does_not_leave_a_trailing_space():
    assert plugin.safe_filename_stem("a" * 79 + " b", max_length=80) == "a" * 79


# --- content -----------------------------------------------------------------------


def test_strip_details_removes_reasoning_and_tool_blocks():
    text = (
        '<details type="reasoning" done="true" duration="3">\n<summary>Thought</summary>\n'
        "thinking...\n</details>\n"
        "# Answer\n\nBody.\n"
        '<details type="tool_calls" done="true" id="x">\n<summary>Tool</summary>\n</details>\n'
    )
    assert plugin.strip_details(text) == "# Answer\n\nBody."


def test_strip_details_keeps_details_the_model_wrote():
    text = "<details>\n<summary>More</summary>\nkept\n</details>"
    assert plugin.strip_details(text) == text


def test_find_message_picks_the_clicked_one():
    body = {
        "id": "b",
        "messages": [{"id": "a", "content": "q"}, {"id": "b", "content": "answer"}],
    }
    assert plugin.find_message(body)["content"] == "answer"
    assert plugin.find_message({"id": "z", "messages": body["messages"]}) is None


# --- the browser script ------------------------------------------------------------

# A stand-in for the page: records what the anchor would download instead of saving it.
NODE_HARNESS = r"""
const captured = {};
globalThis.URL.createObjectURL = (blob) => { captured.blob = blob; return "blob:x"; };
globalThis.URL.revokeObjectURL = () => {};
globalThis.setTimeout = () => {};
globalThis.document = {
  body: { appendChild() {} },
  createElement() {
    return { style: {}, click() { captured.download = this.download; }, remove() {} };
  },
};
process.env.TZ = "Asia/Seoul";
const run = new Function(`return (async () => { ${CODE} })()`);
const result = await run();
const text = captured.blob ? await captured.blob.text() : null;
console.log(JSON.stringify({ result, download: captured.download, text,
  type: captured.blob && captured.blob.type }));
"""


def run_in_node(code: str) -> dict:
    script = f"const CODE = {json.dumps(code)};\n" + NODE_HARNESS
    out = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=True,
        env={"TZ": "Asia/Seoul", "PATH": os.environ.get("PATH", "")},
    )
    return json.loads(out.stdout)


needs_node = pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")

HOSTILE = 'quote " backslash \\ backtick ` ${alert(1)} </script>   line\n# 제목\n'


@needs_node
def test_script_downloads_exact_content_with_local_date():
    # 2026-11-28 23:30 UTC is already 2026-11-29 in Seoul: the date must be the user's.
    ts = 1795908600
    code = plugin.download_script(HOSTILE, "My chat", ts)
    got = run_in_node(code)
    assert got["result"] == {"ok": True, "filename": "My chat_2026-11-29.md"}
    assert got["download"] == "My chat_2026-11-29.md"
    assert got["text"] == HOSTILE
    assert got["type"].startswith("text/markdown")


@needs_node
def test_script_without_timestamp_still_names_the_file():
    got = run_in_node(plugin.download_script("x", "s", None))
    assert got["result"]["ok"] is True
    assert got["result"]["filename"].startswith("s_20")


# --- the action, end to end without a server ----------------------------------------


def run_action(body, event_call_result, valves=None):
    action = plugin.Action()
    if valves:
        action.valves = action.Valves(**valves)
    events, calls = [], []

    async def emitter(event):
        events.append(event)

    async def caller(event):
        calls.append(event)
        return event_call_result

    asyncio.run(
        action.action(body, __user__={"id": "u1"}, __event_emitter__=emitter, __event_call__=caller)
    )
    return events, calls


BODY = {
    "id": "m2",
    "chat_id": "temporary:session",
    "messages": [
        {"id": "m1", "role": "user", "content": "q"},
        {
            "id": "m2",
            "role": "assistant",
            "content": '<details type="reasoning">\nhmm\n</details>\n# Hi',
            "timestamp": 1795908600,
        },
    ],
}


def test_action_sends_one_execute_and_reports_success():
    events, calls = run_action(BODY, {"ok": True, "filename": "response_2026-11-29.md"})
    assert len(calls) == 1 and calls[0]["type"] == "execute"
    code = calls[0]["data"]["code"]
    assert json.dumps("# Hi") in code
    assert "hmm" not in code
    assert json.dumps("response") in code  # temporary chat: no saved title
    assert events[-1]["data"] == {"type": "success", "content": "Saved response_2026-11-29.md"}


def test_action_keeps_details_when_valve_is_off():
    _, calls = run_action(BODY, {"ok": True, "filename": "f"}, {"STRIP_DETAILS": False})
    assert "hmm" in calls[0]["data"]["code"]


def test_action_reports_browser_failure():
    events, _ = run_action(BODY, {"error": "Client session disconnected."})
    assert events[-1]["data"]["type"] == "error"
    assert "Client session disconnected." in events[-1]["data"]["content"]


def test_action_with_empty_response_downloads_nothing():
    body = {**BODY, "messages": [{"id": "m2", "content": "  "}]}
    events, calls = run_action(body, None)
    assert calls == []
    assert events[-1]["data"]["type"] == "warning"


def test_saved_chat_title_is_read_for_the_clicking_user(monkeypatch):
    seen = {}

    class FakeChats:
        @staticmethod
        async def get_chat_by_id_and_user_id(chat_id, user_id):
            seen["args"] = (chat_id, user_id)
            return type("Chat", (), {"title": "Plan: Q1/Q2"})()

    import sys
    import types

    chats = types.ModuleType("open_webui.models.chats")
    chats.Chats = FakeChats
    for name in ("open_webui", "open_webui.models"):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    monkeypatch.setitem(sys.modules, "open_webui.models.chats", chats)

    _, calls = run_action({**BODY, "chat_id": "c-123"}, {"ok": True, "filename": "f"})
    assert seen["args"] == ("c-123", "u1")
    assert json.dumps("Plan Q1 Q2") in calls[0]["data"]["code"]


def test_title_lookup_failure_falls_back_instead_of_failing(monkeypatch):
    import sys
    import types

    class BrokenChats:
        @staticmethod
        async def get_chat_by_id_and_user_id(chat_id, user_id):
            raise RuntimeError("database is down")

    chats = types.ModuleType("open_webui.models.chats")
    chats.Chats = BrokenChats
    for name in ("open_webui", "open_webui.models"):
        monkeypatch.setitem(sys.modules, name, types.ModuleType(name))
    monkeypatch.setitem(sys.modules, "open_webui.models.chats", chats)

    _, calls = run_action({**BODY, "chat_id": "c-123"}, {"ok": True, "filename": "f"})
    assert json.dumps("response") in calls[0]["data"]["code"]
