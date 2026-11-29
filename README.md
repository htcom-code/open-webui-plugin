# Open WebUI Plugins

[![CI](https://github.com/htcom-code/open-webui-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/htcom-code/open-webui-plugin/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Small plugins for [Open WebUI](https://github.com/open-webui/open-webui) that fill gaps
in the built-in features. Each one is a single file you paste into Open WebUI; nothing
here changes Open WebUI itself.

Each plugin lives in its own folder under `plugins/` with a README that says
what it does, which Open WebUI version it was tested against, and where to install it.

## Plugins

| Plugin | What it does | Type |
|---|---|---|
| [Save as Markdown](plugins/save-as-markdown/) | A button under a response that downloads that response as a `.md` file named after the chat and the date | Action |

## Installing a plugin

1. Open the plugin's folder and read its README — it names the type and the minimum
   Open WebUI version.
2. Copy the contents of the plugin's `.py` file.
3. Paste it where the type belongs:

   | Type | What it is | Where to install |
   |---|---|---|
   | **Action** | A button under a response message | Admin Panel → Functions → **+** |
   | **Filter** | Changes a message before the model sees it or before you do | Admin Panel → Functions → **+** |
   | **Pipe** | A custom model endpoint | Admin Panel → Functions → **+** |
   | **Tool** | Something the model can call | Workspace → Tools → **+** |

4. Enable it. A Function is off until you switch it on, and an Action or Filter also has
   to be attached to a model — either globally (the **⋯** menu on the function → *Global*)
   or per model (Workspace → Models → edit → *Actions* / *Filters*).

⚠️ A Function runs as Python **inside your Open WebUI server, with the server's
permissions**. Read the file before you paste it — that is true of this repository and of
any other. [SECURITY.md](SECURITY.md) says what these plugins do and do not touch.

## Compatibility

Every plugin's header carries `required_open_webui_version`, and Open WebUI refuses to
install a plugin on an older server. Each README also names the version it was last
tested against. Open WebUI changes its plugin interfaces between minor releases, so a
newer server is likely to work but is not promised.

## Contributing

Bugs and ideas are welcome as issues. Pull requests follow
[CONTRIBUTING.md](CONTRIBUTING.md) — an issue comes first, and `scripts/check.sh` is the
same gate CI runs.

## License

[MIT](LICENSE). Open WebUI itself is a separate project under its own license.
