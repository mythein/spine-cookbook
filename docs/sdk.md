# The Python SDK

```sh
pip install "git+https://github.com/cerebellar-ai/spine.git#subdirectory=sdk"
```

The package name is `cerebellar-spine`, and you import it as `spine`. It requires Python 3.9 or newer, installs zero third-party dependencies, and is not published on PyPI yet.

Up to 0.13.5 the package was called `mythein-spine`. If you have that one, remove it first with `pip uninstall mythein-spine`, and write the new name in your requirements files.

## Create a client

```python
import spine

client = spine.Client()
```

With no arguments, `spine.Client()` reads `SPINE_API_KEY` if set, or falls back to the default key stored by `spine auth login`. You can pass explicit values to override both:

```python
client = spine.Client(api_key="mth_...", base_url="https://api.cerebellar.si", timeout=30.0)
```

Constructing a client makes no network request. It raises `spine.SpineError` if no key is available.

## Who am I

```python
me = client.whoami()
me.email, me.user_id, me.org_name, me.org_id
```

Calling `client.whoami()` is the quickest way to verify a key. `client.api_key_info()` returns the server record for the active key, including its ID, name, and note, without returning the secret key value.

## Projects

Use `client.projects` to create, list, inspect, and update persistent projects. Each call returns a `spine.Project` handle with `project_id`, `slug`, `name`, `summary`, `context`, `status`, `experience_count`, `live_count`, and `experiences`.

```python
project = client.projects.create(
    "Logistics",
    summary="Fleet routing and inventory planning",
    context="All deliveries share a 18:00 UTC dispatch cutoff.",
)

projects = client.projects.list()
same = client.projects.get(project.slug)
project.update(summary="Fleet routing, dispatch, and inventory")
```

Pass `include_archived=True` to `list()` or `get()` to include archived items. Pass `status="archived"` (or `"active"`) to `update()` to archive or restore a project.

## Experiences

Create an experience from a `Project` handle or directly through `client.experiences`. In both methods, `brief` is required and `name` is keyword-only:

```python
exp = project.create_experience(
    "Assign each order to a vehicle to reduce late deliveries without overtime.",
    name="Delivery routing",
    current_method="The nearest free vehicle takes the order.",
    files=["orders.csv"],
    context_files=["dispatch-rules.md"],
)

# Equivalent using client.experiences directly:
exp = client.experiences.create(
    project.project_id,
    "Assign each order to a vehicle to reduce late deliveries without overtime.",
    name="Delivery routing",
)
```

Optional keyword arguments include `success_criteria`, `constraints`, `inline_files` (up to 5 files, 256 KiB each), `auto_serve` (default `True`), `auto_resume_on_update` (default `True`), `default_run_gpu_hours`, `budget_cap_gpu_hours`, `idle_sleep_hours` (1 to 8760), and `start` (default `True`).

### Status and waiting

```python
status = exp.status()
print(status.stage, status.progress_percent, status.summary)

if status.questions:
    for q in status.questions:
        print(q.id, q.question)

settled = exp.wait_ready(
    interval=3.0,
    on_status=lambda s: print(s.stage, s.summary),
)
```

`ExperienceStatus` exposes typed fields:

- `stage`: one of `idle`, `setting_up`, `training`, `updating`, `ready`, `needs_input`, `paused`, `archived`, or `error`.
- `progress_percent`: integer `0..100` or `None`.
- `summary`: plain-language status string.
- `improvement`: `Improvement(verdict, headline, confidence)` or `None`.
- `serving`: `ExperienceServing(live, status, supports_sessions, supports_feedback, supports_chat, decisions_count, live_since, model_code_name)` where `status` is `off`, `starting`, `live`, or `stopping`.
- `interface`: `ExperienceInterface(input_schema, output_schema)` or `None`.
- `questions`: tuple of `ClarifyingQuestion(id, question)` when `stage == "needs_input"`.
- `budget`: `ExperienceBudget(cap_reached)`.
- `recent_activity`: tuple of `ActivityItem(at, actor, kind, text)`.

`wait_ready()` returns when the experience settles into `ready` (and finishes starting if `wait_for_live=True` and `auto_serve=True`), `needs_input`, `paused`, `archived`, or `error`.

### Updates, files, and lifecycle

```python
exp.update("Cutoff time is 18:00 UTC.", kind="answer")
exp.update("Added Q4 orders.", kind="data", files=["q4-orders.csv"])
history = exp.updates(limit=20)

exp.upload_file("notes.md", kind="context")
attached = exp.files()
exp.delete_file(attached[0]["file_id"])

exp.pause()
exp.resume(budget_cap_gpu_hours=20)
exp.set_state(auto_serve=True, idle_sleep_hours=24)
exp.archive()
exp.unarchive()
```

Valid `kind` values for `update()` are `progress` (default), `blocker`, `goal_change`, `answer`, `feedback`, and `data`. Every method on `Experience` is also available on `client.experiences` with `experience_id` as the first argument (`client.experiences.list()`, `get()`, `status()`, `update()`, `updates()`, `files()`, `upload_file()`, `delete_file()`, `set_state()`, `pause()`, `resume()`, `archive()`, `unarchive()`, `serve()`, `stop_serving()`, `wait_ready()`).

## Importing traces and datasets

Import traces from Langfuse or LangSmith, or pull a split from Hugging Face Datasets, directly into an experience:

```python
client.import_langfuse(exp.experience_id, tags=["routing"], min_scores={"success": 0.8})
client.import_langsmith(exp.experience_id, project="support-router", only_scored=True)
client.import_huggingface(exp.experience_id, "org/dataset", split="train", limit=500)

# Or export locally without signing in to Spine (note: dataset comes first here)
local = spine.import_huggingface("gradiated/yoda", split="train", limit=50, output="yoda.jsonl")
print(len(local.records), local.summary_filename)
```

Notice the argument order for Hugging Face: `client.import_huggingface(experience_id, dataset, ...)` takes `experience_id` first, while the standalone `spine.import_huggingface(dataset, ...)` takes `dataset` first.

Provider credentials (`LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY`, `LANGSMITH_API_KEY`, `LANGSMITH_ENDPOINT`, `HF_TOKEN`) stay on your machine and are never sent to Spine. Trace imports omit raw prompt and output text by default (`include_io=False`), keeping structural summaries, spans, latency and cost metrics, and scores.

## Live answers, questions, and outcomes

```python
exp.serve()
answer = exp.decide({"stock": 4, "day": 2}, effort="fast", session_id="store-1")
client.report_outcome(answer["decision_id"], reward=1.5)
reply = exp.ask("Stock is at 4 on day 2. How much should I order?")
exp.stop_serving()
```

You can also call `client.experiences.decide(experience_id, state, ...)` and `client.experiences.ask(experience_id, question)` directly. [Serving an experience](serving.md) explains every field, including `taken`, `session_id`, `reset_session`, and `feedback`.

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

Both endpoints must lie on a UTC hour boundary and be at most 14 days apart. You can pass timezone-aware `datetime` objects, `date` objects interpreted as midnight UTC, or ISO strings such as `"2026-12-01T00:00:00Z"`. Each returned row is a dictionary with the hour, work type, GPU type, session, user, GPU time, exact `cost_micros`, and formatted `cost_usd`.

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
| `spine.SpineError` | Base class. Also raised when no key is available, the base URL is invalid, or an argument fails local validation. |
| `spine.APIError` | A request failed. `.status` holds the HTTP status or `None` on a connection error, and `.detail` holds the sanitized server message. |
| `spine.AuthenticationError` | Subclass of `APIError` raised on HTTP `401` when the server rejects the key. |

## Credentials without a request

```python
spine.has_credentials()     # True when a key is available
spine.resolve_api_key()     # returns the active key or raises spine.SpineError
spine.resolve_base_url()    # returns "https://api.cerebellar.si" unless overridden

store = spine.CredentialStore()   # reads the file written by `spine auth login`
store.default_key()               # returns a spine.StoredKey or None
```

## Safety

The client sends your API key only to the configured base URL, rejects plain HTTP to remote hosts, and never follows redirects. `repr(client)` omits the key. Signed upload links never receive your Spine API key. Keep keys out of source code by using `spine auth login` locally and `SPINE_API_KEY` on servers.
