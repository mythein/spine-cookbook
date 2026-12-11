# Spine Cookbook

Guides and examples for the Training Spine API by [Mythein](https://mythein.com).
Spine is how you reach it: the `spine` command-line tool and the Python SDK.
Both live in [mythein/spine](https://github.com/mythein/spine); this cookbook
shows how to use them.

!!! note "Where things stand"

    Training runs and serving are not open yet. Today an account gives you API
    keys, a balance and the usage and billing views. The serving guide describes
    what is in the tool and the API already, and says what waits for serving to
    open.

## Start here

| | |
| --- | --- |
| [Quickstart](quickstart.md) | Install, sign in and make a first request, in about two minutes. |
| [Command-line tool](cli.md) | Every `spine` command, its output and its exit codes. |
| [Python SDK](sdk.md) | `spine.Client`, credentials, errors. |
| [Serving a model](serving.md) | Turn a trained model on and off, ask it for decisions, and call it from an OpenAI client. |
| [Examples](examples.md) | Short programs you can run after the quickstart. |

## In one minute

Install the tool, sign in with an API key from the
[console](https://mythein.com/platform/keys), and check the connection:

```sh
curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh | sh
spine auth login
spine auth whoami
```

The same from Python:

```python
import spine

client = spine.Client()
me = client.whoami()
print(f"Connected as {me.email} ({me.org_name})")
```

The [quickstart](quickstart.md) walks through each step.

## The tool and the SDK

| | Command-line tool | Python SDK |
| --- | --- | --- |
| **What** | `spine`, one file, no runtime needed | `spine`, a Python package |
| **Use it for** | Signing in, looking at your account, turning models on and off | The same from your own programs |
| **Install** | `curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh \| sh` | `pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"` |
| **Guide** | [Command-line tool](cli.md) | [Python SDK](sdk.md) |

Both read the same stored key, so signing in once with `spine auth login` is
enough for either.
