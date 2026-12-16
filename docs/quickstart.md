# Quickstart

Install `spine`, sign in, and run your first request against the Spine API.

## 1. Make an account and an API key

Sign in at [mythein.com/platform](https://mythein.com/platform) with a Google account. Your first sign-in creates your account and a personal organization.

Create an API key on the [API keys](https://mythein.com/platform/keys) page. The key starts with `mth_` and is displayed once, so copy it immediately. Mythein stores only a fingerprint of the key and cannot display it again. If you lose a key, revoke it and create a new one.

## 2. Install the command-line tool

Run the install script on macOS or Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh | sh
```

The script installs `spine` in `~/.local/bin`. If that directory is not on your `PATH`, add it as instructed and open a new terminal. Verify the installation:

```sh
spine version
```

Other installation methods, including building from source, are listed in the [spine README](https://github.com/mythein/spine#install).

## 3. Sign the tool in

Run the login command:

```sh
spine auth login
```

The command prints a link that creates a key named after your machine, then prompts for the key. Paste the key while input stays hidden. `spine` verifies the key with the server and saves it in `~/.spine/credentials.json` with owner-only permissions.

```text
Logged in as you@example.com (Your organization). Stored API key 'laptop' as the default credential.
```

You can also run `spine` with no arguments to open the [full-screen interface](cli.md#the-full-screen-interface). It signs you in the same way, gives you a `/` command menu for tasks, worlds, imports, runs, and models, and opens a live Braille dashboard when watching a training run.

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
└─────────────────┴──────────────────────────────────────┘
```

If your email address appears, the connection works.

## 5. Run the same request from Python

Install the Python SDK:

```sh
pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"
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
spine auth status
```

## Next

- [Command-line tool](cli.md) covers tasks, worlds, training runs, billing, and output formats.
- [Python SDK](sdk.md) documents `spine.Client` in full.
