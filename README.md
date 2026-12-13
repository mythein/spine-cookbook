<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
  <img src=".github/assets/banner-light.png" width="100%" alt="Spine Cookbook: guides and examples for training and serving with Spine. A print of a mountain with several ways up to a flag on its summit.">
</picture>

# Spine cookbook

Guides and examples for the Training Spine API by [Mythein](https://mythein.com):
the `spine` command-line tool and the Python SDK. The tool and the SDK
themselves live in [mythein/spine](https://github.com/mythein/spine).

Read it as a site at **[cookbook.mythein.com](https://cookbook.mythein.com)**:
the same pages with search, a dark mode and the Markdown of every page one
click away.

<img src="docs/assets/interface/spine.gif" width="100%" alt="The spine full-screen interface: signing in with an API key, listing a grocery chain's tasks and training runs, following a delivery-routing run to its end, and listing the trained models.">

<sub>`spine` 0.6.0 at a terminal, with a made-up account. The
[command-line guide](docs/cli.md#the-full-screen-interface) shows how to use it.</sub>

## Where things stand

Training runs and serving are not open yet. Today an account gives you API
keys, a balance and the usage and billing views. The serving guide describes
what is in the tool and the API already and says what waits for serving to
open.

## Start here

| | |
| --- | --- |
| [Quickstart](docs/quickstart.md) | Install, sign in and make a first request, in about two minutes. |
| [Command-line tool](docs/cli.md) | Every `spine` command, its output and its exit codes. |
| [Python SDK](docs/sdk.md) | `spine.Client`, credentials, errors. |
| [Serving a model](docs/serving.md) | Turn a trained model on and off, ask it for decisions, and call it from an OpenAI client. |

## Examples

| | |
| --- | --- |
| [`examples/first_connection.py`](examples/first_connection.py) | Check that a key works and print whose it is. |
| [`examples/usage_report.py`](examples/usage_report.py) | Add up the last seven days of GPU time by GPU type. |
| [`examples/ask_a_model.py`](examples/ask_a_model.py) | Turn a model on, ask it for a decision and turn it off again. |

Run one after the quickstart:

```sh
python examples/first_connection.py
```

## The site

The pages in `docs/` are built into [cookbook.mythein.com](https://cookbook.mythein.com)
with Material for MkDocs on every push to `main` (`.github/workflows/docs.yml`).
To see a change before it is pushed:

```sh
pip install -r requirements-docs.txt
mkdocs serve
```

`mkdocs build --strict` fails on a broken link. A page is listed in
`mkdocs.yml`; an example file is shown on the examples page with a line
`{{ example: examples/<file> }}`.

## Getting help

Open an issue in this repository for a guide that is missing or wrong, and in
[mythein/spine](https://github.com/mythein/spine/issues) for a bug in the
tool or the SDK. For anything about your account, write to hello@mythein.com.
