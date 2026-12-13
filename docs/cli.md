# The `spine` command-line tool

```text
spine [-f table|json] <command>
```

| Command | What it does |
| --- | --- |
| `spine` | Open the full-screen interface (at a terminal) |
| `spine auth login` | Store an API key on this machine |
| `spine auth logout [--revoke]` | Remove the stored key |
| `spine auth status` | Check that a key is available and that the server accepts it |
| `spine auth whoami` | Show the user and organization of the active key |
| `spine billing balance` | Show the prepaid balance |
| `spine billing prices` | Show the price of each GPU type per GPU-hour |
| `spine billing usage START END [--csv PATH]` | Show GPU usage and its cost by the hour |
| `spine run start TASK_ID --max-gpu-hours HOURS` | Start an approved training run |
| `spine model list [--served]` | Show the models your runs trained, or only those served now |
| `spine model serve MODEL_ID` / `stop MODEL_ID` | Turn serving on and off ([Serving a model](serving.md)) |
| `spine model use MODEL_ID` | Show how to call a model from your own code |
| `spine model decide MODEL_ID --state …` | Ask a served model for a decision (`--search-budget-ms 0`: the fastest answer) |
| `spine model outcome DECISION_ID --reward …` | Report what happened after a decision |
| `spine model ask MODEL_ID QUESTION` | Ask a served model a question in words |
| `spine version` | Show the tool's version |

`spine <command> --help` describes each one. Install it with the script in
the [quickstart](quickstart.md#2-install-the-command-line-tool).

The `model` commands are in `spine` 0.3.0 and later; turning a model on
waits for serving to open. The `checkpoint` and `session` commands and `billing checkpoint-storage` are
in the tool already, but they need the training side of the API, which is
not served yet. Until it is, they answer "Not found" and say why.

## The full-screen interface

`spine` with no command, at a terminal, opens a full-screen interface. It
needs `spine` 0.6.0 or later.

![The spine full-screen interface: signing in with an API key, listing a grocery chain's tasks and training runs, following a delivery-routing run from 41% to finished, and listing the trained models.](assets/interface/spine.gif)

The account in the recording, Valecrest Foods, is made up. The same
recording is also [an MP4 file](assets/interface/spine.mp4).

- **Signing in.** Without a stored key it opens on a sign-in screen. *Sign in
  with Mythein* opens the console page that creates a key for this machine;
  *Paste an API key* is for a key you have. The key is checked and stored as
  `spine auth login` stores it. Esc goes on signed out.
- **Commands.** Type `/` for the list of commands: it narrows as you type,
  ↑/↓ choose, Tab completes and Enter runs. A line without a slash runs as a
  `spine` command, for example `task list` or `run info RUN_ID`.
- **Lists.** `/tasks`, `/runs` and `/models` show each run's state in colour
  with a progress bar, and each model's result and whether it is served.
- **Following a run.** `/watch RUN_ID` follows a run until it ends. Ctrl+C
  stops following; the run goes on.

Commands that ask before they delete something stop in the interface: pass
`-y` to them. Ctrl+L clears, Ctrl+Q quits. Piped or in a script, `spine`
with no command is a usage error, as before.

## Signing in and out

`spine auth login` prints a link to the console page that creates a key
named after your machine, then reads the key: hidden when typed at a
terminal, one line from standard input otherwise. That makes it scriptable:

```sh
printf '%s\n' "$MY_KEY" | spine auth login
```

The key is checked with the server before it is stored. If a key is stored
already, `login` refuses; run `spine auth logout` first.

`spine auth logout` removes the key from this machine only. The key stays
valid, and the command prints where to revoke it. `spine auth logout --revoke`
also revokes it on the server, for every machine that uses it.

`spine auth status` is the one to use in scripts: it exits with an error
when no key is available or the server rejects it.

```text
$ spine auth status
Credentials available: yes
Spine accessible: yes
```

## Which key is used

1. `SPINE_API_KEY`, if set.
2. Otherwise the default key in `~/.spine/credentials.json`, written by
   `spine auth login`.

The file holds named keys and which one is the default. Its folder is
readable only by you (mode 700, the file 600). The Python SDK reads the same
file, so one login serves both.

## Billing

There are no plans. Usage is charged by the GPU-hour, in US dollars, against
a prepaid balance.

```sh
spine billing balance
spine billing prices
```

`billing prices` lists a GPU type once it has a price. While no price is
published the list is empty, and nothing can be charged.

`billing usage` takes a window of at most 14 days. Both ends are UTC and must
lie on an hour boundary; a bare date means midnight UTC.

```sh
spine billing usage 2026-12-01 2026-12-08
spine billing usage 2026-12-01T06:00:00Z 2026-12-01T18:00:00Z
spine billing usage 2026-12-01 2026-12-08 --csv usage.csv
```

There is one row per hour, kind of work, GPU type, base model, session and
user, with GPU-hours, the price in force and the cost. The table shows the
main columns and a total; the CSV file and the JSON output carry every field.

## Output for scripts

`-f json` prints the server's answer as JSON instead of a table:

```sh
spine -f json auth whoami
spine -f json billing balance | python3 -c 'import json,sys; print(json.load(sys.stdin)["balance_micros"])'
```

Money comes twice in JSON: as an integer of micro-dollars (millionths of a
dollar, exact) and as a decimal string. Add up the integers.

Results go to standard output; prompts, progress and errors go to standard
error.

| Exit code | Meaning |
| --- | --- |
| `0` | Success |
| `1` | The command failed |
| `2` | Wrong usage |
| `130` | A prompt was interrupted |

## Environment

| Variable | Default | Meaning |
| --- | --- | --- |
| `SPINE_API_KEY` | none | API key to use; takes precedence over the stored key |
| `SPINE_BASE_URL` | `https://api.mythein.com` | Base URL of the API |
| `SPINE_CONSOLE_URL` | `https://mythein.com` | Base URL of the console, for the links the tool prints |
| `SPINE_CREDENTIALS_FILE` | `~/.spine/credentials.json` | Where stored keys live |

An empty variable counts as unset. The tool refuses to send a key over plain
HTTP to another machine and never follows a redirect with it.

## Updating and removing

Run the install script again to update. To remove the tool, delete
`~/.local/bin/spine`; `spine auth logout` beforehand removes the stored key,
or delete `~/.spine`.

## Training a task

For a task where looking ahead decides the outcome, choose MCTS and follow the run until it
finishes. Replace `TASK_ID` with the task ID. This command authorizes up to half a GPU-hour.

```sh
spine run start TASK_ID --max-gpu-hours 0.5 --algorithm mcts --watch
```

This requires training access. `--algorithm` takes `auto` (the default: the platform
chooses), `vtrace`, `ppo` and `mcts`. `--optimizer` takes `auto` (the default: Adam),
`adam`, `adamw` and `muon`; Muon is for networks with two or more hidden layers and runs of
many iterations. `--device` takes `auto` (the default: the platform
places the run) and `cpu`. A run that must train on a GPU (`--device cuda`) is not open yet,
and the platform refuses it. See [the SDK example](sdk.md#start-a-training-run) for the
result fields.

The platform builds each task's practice environment from your data and instructions, and
also checks that the environment can run on GPUs. When that check finds a problem, the
environment is corrected before training; if it still cannot run on GPUs, the run plays its
practice episodes on CPUs, and the model trains as usual.

`--precision` sets the numbers the model trains in: `fp32` (the default), `bf16` or `fp64`.
`bf16` is mixed precision: the network's products run in bfloat16 on a GPU's tensor cores,
while the weights, the optimizer's state, the rewards and returns and the probabilities stay in
fp32. On the CPU a `bf16` run trains in fp32, and `spine run info` says so ("Trained in").
`fp64` is the reference, for checking results; it is slow on GPUs. `--rollout-precision nvfp4`
plays the practice episodes in 4-bit numbers (NVFP4) on GPUs with FP4 tensor cores, while the
model still learns in its own precision; it needs a network with two or more hidden layers. It goes with `vtrace` and with `auto`, not with
`ppo` (which learns only from its current weights) nor with `fp64`.

```sh
spine run start TASK_ID --max-gpu-hours 0.5 --precision bf16
```
