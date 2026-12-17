<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" width="100%" alt="Spine cookbook guides and examples for training and serving with Spine.">
</picture>

# Spine cookbook

This repository contains guides and examples for the Training Spine API by [Mythein](https://mythein.com). You call the API through the `spine` command-line tool or the Python SDK, both developed in [mythein/spine](https://github.com/mythein/spine).

You can read these guides as a website at **[cookbook.mythein.com](https://cookbook.mythein.com)**. The site adds search, dark mode, and a Markdown download button on every page.

<img src="docs/assets/interface/spine-showcase.gif" width="100%" alt="The spine full-screen interface framed on a pastel art-gray backdrop: signing in with an API key, importing a Hugging Face dataset and scored Langfuse traces into a task, listing tasks and training runs, watching a run in the live Braille training dashboard with score curves, throughput, checkpoints and events, and listing trained models.">

## Where things stand

Training runs and model serving are not open to all accounts yet. Every account can manage API keys, inspect prepaid balances, review usage, and create tasks. The serving guide documents the commands and SDK calls that are already in `spine` and notes what requires serving access.

## Start here

| Guide | What it covers |
| --- | --- |
| [Quickstart](docs/quickstart.md) | Install `spine`, sign in, and make your first request in about two minutes. |
| [Command-line tool](docs/cli.md) | Every `spine` command, its output format, and its exit codes. |
| [Python SDK](docs/sdk.md) | `spine.Client`, tasks, worlds, training runs, credentials, and errors. |
| [Serving a model](docs/serving.md) | Turn a trained model on and off, request decisions, and call it from an OpenAI client. |

## Examples

| File | What it does |
| --- | --- |
| [`examples/first_connection.py`](examples/first_connection.py) | Verifies an API key and prints the account and organization name. |
| [`examples/usage_report.py`](examples/usage_report.py) | Sums the last seven days of GPU time by GPU type. |
| [`examples/ask_a_model.py`](examples/ask_a_model.py) | Turns a model on, requests a decision, and restores the prior serving state. |
| [`examples/import_traces.py`](examples/import_traces.py) | Imports Langfuse traces or a Hugging Face dataset split and prints live training metrics. |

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
