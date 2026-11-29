# Changelog

All notable changes to this repository are recorded here, per plugin. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and each plugin's `version`
follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Repository baseline: contribution flow, security policy, issue and pull request
  templates, and CI (`ruff`, byte-compile, `pytest`, gated by `ci-complete`).
- `tests/test_repository.py` — every plugin folder must carry a README and one `.py` file
  whose header names `title`, `author`, `version`, `required_open_webui_version`,
  `license` and `description`.
