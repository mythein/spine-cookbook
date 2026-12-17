# The `spine` command-line tool

```text
spine [-f table|json] <command>
```

| Command | What it does |
| --- | --- |
| `spine` | Open the full-screen interface in a terminal |
| `spine auth login` | Store an API key on this machine |
| `spine auth logout [--revoke]` | Remove the stored key |
| `spine auth status` | Check that a key is available and accepted by the server |
| `spine auth whoami` | Show the user and organization for the active key |
| `spine task worlds` | List available catalog worlds |
| `spine task create --prompt TEXT [--world ID] [--data PATH]` | Create a task from a single prompt or structured fields |
| `spine task list` / `info TASK_ID` | List tasks or inspect one task and its files |
| `spine task update TASK_ID ...` / `download TASK_ID` | Edit a task or download its files locally |
| `spine task import langfuse\|langsmith\|hf ...` | Import traces, spans, scores, or Hugging Face dataset splits into a task |
| `spine run start TASK_ID --max-gpu-hours HOURS [--profile P] [--world ID]` | Start a training run |
| `spine run list` / `info RUN_ID` / `watch RUN_ID` | Inspect runs or open the live training watch dashboard |
| `spine billing balance` | Show the prepaid balance |
| `spine billing prices` | Show the price of each GPU type per GPU-hour |
| `spine billing usage START END [--csv PATH]` | Show hourly GPU usage and cost |
| `spine model list [--served]` | List trained models, or filter to models currently served |
| `spine model serve MODEL_ID` / `stop MODEL_ID` | Turn model serving on and off ([Serving a model](serving.md)) |
| `spine model use MODEL_ID` | Print code snippets for calling a model |
| `spine model decide MODEL_ID --state ...` | Request a decision from a served model |
| `spine model outcome DECISION_ID --reward ...` | Report what happened after a decision |
| `spine model ask MODEL_ID QUESTION` | Ask a served model a question in plain language |
| `spine version` | Show the installed version of `spine` |

Run `spine <command> --help` for full flag details. Install `spine` using the script in the [quickstart](quickstart.md#2-install-the-command-line-tool).

The `model` commands require `spine` 0.3.0 or later, and turning a model on requires serving access. The `checkpoint`, `session`, and `billing checkpoint-storage` commands require the training side of the API. When that endpoint is not active for your account, those commands return a "Not found" error explaining why.

## The full-screen interface

Running `spine` with no arguments in a terminal opens the full-screen interface (`spine` 0.6.0 or later; the live training dashboard and import slash commands require `spine` 0.9.0 or later).

![The spine full-screen interface signing in with an API key, importing a Hugging Face dataset and scored Langfuse traces into a task, listing tasks and training runs, watching a delivery-routing run in the live Braille training dashboard with score curves, throughput, checkpoints and events, and listing trained models.](assets/interface/spine.gif)

- **Signing in.** When no key is stored, `spine` opens on a sign-in screen. *Sign in with Mythein* opens the console page that creates a key for your machine. *Paste an API key* accepts an existing key, verifies it, and stores it in the same way as `spine auth login`. Press Escape to continue signed out.
- **Commands.** Type `/` to open the command menu. The menu narrows as you type. Use the Up and Down arrow keys to choose a command, press Tab to complete it, and press Enter to run it. Any line without a leading slash runs directly as a `spine` command, such as `task list` or `run info RUN_ID`.
- **Lists.** `/tasks`, `/worlds`, `/runs`, and `/models` render styled tables. Runs show colored status labels and progress bars, and models show evaluation results and serving status.
- **Live training dashboard.** `/watch RUN_ID` opens a full-screen training dashboard with iteration and GPU-hour budget bars, a high-resolution Braille score chart (`policy`, `selection`, `baseline`, and `best`), a throughput (`ep/s`) strip, saved round checkpoints, and timestamped events. Press `q` to detach while the run continues on the server, `c` to request cancellation, `l` to inspect logs and results, or `?` for keys.
- **Importing external data.** `/import-langfuse`, `/import-langsmith`, and `/import-hf` pull traces or dataset splits directly into a task.

![Live training watch dashboard in spine showing dual progress and budget bars, Braille score curves against the baseline, throughput strip, checkpoints, and events.](assets/interface/watch-live.png)

Any destructive action shows what it will delete or stop and asks for confirmation. Press `y` and Enter to proceed, or press Enter or Escape to cancel. Press Ctrl+L to clear the screen and Ctrl+Q to quit. When piped or called inside a non-interactive script, running `spine` with no command exits with a usage error.

## Signing in and out

`spine auth login` prints a link to the console page that creates a key named after your machine, then reads the key. Input is hidden in an interactive terminal and read as one line from standard input in scripts:

```sh
printf '%s\n' "$MY_KEY" | spine auth login
```

`spine` checks the key with the server before saving it. If a key is already stored, `spine auth login` refuses to overwrite it until you run `spine auth logout`.

`spine auth logout` deletes the stored key from your machine without revoking it on the server, and prints the console link where you can revoke it. `spine auth logout --revoke` removes the local copy and revokes the key on the server for every machine that uses it.

Use `spine auth status` in scripts. It exits with a non-zero code when no key is available or the server rejects the key.

```text
$ spine auth status
Credentials available: yes
Spine accessible: yes
```

## Which key is used

1. `SPINE_API_KEY`, when set and non-empty.
2. Otherwise, the default key in `~/.spine/credentials.json`, written by `spine auth login`.

The credentials directory is created with mode `700` and the file with mode `600`. The Python SDK reads the same file, so one login works for both tools.

## Tasks and worlds

Create a task with a single plain-language prompt or with structured fields (`--goal`, `--success`, `--current-method`, `--constraints`, and `--instructions`). A prompt task can start training on its own, or you can attach `--data` and `--knowledge` files.

```sh
spine task create --prompt "Assign each delivery vehicle to incoming orders to cut late deliveries without overtime."
```

To inspect catalog worlds available to your organization and attach one to a task, run:

```sh
spine task worlds
spine task create --prompt "Dispatch battery storage to lower peak cost." --world peak-store-r1
```

Single-prompt tasks, `--world`, and `spine task worlds` require `spine` 0.8.0 or later. Native `/worlds` listing in the full-screen interface requires `spine` 0.8.1 or later.

### Importing traces and datasets

Pull production traces, spans, and scores from Langfuse or LangSmith, or pull a split from Hugging Face Datasets, straight into a task (`spine` 0.9.0 or later):

```sh
spine task import langfuse TASK_ID --tag routing --min-score success=0.8
spine task import langsmith TASK_ID --project support-router --only-scored
spine task import hf DATASET TASK_ID --split train --limit 1000
```

- **Local credentials only.** Provider keys (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGFUSE_HOST`, `LANGSMITH_API_KEY`, `HF_TOKEN`) stay on your machine and are never sent to Spine or storage URLs.
- **Redacted by default.** Langfuse and LangSmith imports strip raw prompt and output text by default, keeping structural I/O summaries, spans, latency/cost metrics, and scores. Pass `--include-io` to include raw text.
- **Schema summary.** Uploading to a task writes both a normalized JSONL data file and a Markdown summary in `knowledge/`.
- **Local export.** Pass `-o FILE` without a `TASK_ID` to write the normalized JSONL locally without signing in to Spine.

## Training a task

Start a training run and follow it until it finishes. Replace `TASK_ID` with your task ID. This command authorizes up to half a GPU-hour:

```sh
spine run start TASK_ID --max-gpu-hours 0.5 --watch
spine run watch RUN_ID
```

In an interactive terminal (`spine` 0.9.0 or later), `spine run watch` and `spine run start --watch` open the full-screen live training dashboard with iteration and GPU-hour budget bars, a Braille score chart against the baseline, throughput (`ep/s`), checkpoints, and live events. Press `q` to detach while the run keeps training on the server, `c` to request cancellation, `l` to view logs and evaluation details, or `?` for keys. When piped, scripted, or run with `-f json`, `watch` prints compact single-line updates or JSON instead.

Starting a run requires training access. Use `--profile` to set the trade-off between speed and depth. Accepted values are `balanced` by default, `fast` for quicker iterations, and `thorough` for deeper optimization. You can also pass `--world WORLD_ID` to override the task's world for a single run.

```sh
spine run start TASK_ID --max-gpu-hours 0.5 --profile thorough --watch
```

`--profile` requires `spine` 0.7.0 or later, and `--world` on `run start` requires `spine` 0.8.0 or later. The API no longer accepts older training flags (`--device`, `--algorithm`, `--optimizer`, `--precision`, and `--rollout-precision`). Run the install script again to update. See [the SDK example](sdk.md#start-a-training-run) for the result fields.

For custom tasks, the platform builds a practice environment from your prompt, instructions, and files, then checks whether it runs on GPUs. If that check finds an issue, the platform repairs the environment before training. If it still cannot run on GPUs, episodes run on CPUs while the model trains normally.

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

Each row covers one hour, work type, GPU type, base model, session, and user, along with GPU-hours, active unit price, and cost. Table output displays the main columns and a total. CSV and JSON outputs include every field.

## Output for scripts

Pass `-f json` to print the raw server response as JSON instead of a table:

```sh
spine -f json auth whoami
spine -f json billing balance | python3 -c 'import json,sys; print(json.load(sys.stdin)["balance_micros"])'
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
| `SPINE_BASE_URL` | `https://api.mythein.com` | Base URL of the API |
| `SPINE_CONSOLE_URL` | `https://mythein.com` | Base URL of the console used in printed links |
| `SPINE_CREDENTIALS_FILE` | `~/.spine/credentials.json` | Path to the stored credentials file |

An empty environment variable counts as unset. `spine` refuses to send an API key over plain HTTP to a remote host and never follows redirects with an Authorization header.

## Updating and removing

Run the install script again to update `spine`. To uninstall it, delete `~/.local/bin/spine`. Run `spine auth logout` first or delete `~/.spine` to remove stored credentials.
