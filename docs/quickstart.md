# Quickstart

Install `spine`, sign in, and run your first request against the Spine API.

## 1. Make an account and an API key

Sign in at [cerebellar.si/platform](https://cerebellar.si/platform) with a Google account. Your first sign-in creates your account and a personal organization.

Create an API key on the [API keys](https://cerebellar.si/platform/keys) page. The key starts with `mth_` and is displayed once, so copy it immediately. Spine stores only a fingerprint of the key and cannot display it again. If you lose a key, revoke it and create a new one.

## 2. Install the command-line tool

Run the install script on macOS or Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/cerebellar-ai/spine/main/install.sh | sh
```

The script installs `spine` in `~/.local/bin`. If that directory is not on your `PATH`, add it as instructed and open a new terminal. Verify the installation:

```sh
spine version
```

Other installation methods, including pinning `SPINE_VERSION=0.13.5` or building from source, are listed in the [spine README](https://github.com/cerebellar-ai/spine#install).

## 3. Sign the tool in

Run the login command:

```sh
spine auth login
```

The first time, `spine` asks you to accept the [Terms of Use](https://cerebellar.si/terms) and [Privacy Policy](https://cerebellar.si/privacy). Answer `y` to continue. It asks once on each machine.

It then prints a link that creates a key named after your machine and prompts for the key. Paste the key while input stays hidden. `spine` verifies the key with the server and saves it in `~/.spine/credentials.json` with owner-only permissions.

```text
Logged in as you@example.com (Your organization). Stored API key 'laptop' as the default credential.
```

You can also run `spine` with no arguments to open the [full-screen interface](cli.md#the-full-screen-interface). It opens the Projects and Experiences workspace with an overview bar, live Braille learning dashboard, and a `/` command menu.

## 4. Make a first request

Check your signed-in account:

```sh
spine auth whoami
```

```text
┌─────────────────┬──────────────────────────────────────┐
│ Property        ┆ Value                                │
╞═════════════════╪══════════════════════════════════════╡
│ Email           ┆ you@example.com                      │
│ User ID         ┆ 00000000-0000-0000-0000-000000000000 │
│ Organization    ┆ Your organization                    │
│ Organization ID ┆ 00000000-0000-0000-0000-000000000000 │
│ Type            ┆ personal                             │
│ Role            ┆ owner                                │
└─────────────────┴──────────────────────────────────────┘
```

If your email address appears, the connection works. Create a project and set it as the default for your current folder:

```sh
spine project create "Logistics" --summary "Fleet routing and inventory planning"
spine project use logistics
```

Then start your first always-on experience:

```sh
spine experience create "Delivery routing" \
  --brief "Assign each order to a vehicle to reduce late deliveries without overtime." \
  --current-method "The nearest free vehicle takes the order."
```

## 5. Run the same check from Python

Install the Python SDK:

```sh
pip install "git+https://github.com/cerebellar-ai/spine.git#subdirectory=sdk"
```

Call the API with the stored key:

```python
import spine

client = spine.Client()

me = client.whoami()
print(f"Connected as {me.email} ({me.org_name})")
print(f"Balance: {client.balance().usd} USD")
```

The SDK requires Python 3.9 or newer and has no external dependencies.

## Use an environment variable instead

On a server or in CI, pass the API key in an environment variable instead of running `spine auth login`. Both the command-line tool and the SDK read `SPINE_API_KEY`, which overrides any stored key:

```sh
export SPINE_API_KEY=mth_...
export SPINE_ACCEPT_TERMS=2026-12-19
spine auth status
```

`SPINE_ACCEPT_TERMS` accepts the [Terms of Use](https://cerebellar.si/terms) and [Privacy Policy](https://cerebellar.si/privacy) where nobody can answer the prompt. Its value is the version you accept. Without it the command-line tool stops with "Terms not accepted".

## Next

- [Command-line tool](cli.md) covers projects, experiences, the TUI, imports, `spine mcp`, billing, and output formats.
- [Python SDK](sdk.md) documents `spine.Client` in full.
- [Serving an experience](serving.md) shows how to call `decide`, `ask`, and `outcome`.
