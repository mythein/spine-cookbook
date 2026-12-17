# Spine cookbook

This cookbook provides guides and examples for the Training Spine API by [Mythein](https://mythein.com). You reach the API through the `spine` command-line tool or the Python SDK. Both packages live in [mythein/spine](https://github.com/mythein/spine).

![The spine full-screen interface framed on a pastel art-gray backdrop: signing in with an API key, importing a Hugging Face dataset and scored Langfuse traces into a task, listing tasks and training runs, watching a run in the live Braille training dashboard with score curves, throughput, checkpoints and events, and listing trained models.](assets/interface/spine-showcase.gif)

!!! note "Where things stand"

    Training runs and model serving are not open to all accounts yet. Every account can manage API keys, inspect prepaid balances, review usage, and create tasks. The serving guide documents the commands already in `spine` and notes what requires serving access.

## Start here

| Guide | What it covers |
| --- | --- |
| [Quickstart](quickstart.md) | Install `spine`, sign in, and make your first request in about two minutes. |
| [Command-line tool](cli.md) | Every `spine` command, its output format, and its exit codes. |
| [Python SDK](sdk.md) | `spine.Client`, tasks, worlds, training runs, credentials, and errors. |
| [Serving a model](serving.md) | Turn a trained model on and off, request decisions, and call it from an OpenAI client. |
| [Examples](examples.md) | Short Python programs you can run after the quickstart. |

## In one minute

Install the command-line tool, sign in with an API key from the [console](https://mythein.com/platform/keys), and verify the connection:

```sh
curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh | sh
spine auth login
spine auth whoami
```

Run the same check in Python:

```python
import spine

client = spine.Client()
me = client.whoami()
print(f"Connected as {me.email} ({me.org_name})")
```

The [quickstart](quickstart.md) walks through each step in detail.

## The tool and the SDK

| | Command-line tool | Python SDK |
| --- | --- | --- |
| **Package** | `spine`, a single binary with no runtime dependencies | `mythein-spine`, imported in Python as `spine` |
| **Use it for** | Signing in, creating tasks, importing traces or datasets, listing worlds, watching live training runs, and managing served models | Calling the same API from your own Python programs |
| **Install** | `curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh \| sh` | `pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"` |
| **Guide** | [Command-line tool](cli.md) | [Python SDK](sdk.md) |

Both tools read the same stored API key. Signing in once with `spine auth login` works for both.
