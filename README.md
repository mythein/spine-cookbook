<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" width="100%" alt="Spine cookbook guides and examples for training and serving with Spine.">
</picture>

# Spine cookbook

This repository contains guides and examples for `spine` `0.10.0` and the Training Spine API by [Mythein](https://mythein.com). Spine is built around persistent **Projects** (shared context) and always-on **Experiences** (learners that absorb updates and files, ask clarifying questions, and serve live decisions). You reach the API through the `spine` CLI, full-screen TUI, stdio MCP server, or Python SDK, all developed in [mythein/spine](https://github.com/mythein/spine).

You can read these guides as a website at **[cookbook.mythein.com](https://cookbook.mythein.com)**. The site adds search, dark mode, and a Markdown download button on every page.

<img src="docs/assets/interface/spine-showcase.gif" width="100%" alt="Spine 0.10.0 full-screen terminal interface framed on a pastel art-gray backdrop: the sign-in screen, the empty workspace with the animated Braille Mythein mascot and speech bubble, creating a project and experience, the interactive Projects and Experiences workspace with plain-language status, clarifying questions, live serving, and test decisions.">

## Where things stand

Background training and live serving are enabled gradually across organizations. Every account can manage API keys, inspect prepaid balances, review usage, and organize projects. The [serving guide](docs/serving.md) covers the live decision, question, and outcome commands in `spine` `0.10.0`.

## Start here

| Guide | What it covers |
| --- | --- |
| [Quickstart](docs/quickstart.md) | Install `spine`, sign in, and make your first request in about two minutes. |
| [Command-line tool](docs/cli.md) | Every `spine` command, the full-screen TUI and animated mascot, imports, MCP server, and exit codes. |
| [Python SDK](docs/sdk.md) | `spine.Client`, projects, experiences, trace and dataset imports, credentials, and errors. |
| [Serving an experience](docs/serving.md) | Turn live serving on and off, request decisions, ask plain-language questions, and report outcomes. |

## Examples

| File | What it does |
| --- | --- |
| [`examples/first_connection.py`](examples/first_connection.py) | Verifies an API key and prints the account, organization, and balance. |
| [`examples/usage_report.py`](examples/usage_report.py) | Sums the last seven days of GPU time by GPU type. |
| [`examples/ask_an_experience.py`](examples/ask_an_experience.py) | Turns serving on if needed, requests a decision from an experience, and restores the prior serving state. |
| [`examples/import_traces.py`](examples/import_traces.py) | Imports Langfuse traces or a Hugging Face dataset split into an experience (or exports locally) and follows status. |

Run an example after completing the quickstart:

```sh
python examples/first_connection.py
```

## Building the site

GitHub Actions builds `docs/` into [cookbook.mythein.com](https://cookbook.mythein.com) with Material for MkDocs on every push to `main` via `.github/workflows/docs.yml`. To preview a change locally, run:

```sh
pip install -r requirements-docs.txt
mkdocs serve
```

`mkdocs build --strict` fails on any broken link. List every page in `mkdocs.yml`, and embed example scripts on the examples page with `{{ example: examples/<file> }}`.

## Getting help

Open an issue in this repository if a guide is missing or wrong. Open an issue in [mythein/spine](https://github.com/mythein/spine/issues) for a bug in the command-line tool or the Python SDK. Write to hello@mythein.com for account questions.
