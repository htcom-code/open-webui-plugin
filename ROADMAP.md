# Roadmap

This collection grows one plugin at a time, each one answering something that came up
while actually using Open WebUI. There is no list of plugins to reach.

## Shipped

- **Save as Markdown** (Action) — download one response as a `.md` file named after the
  chat. The built-in download only covers the whole chat, as text, PDF or JSON.

## Planned

Nothing queued. New plugins start as an issue describing something Open WebUI could not do.

## 🚫 Not planned, and why

Each line says what would change the answer. If you have that case, an issue is worth
opening anyway.

| Not planned | Because | What would change it |
|---|---|---|
| Changes to Open WebUI itself | Everything here installs by pasting a file into a stock server. A plugin that needs a patched server is not a plugin | Nothing — propose those upstream |
| A shared library that plugins import | Users paste one file; there is nowhere for an import to resolve. Duplicated helpers are the price, paid on purpose | Open WebUI gaining a way to install multi-file plugins |
| A package on PyPI | Open WebUI does not install Functions from packages | The same |
| Support for every older Open WebUI version | Plugin interfaces change between minor releases, and only a version that was actually run on is claimed | A concrete need on a specific version — say which |
| Plugins that send data to third-party services by default | The trust model in SECURITY.md is "this code, on your server". A default that leaves the server breaks it | An opt-in valve, off by default, named in the README |
