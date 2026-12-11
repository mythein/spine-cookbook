# Support

## Something in a guide is missing or wrong

Open an issue in
[mythein/spine-cookbook](https://github.com/mythein/spine-cookbook/issues).
Every page here has a "View as Markdown" button at the top: quoting the lines
you mean helps.

## A bug in the tool or the SDK

Open an issue in [mythein/spine](https://github.com/mythein/spine/issues) with:

- the output of `spine version`,
- the command or the call, and what it printed,
- what you expected instead.

Leave your API key out. A key starts with `mth_`; if one ended up in an issue or
a log, revoke it under [API keys](https://mythein.com/platform/keys) and make a
new one.

## Your account

For anything about your account, your balance or your organization, write to
[hello@mythein.com](mailto:hello@mythein.com).

## First things to check

| What you see | What to try |
| --- | --- |
| "Authentication failed" | `spine auth status`. If the key was revoked, `spine auth logout` and `spine auth login` again. |
| "Could not connect to Spine" | The network, and `SPINE_BASE_URL` if you set it. |
| "Serving is not open yet." | Nothing is wrong with your key: serving has not opened. |
| An old command is missing | `spine version`, then update with the install script in the [quickstart](quickstart.md#2-install-the-command-line-tool). |
