# The Python SDK

```sh
pip install "git+https://github.com/mythein/spine.git#subdirectory=sdk"
```

Python 3.9 or newer; no dependencies. The package is `mythein-spine` and is
imported as `spine`. It is not on PyPI yet.

Training runs require an organization with training enabled. The device and algorithm
options below require matching versions of the client, API and worker.

## A client

```python
import spine

client = spine.Client()
```

With no arguments the client uses the same key and address as the
command-line tool: `SPINE_API_KEY` if set, otherwise the key that
`spine auth login` stored. Pass either explicitly to override:

```python
client = spine.Client(api_key="mth_...", base_url="https://api.mythein.com", timeout=30.0)
```

Creating a client makes no request. It raises `spine.SpineError` when no key
is available.

## Who am I

```python
me = client.whoami()
me.email, me.user_id, me.org_name, me.org_id
```

The quickest check that a key works.
`client.api_key_info()` returns the server's record of the key itself: its
id, name and note, never the key.

## Balance and prices

```python
balance = client.balance()
balance.usd        # Decimal("12.5")
balance.micros     # 12500000, millionths of a dollar
balance.currency   # "USD"

for price in client.prices():
    print(price.gpu_type, price.usd_per_gpu_hour, price.active)
```

Amounts are exact: integers of micro-dollars from the server, and `Decimal`
for dollars. `prices()` is an empty list while no price is published.

## Usage

```python
from datetime import datetime, timedelta, timezone

end = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
rows = client.usage(end - timedelta(days=7), end)

for row in rows:
    print(row["hour"], row["gpu_type"], row["gpu_hours"], row["cost_usd"])
```

Both ends must lie on a UTC hour boundary and be at most 14 days apart.
They can be timezone-aware `datetime`s, `date`s (midnight UTC) or strings
such as `"2026-12-01T00:00:00Z"`. Each row is a dictionary as the server
sends it: the hour, the kind of work, the GPU type, the base model, the
session, the user, GPU time and cost (`cost_micros` exact, `cost_usd` as a
string).

## Models and serving

```python
client.models()                      # the models your runs trained
client.models(served=True)           # those that are served now
client.serve_model(model_id)         # turn serving on
client.decide(model_id, state)       # a decision for a state
client.ask(model_id, "…")            # a question in words
client.stop_model(model_id)          # turn serving off; the model is kept
client.openai_base_url               # base_url for an OpenAI client
```

[Serving a model](serving.md) walks through each of these and what the
answers hold.

## Errors

```python
try:
    client.whoami()
except spine.AuthenticationError:
    print("The key is wrong or was revoked.")
except spine.APIError as error:
    print(error.status, error.detail)
```

| Error | When |
| --- | --- |
| `spine.SpineError` | Base class. Also: no key available, or an unusable base URL. |
| `spine.APIError` | A request failed. `.status` is the HTTP status (or `None` when the server could not be reached); `.detail` is the server's message. |
| `spine.AuthenticationError` | The server rejected the key (a kind of `APIError`, status 401). |

## Credentials without a request

```python
spine.has_credentials()     # True if a key is available
spine.resolve_api_key()     # the key to use, or raises spine.SpineError
spine.resolve_base_url()    # "https://api.mythein.com" unless overridden

store = spine.CredentialStore()   # the file `spine auth login` writes
store.default_key()               # a spine.StoredKey, or None
```

## Safety

The client sends the key only to the configured address, refuses plain HTTP
to another machine, and never follows a redirect. The key does not appear in
`repr(client)`. Keep keys out of source code: use `spine auth login` on your
own machine and `SPINE_API_KEY` on servers.

## Start a training run

Use the ID of an existing task. Check availability first. Starting a run authorizes work
within the supplied budget.

```python
if client.training_open():
    run = client.start_run(task_id, "0.5", device="auto", algorithm="vtrace")
    finished = client.wait_run(run["id"])
    print(finished["status"], finished.get("result"))
```

`device` accepts `auto`, `cpu` and `cuda`. The default `auto` considers the task, the worker's
hardware and the exact version of its simulator. Set `cuda` to require a GPU. An explicit
request can wait in the queue until a compatible worker is available. Training fails if
the checked source cannot use its compiled GPU implementation.

`algorithm` accepts `auto`, `vtrace`, `ppo` and `mcts`. With `auto` the plan can choose an
algorithm. The default learning rule is V-trace. PPO provides a synchronous comparison
and MCTS adds planning for environments that support lookahead. The distributed worker
uses V-trace. The top-level fields record the request. A successful worker reports the
actual device and algorithm in `result`. CPU time counts toward a wall-clock limit and
contributes zero GPU-hours. See [the command-line example](cli.md#training-a-task).
