# The Python SDK

```sh
pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"
```

The package name is `mythein-spine`, and you import it as `spine`. It requires Python 3.9 or newer, installs zero third-party dependencies, and is not published on PyPI yet.

Training runs require an organization with training access enabled.

## Create a client

```python
import spine

client = spine.Client()
```

With no arguments, `spine.Client()` reads `SPINE_API_KEY` if set, or falls back to the default key stored by `spine auth login`. You can pass explicit values to override both:

```python
client = spine.Client(api_key="mth_...", base_url="https://api.mythein.com", timeout=30.0)
```

Constructing a client makes no network request. It raises `spine.SpineError` if no key is available.

## Who am I

```python
me = client.whoami()
me.email, me.user_id, me.org_name, me.org_id
```

Calling `client.whoami()` is the quickest way to verify a key. `client.api_key_info()` returns the server record for the active key, including its ID, name, and note, without returning the secret key value.

## Tasks and worlds

List available catalog worlds, create a task from a single prompt or structured fields, and inspect or download existing tasks:

```python
worlds = client.worlds()

task = client.create_task(
    prompt="Assign each delivery vehicle to incoming orders to cut late deliveries without overtime.",
    world_id=worlds[0]["id"] if worlds else None,
)
tasks = client.tasks()
details = client.task(task["id"])
```

Pass either `prompt` or `goal` to `create_task`, not both. You can also attach local files through `data=[...]` and `knowledge=[...]`. A task created with `prompt` or `world_id` can start training without uploading data files. `client.worlds()`, `prompt`, and `world_id` require `spine` 0.8.0 or later.

## Importing traces and datasets

Import traces from Langfuse or LangSmith, or pull a split from Hugging Face Datasets (`spine` 0.9.0 or later):

```python
# Pull from a provider and upload normalized JSONL + Markdown summary to a task
client.import_langfuse(task["id"], tags=["routing"], min_scores={"success": 0.8})
client.import_langsmith(task["id"], project="support-router", only_scored=True)
client.import_huggingface("org/dataset", task["id"], split="train", limit=500)

# Or run standalone without signing in to Spine
local = spine.import_huggingface("gradiated/yoda", split="train", limit=50, output="yoda.jsonl")
print(len(local.records), local.summary_filename)
```

Provider credentials (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGSMITH_API_KEY`, `HF_TOKEN`) stay on your machine and are never sent to Spine. Trace imports omit raw prompt and output text by default (`include_io=False`), keeping structural summaries, spans, latency/cost metrics, and scores.

## Start a training run

Pass the ID of an existing task and check availability first. Starting a run authorizes training up to the supplied GPU-hour budget:

```python
if client.training_open():
    run = client.start_run(task_id, "0.5", profile="balanced")
    finished = client.wait_run(
        run["id"],
        on_progress=lambda r: print(spine.progress_bar(r), (r.get("metrics") or {}).get("best")),
    )
    print(finished["status"], finished.get("result"))
```

`profile` accepts `fast`, `balanced` by default, and `thorough`. It controls the trade-off between speed and optimization depth, while the platform selects the remaining training settings. Pass `world_id` on `start_run` to override the task's world for that run only:

```python
client.start_run(task_id, 0.5, profile="fast", world_id="peak-store-r1")
```

While training is running (and after completion), `client.run(run_id)` and `wait_run(..., on_progress=...)` include an optional `metrics` object (`spine` 0.9.0 or later) with universal progress and evaluation telemetry: `iteration`/`total_iterations`, `round`/`total_rounds`, `episodes`, `episodes_per_sec`, `eta_seconds`, `gpu_hours_used`/`cpu_hours_used`, `best`, `history` (policy, selection, and baseline scores over iterations), saved `checkpoints`, and timestamped `events`. Fields are omitted when unavailable rather than fabricated.

A finished run's `result` dictionary contains `verdict`, `policy_score`, `baseline_score`, `difference`, `margin`, and `scenarios`. Time spent on CPUs counts toward the run time limit and adds zero GPU-hours. A CPU run reports `result.cpu_hours` and `result.gpu_hours` of `0`, while a GPU run reports `result.gpu_hours`. See [the command-line example](cli.md#training-a-task).

`profile` requires `spine` 0.7.0 or later, and `world_id` on `start_run` requires `spine` 0.8.0 or later. The API refuses older training arguments (`device`, `algorithm`, `optimizer`, `precision`, and `rollout_precision`).

## Balance and prices

```python
balance = client.balance()
balance.usd        # Decimal("12.5")
balance.micros     # 12500000, millionths of a dollar
balance.currency   # "USD"

for price in client.prices():
    print(price.gpu_type, price.usd_per_gpu_hour, price.active)
```

Amounts are exact. The server sends integer micro-dollars, and the SDK exposes dollars as `Decimal`. `client.prices()` returns an empty list while no prices are published.

## Usage

```python
from datetime import datetime, timedelta, timezone

end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
rows = client.usage(end - timedelta(days=7), end)

for row in rows:
    print(row["hour"], row["gpu_type"], row["gpu_hours"], row["cost_usd"])
```

Both endpoints must lie on a UTC hour boundary and be at most 14 days apart. You can pass timezone-aware `datetime` objects, `date` objects interpreted as midnight UTC, or ISO strings such as `"2026-12-01T00:00:00Z"`. Each returned row is a dictionary with the hour, work type, GPU type, base model, session, user, GPU time, exact `cost_micros`, and formatted `cost_usd`.

## Models and serving

```python
client.models()                                 # all trained models
client.models(served=True)                      # models currently served
client.serve_model(model_id)                    # turn serving on
client.decide(model_id, state)                  # request a decision; effort="fast" is fastest
client.report_outcome(decision_id, reward=-2)   # record the observed outcome
client.ask(model_id, "...")                     # ask a question in plain language
client.stop_model(model_id)                     # turn serving off while keeping the model
client.openai_base_url                          # base_url for an OpenAI client
```

[Serving a model](serving.md) explains each call and response field.

## Checkpoints and session traces

These methods match `spine checkpoint`, `spine session`, and `spine billing checkpoint-storage`, available in `spine` 0.6.1 and later. They require the training side of the API and raise `spine.APIError` with status `404` when that endpoint is inactive.

```python
path = "spine://run-1/sampler_weights/final"
client.checkpoints(limit=20)            # newest across your runs; limit=None for all
client.checkpoints("run-1")             # every checkpoint of one run, oldest first
client.checkpoint(path)                 # size, type, public flag, and expiry
client.download_checkpoint(path)        # downloads into run-1_sampler_weights_final/
client.publish_checkpoint(path)         # allows access by path; unpublish_checkpoint reverts it
client.set_checkpoint_ttl(path, 86400)  # expire after one day; None keeps it
client.delete_checkpoint(path)
client.checkpoint_storage()["rows"]     # checkpoint storage by owner
client.export_trace("sess-1")           # writes the session timeline to sess-1.trace
```

## Errors

```python
try:
    client.whoami()
except spine.AuthenticationError:
    print("The key is wrong or was revoked.")
except spine.APIError as error:
    print(error.status, error.detail)
```

| Error | When it is raised |
| --- | --- |
| `spine.SpineError` | Base class. Also raised when no key is available or the base URL is invalid. |
| `spine.APIError` | A request failed. `.status` holds the HTTP status or `None` on a connection error, and `.detail` holds the server message. |
| `spine.AuthenticationError` | Subclass of `APIError` raised on HTTP `401` when the server rejects the key. |

## Credentials without a request

```python
spine.has_credentials()     # True when a key is available
spine.resolve_api_key()     # returns the active key or raises spine.SpineError
spine.resolve_base_url()    # returns "https://api.mythein.com" unless overridden

store = spine.CredentialStore()   # reads the file written by `spine auth login`
store.default_key()               # returns a spine.StoredKey or None
```

## Safety

The client sends your API key only to the configured base URL, rejects plain HTTP to remote hosts, and never follows redirects. `repr(client)` omits the key. Keep keys out of source code by using `spine auth login` locally and `SPINE_API_KEY` on servers.
