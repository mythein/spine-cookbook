# Support

## Fix a missing or incorrect guide

Open an issue in [cerebellar-ai/spine-cookbook](https://github.com/cerebellar-ai/spine-cookbook/issues). Every page includes a "View as Markdown" button at the top so you can quote the exact lines.

## Report a bug in the CLI or SDK

Open an issue in [cerebellar-ai/spine](https://github.com/cerebellar-ai/spine/issues) and include:

- the output of `spine version`,
- the command or SDK call and its output,
- the behavior you expected.

Never paste an API key into an issue or log. Keys start with `mth_`. If you expose a key by mistake, revoke it on the [API keys](https://cerebellar.si/platform/keys) page and create a new one.

## Account and billing questions

Write to [hello@cerebellar.si](mailto:hello@cerebellar.si) for questions about your account, balance, or organization.

## First things to check

| Message | What to check |
| --- | --- |
| "Authentication failed" | Run `spine auth status`. If the key was revoked, run `spine auth login`; it replaces a stored key the server no longer accepts. |
| "Terms not accepted" | Run the command in a terminal and answer `y`, or set `SPINE_ACCEPT_TERMS` as the [quickstart](quickstart.md#use-an-environment-variable-instead) shows. |
| "Could not connect to Spine" | Check your network connection and `SPINE_BASE_URL` if you set one. |
| Serving is not open yet | Live serving is temporarily disabled on this server or for your organization. Try again later or contact support. |
| An experience is in `needs_input` | Run `spine experience status EXPERIENCE_ID` to read its clarifying questions, then reply with `spine experience update EXPERIENCE_ID "..." --kind answer`. |
| A command or flag is missing | Run `spine update --check`, then `spine update` to install the newest release. |
