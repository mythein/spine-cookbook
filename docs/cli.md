# The `spine` command-line tool

```text
spine [-f table|json] <command>
```

| Command | What it does |
| --- | --- |
| `spine` | Open the full-screen interface in a terminal |
| `spine auth login [--add]` | Store an API key on this machine (`--add` keeps existing keys) |
| `spine auth list` | List stored API keys and organizations on this machine |
| `spine auth switch SELECTOR` | Switch the active default stored organization credential |
| `spine auth logout [--revoke]` | Remove the stored key |
| `spine auth status` | Check that a key is available and accepted by the server |
| `spine auth whoami` | Show the user, organization, type, and role for the active key |
| `spine org info` | Show the active organization, type, role, and member count |
| `spine org list` | List organizations you belong to and pending invitations |
| `spine org members` | List teammates (and pending invites for owners/admins) |
| `spine org invite EMAIL [--role member\|admin]` | Invite a teammate to the active organization |
| `spine org revoke-invite INVITE_ID` | Revoke a pending invitation |
| `spine project list [--include-archived]` | List projects in your organization |
| `spine project create [NAME] --summary TEXT [--context TEXT \| --context-file FILE] [--slug SLUG]` | Create a persistent project with shared context |
| `spine project info [PROJECT]` | Show a project's saved context and its experiences |
| `spine project update PROJECT ...` | Update a project's name, summary, context, or status |
| `spine project use [PROJECT \| --clear]` | Set, inspect, or clear the default project (`.spine-project`) |
| `spine experience list [--project P] [--include-archived]` | List experiences across your organization or inside one project |
| `spine experience create [NAME] --brief TEXT [--project P] [--file FILE]... [--context-file FILE]... [--no-start]` | Create an always-on experience and start learning |
| `spine experience status ID [--watch]` | Show plain-language status, questions, live state, and schemas (alias `info`) |
| `spine experience update ID [MESSAGE] [--kind KIND] [--file FILE]... [--context-file FILE]... [--no-resume]` | Send an update, answer, blocker, or new files to an experience |
| `spine experience history ID [--limit N]` | Show the ordered update journal (alias `updates`) |
| `spine experience files ID` | List files attached to an experience |
| `spine experience upload ID FILE... [--kind data\|context]` | Upload data or context files to an experience |
| `spine experience remove-file ID FILE [--kind data\|context]` | Remove a file by file ID or name |
| `spine experience import langfuse\|langsmith\|hf ...` | Import traces, scores, or a Hugging Face dataset split |
| `spine experience pause ID` / `resume ID [--budget-cap HOURS]` | Pause or resume background learning |
| `spine experience archive ID` / `unarchive ID` | Archive or restore an experience |
| `spine experience serve ID` / `stop-serving ID` | Turn live serving on or off ([Serving an experience](serving.md)) |
| `spine experience state ID ...` | Update auto-serve, auto-resume, budget cap, run slice, or idle sleep |
| `spine decide ID --state JSON\|@FILE\|-` | Ask a live experience for an answer (same as `spine experience decide`) |
| `spine ask ID QUESTION` | Ask a live experience a question in plain language (same as `spine experience ask`) |
| `spine outcome DECISION_ID [--reward N] [--outcome JSON\|@FILE\|-]` | Report how an answer turned out |
| `spine usage [--days N] [--json]` | Show daily, 7-day, all-time, serving, and per-experience token usage (1..90 days) |
| `spine billing balance` | Show the prepaid balance |
| `spine billing prices` | Show the price of each GPU type per GPU-hour |
| `spine billing usage START END [--csv PATH]` | Show hourly GPU usage and cost (max 14 days) |
| `spine mcp` | Start the stdio MCP server (12 core tools) |
| `spine update [--check]` | Check for and install updates to `spine` |
| `spine version` | Show the installed version of `spine` |

`spine exp` is a shorthand alias for `spine experience`. Run `spine <command> --help` for full flag details. Interactive runs check for updates in the background; run `spine update` to update manually or follow the [quickstart](quickstart.md#2-install-the-command-line-tool) to install.

## The full-screen interface

Running `spine` with no arguments in a terminal opens the full-screen interface.

![Spine 0.14.1 terminal interface: workspace overview, live dual-tone Braille learning curve beating the current approach on Lean 4 multi-step proof planning, sub-millisecond live answers, and token usage.](assets/interface/spine.gif)

- **Signing in.** The first time, `spine` shows the Terms of Use and Privacy Policy and continues once you accept them. When no key is stored, `spine` opens on a sign-in screen. *Sign in with Cerebellar* opens the console page that creates a key for your machine. *Paste an API key* accepts an existing key, verifies it, and stores it in the same way as `spine auth login`. Press Escape to continue signed out.
- **Workspace overview.** A grid of figures shows your projects and experiences, how many are live, learning, or waiting for your input, and the tokens used today and over the last 7 days. The latest activity is below it.
- **Projects, Experiences, and live learning dashboard.** Browse projects and experiences side by side, inspect inline progress and learned takeaways, press `w` or `Enter` to open the live learning dashboard (the learning curve next to your current method with the best version marked, streams, trials, answers, `trials/s`, saved versions, events, and learned takeaways), press `g` (or `/usage`) to inspect day-by-day token and serving usage, and try live answers.
- **Commands.** Type `/` to open the command palette (`/workspace`, `/usage [--days N]`, `/projects`, `/experiences`, `/watch <id>`, `/import-langfuse`, `/import-langsmith`, `/import-hf`, `/org`, `/members`, `/switch [org]`, `/balance`, `/prices`, `/whoami`, `/update`, `/help`, `/quit`). Use Up and Down to choose, Tab to complete, and Enter to run. Any line without a leading slash runs directly as a `spine` command, such as `project list`, `usage --days 7`, or `experience status ID`.

Workspace keys: `Tab` switches panes, `↑/↓` selects an item, `w` or `Enter` watches the live learning dashboard, `g` opens token usage, `u` sends an update or answer, `t` tries a live answer, `p` pauses or resumes, `r` refreshes, `/` opens commands, and `Ctrl+Q` quits. When piped or called inside a non-interactive script, running `spine` with no command exits with usage code `2`.

## Signing in and out

`spine auth login` prints a link to the console page that creates a key named after your machine, then reads the key. Input is hidden in an interactive terminal and read as one line from standard input in scripts.

The first command also asks you to accept the [Terms of Use](https://cerebellar.si/terms) and [Privacy Policy](https://cerebellar.si/privacy), once on each machine. A script cannot answer that prompt, so pass `--accept-terms` or set `SPINE_ACCEPT_TERMS`:

```sh
printf '%s\n' "$MY_KEY" | spine auth login --accept-terms
```

`spine` checks the key with the server before saving it. If a working key is already stored, `spine auth login` refuses to overwrite it unless you pass `--add` (to keep multiple organization keys side by side) or run `spine auth logout` first. A stored key that the server no longer accepts is replaced by the new one.

Use `spine auth list` to see all stored credentials and `spine auth switch <selector>` (matching a key ID, key name, organization ID, or organization name) to change the active default workspace:

```sh
spine auth login --add
spine auth list
spine auth switch "Acme Labs"
```

`spine auth logout` deletes the stored key from your machine without revoking it on the server, and prints the console link where you can revoke it. `spine auth logout --revoke` removes the local copy and revokes the key on the server for every machine that uses it.

Use `spine auth status` in scripts. It exits with a non-zero code when no key is available or the server rejects the key.

```text
$ spine auth status
Credentials available: yes
Spine accessible: yes
Organization: Acme Labs
Type: organization
Role: owner
```

## Organizations and team members

Every Cerebellar account starts with a personal workspace (`personal`) or a shared organization (`organization`). API keys are scoped to one organization.

- **Inspect your organizations:** `spine org info` shows the active organization, type, role, and member count; `spine org list` lists all memberships and any pending invitations sent to your email.
- **View teammates:** `spine org members` lists members and roles in the active organization (plus pending invitations when you are an `owner` or `admin`).
- **Invite and revoke:** `spine org invite teammate@example.com --role member` (or `--role admin` as an `owner`) creates a 7-day invitation and prints a copyable invite link. Cancel an unaccepted invite with `spine org revoke-invite INVITE_ID`.
- **Switch in the TUI:** The header shows `[Organization]` (or `[Organization · role]` for shared organizations). Use `/org`, `/members`, and `/switch <org>` inside the full-screen interface.

## Which key is used

1. `SPINE_API_KEY`, when set and non-empty.
2. Otherwise, the default key in `~/.spine/credentials.json`, written by `spine auth login`.

The credentials directory is created with mode `700` and the file with mode `600`. The Python SDK reads the same file, so one login works for both tools.

## Projects and experiences

A **Project** holds durable shared context (domain rules, terminology, constraints) for related work. An **Experience** belongs to a project, starts learning immediately by default, absorbs conversational updates and new files over time, and promotes improved versions to live serving.

```sh
spine project create "Logistics" \
  --summary "Fleet routing and inventory planning" \
  --context-file company-rules.md
spine project use logistics

spine experience create "Delivery routing" \
  --brief "Assign each order to a vehicle to reduce late deliveries without overtime." \
  --current-method "The nearest free vehicle takes the order." \
  --success-criteria "Minimize late deliveries while keeping overtime hours at zero." \
  --constraints "No vehicle exceeds its weight capacity." \
  --file orders.csv \
  --context-file dispatch-rules.md
```

Use `--no-start` to create an experience in the `idle` stage before starting it. Files are uploaded straight from your machine to storage through a signed link; your Spine API key is never sent to storage.

Follow progress in plain language, inspect the update journal, or send updates and answers to clarifying questions:

```sh
spine experience status EXPERIENCE_ID --watch
spine experience update EXPERIENCE_ID "Cutoff time is 18:00 UTC." --kind answer
spine experience history EXPERIENCE_ID --limit 20
```

Valid `--kind` values are `progress` (default), `blocker`, `goal_change`, `answer`, `feedback`, and `data`. By default, sending an update automatically resumes learning when `auto-resume` is enabled; pass `--no-resume` to record the update without resuming.

### Lifecycle and budget controls

```sh
spine experience pause EXPERIENCE_ID
spine experience resume EXPERIENCE_ID --budget-cap 20
spine experience archive EXPERIENCE_ID
spine experience unarchive EXPERIENCE_ID

spine experience state EXPERIENCE_ID \
  --auto-serve true \
  --auto-resume true \
  --budget-cap 15 \
  --run-budget 1.0 \
  --idle-sleep-hours 24
```

Archiving stops both active learning and live serving. Pass `--clear-budget-cap` or `--disable-idle-sleep` to remove those limits.

## Importing traces and datasets

Pull traces, spans, and scores from Langfuse or LangSmith, or pull a split from Hugging Face Datasets, straight into an experience:

```sh
spine experience import langfuse EXPERIENCE_ID --tag routing --min-score success=0.8
spine experience import langsmith EXPERIENCE_ID --project support-router --only-scored
spine experience import hf DATASET EXPERIENCE_ID --split train --limit 1000
```

- **Local credentials only.** Provider keys (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, `LANGSMITH_API_KEY`, `LANGSMITH_ENDPOINT`, `HF_TOKEN`) stay on your machine and are never sent to Spine or storage URLs.
- **Redacted by default.** Langfuse and LangSmith imports omit raw prompt and output text by default, keeping structural I/O summaries, spans, latency and cost metrics, and scores. Pass `--include-io` to include raw text.
- **Schema summary.** Uploading to an experience writes both a normalized JSONL data file (`data`) and a Markdown schema summary (`context`). Pass `--no-summary` to skip the Markdown summary.
- **Local export.** Pass `-o FILE` without an `EXPERIENCE_ID` to write the normalized JSONL locally without signing in to Spine.

## Live answers, questions, and outcomes

```sh
spine decide EXPERIENCE_ID --state '{"stock": 4, "day": 2}' --effort fast
spine ask EXPERIENCE_ID "Stock is at 4 on day 2. How much should I order?"
spine outcome DECISION_ID --reward 1.5 --outcome '{"stockouts": 0}'
```

For stateful multi-step experiences, pass `--session-id`, `--reset-session` when a new run starts, and optional `--feedback`. See [Serving an experience](serving.md) for all request and response fields.

## Built-in MCP server

`spine mcp` exposes 12 core `Project -> Experience` tools over stdio so Claude Desktop, Claude Code, Codex, and Antigravity can work directly with Spine. Sign in once with `spine auth login`, then register it:

```json
{
  "command": "spine",
  "args": ["mcp"]
}
```

Exposed tools: `list_projects`, `create_project`, `get_project`, `update_project`, `list_experiences`, `create_experience`, `get_experience_status`, `update_experience`, `set_experience_state`, `decide`, `ask_experience`, and `report_outcome`.

## Billing

There are no subscription plans. Usage is billed per GPU-hour in US dollars against a prepaid balance.

```sh
spine billing balance
spine billing prices
```

`spine billing prices` lists each GPU type once a price is published. When no prices are published, the list is empty and nothing is charged.

`spine billing usage` accepts a window of at most 14 days. Both boundaries use UTC and must fall on an exact hour. A bare date means midnight UTC.

```sh
spine billing usage 2026-12-01 2026-12-08
spine billing usage 2026-12-01T06:00:00Z 2026-12-01T18:00:00Z
spine billing usage 2026-12-01 2026-12-08 --csv usage.csv
```

Each row covers one hour, work type, GPU type, session, and user, along with GPU-hours, active unit price, and cost. Table output displays the main columns and a total. CSV and JSON outputs include every field.

## Output for scripts

Pass `-f json` (or `--json`) to print JSON instead of a table:

```sh
spine -f json auth whoami
spine --json billing balance | python3 -c 'import json,sys; print(json.load(sys.stdin)["balance_micros"])'
```

JSON responses return money in two fields, an exact integer count of micro-dollars (millionths of a dollar) and a formatted decimal string. Sum the integer micro-dollar fields in scripts.

Command results go to standard output. Interactive prompts, progress bars, and error messages go to standard error.

| Exit code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | The command failed |
| `2` | Invalid command usage |
| `130` | An interactive prompt was interrupted |

## Environment

| Variable | Default | Meaning |
| --- | --- | --- |
| `SPINE_API_KEY` | none | API key to use instead of the stored key |
| `SPINE_BASE_URL` | `https://api.cerebellar.si` | Base URL of the API |
| `SPINE_CONSOLE_URL` | `https://cerebellar.si` | Base URL of the console used in printed links |
| `SPINE_CREDENTIALS_FILE` | `~/.spine/credentials.json` | Path to the stored credentials file |
| `SPINE_ACCEPT_TERMS` | unset | Set to `2026-12-19`, the current version, to accept the Terms of Use and Privacy Policy where nobody can answer the prompt |
| `SPINE_NO_AUTO_UPDATE` | unset | Set to `1` to disable automatic background update checks and installs |
| `NO_COLOR` | unset | Render monochrome output in the CLI and TUI |
| `LANGFUSE_PUBLIC_KEY` | none | Langfuse public key for `spine experience import langfuse` |
| `LANGFUSE_SECRET_KEY` | none | Langfuse secret key for `spine experience import langfuse` |
| `LANGFUSE_HOST` | `https://cloud.langfuse.com` | Langfuse host URL |
| `LANGSMITH_API_KEY` | none | LangSmith API key for `spine experience import langsmith` |
| `LANGSMITH_ENDPOINT` | `https://api.smith.langchain.com` | LangSmith API URL |
| `HF_TOKEN` | none | Hugging Face token for private or gated Hub datasets |

An empty environment variable counts as unset. `spine` refuses to send an API key over plain HTTP to a remote host and never follows redirects with an X-API-Key header.

## Updating and removing

Check for or install the latest stable release manually:

```sh
spine update --check
spine update
```

`spine update` downloads the release archive for your platform over HTTPS, verifies its published SHA-256 checksum before unpacking, validates the new binary, and replaces `spine` atomically.

Interactive CLI and TUI sessions also check for updates quietly in the background every 6 hours and install newer stable releases for the next launch when the install directory is writable. Background updates are disabled automatically for `spine mcp`, `spine update`, `spine version`, `--json` / `-f json`, and piped output. To disable background updates everywhere, set `SPINE_NO_AUTO_UPDATE=1`. Inside the full-screen interface, run `/update` (or `/update --check`).

To uninstall `spine`, delete `~/.local/bin/spine`. Run `spine auth logout` first or delete `~/.spine` to remove stored credentials and update state.
