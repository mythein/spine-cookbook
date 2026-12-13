# Quickstart

From nothing to a first request against the Spine API.

## 1. Make an account and an API key

Sign in at [mythein.com/platform](https://mythein.com/platform) with a Google
account. The first sign-in creates your account and a personal organization.

Create a key under [API keys](https://mythein.com/platform/keys). It starts
with `mth_` and is shown once: copy it then. Mythein keeps a fingerprint of
the key, never the key itself, so a lost key cannot be shown again; revoke it
and make a new one.

## 2. Install the command-line tool

macOS and Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/mythein/spine/main/install.sh | sh
```

This puts `spine` in `~/.local/bin`. If the script says that folder is not on
your `PATH`, add it as shown and open a new terminal. Check:

```sh
spine version
```

Other ways to install, including from source, are in the
[spine README](https://github.com/mythein/spine#install).

## 3. Sign the tool in

```sh
spine auth login
```

It prints a link that creates a key named after your machine, then asks for
the key. Paste the key (the input is hidden). The tool checks the key with
the server and stores it in `~/.spine/credentials.json`, readable only by
you.

```text
Logged in as you@example.com (Your organization). Stored API key 'laptop' as the default credential.
```

Or run `spine` on its own: the [full-screen interface](cli.md#the-full-screen-interface)
signs you in the same way and keeps your tasks, runs and models one `/` away.

## 4. Make a first request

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

If you see your email, the connection works.

## 5. The same from Python

```sh
pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"
```

```python
import spine

client = spine.Client()   # uses the key that `spine auth login` stored

me = client.whoami()
print(f"Connected as {me.email} ({me.org_name})")
print(f"Balance: {client.balance().usd} USD")
```

The SDK needs Python 3.9 or newer and installs nothing else.

## Without a stored key

On a server or in CI, set the key in the environment instead of logging in.
Both the tool and the SDK read it, and it takes precedence over a stored key:

```sh
export SPINE_API_KEY=mth_...
spine auth status
```

## Next

- [Command-line tool](cli.md): billing, usage, output formats.
- [Python SDK](sdk.md): the client in full.
