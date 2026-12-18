# Spine cookbook

This cookbook provides guides and examples for `spine` `0.10.0` and the Training Spine API by [Mythein](https://mythein.com). Spine organizes your work into persistent **Projects** and always-on **Experiences** that continuously learn from your data, accept plain-language updates, and serve live decisions. You reach the API through the `spine` CLI, full-screen TUI, stdio MCP server, or Python SDK. All of them live in [mythein/spine](https://github.com/mythein/spine).

![Spine 0.10.0 full-screen terminal interface framed on a pastel art-gray backdrop: the sign-in screen, the empty workspace with the animated Braille Mythein mascot and speech bubble, creating a project and experience, the interactive Projects and Experiences workspace with plain-language status, clarifying questions, live serving, and test decisions.](assets/interface/spine-showcase.gif)

!!! note "Where things stand"

    Background training and live serving are enabled gradually across organizations. Every account can manage API keys, inspect prepaid balances, review usage, and organize projects. The [serving guide](serving.md) documents the commands already in `spine` `0.10.0`.

## Start here

| Guide | What it covers |
| --- | --- |
| [Quickstart](quickstart.md) | Install `spine`, sign in, and make your first request in about two minutes. |
| [Command-line tool](cli.md) | Every `spine` command, the full-screen TUI with the animated mascot, trace imports, `spine mcp`, and exit codes. |
| [Python SDK](sdk.md) | `spine.Client`, projects, experiences, imports, decisions, credentials, and errors. |
| [Serving an experience](serving.md) | Turn live serving on and off, request decisions, ask plain-language questions, and report outcomes. |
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
| **Use it for** | Signing in, managing projects and experiences, launching the full-screen TUI, importing traces or datasets, running the `spine mcp` server, and calling `decide`, `ask`, and `outcome` | Calling the same API from your own Python programs |
| **Install** | `curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh \| sh` | `pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"` |
| **Guide** | [Command-line tool](cli.md) | [Python SDK](sdk.md) |

Both tools read the same stored API key. Signing in once with `spine auth login` works for both.
