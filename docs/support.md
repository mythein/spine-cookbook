# Support

## Fix a missing or incorrect guide

Open an issue in [mythein/spine-cookbook](https://github.com/mythein/spine-cookbook/issues). Every page includes a "View as Markdown" button at the top so you can quote the exact lines.

## Report a bug in the CLI or SDK

Open an issue in [mythein/spine](https://github.com/mythein/spine/issues) and include:

- the output of `spine version`,
- the command or SDK call and its output,
- the behavior you expected.

Never paste an API key into an issue or log. Keys start with `mth_`. If you expose a key by mistake, revoke it on the [API keys](https://mythein.com/platform/keys) page and create a new one.

## Account and billing questions

Write to [hello@mythein.com](mailto:hello@mythein.com) for questions about your account, balance, or organization.

## First things to check

| Message | What to check |
| --- | --- |
| "Authentication failed" | Run `spine auth status`. If the key was revoked, run `spine auth logout` and then `spine auth login`. |
| "Could not connect to Spine" | Check your network connection and `SPINE_BASE_URL` if set. |
| "Serving is not open yet." | Your key is valid, but serving is not enabled for your organization yet. |
| A command or flag is missing | Run `spine version` and update with the install script in the [quickstart](quickstart.md#2-install-the-command-line-tool). |
