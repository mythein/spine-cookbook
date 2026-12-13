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
client.decide(model_id, state)       # a decision for a state; search_budget_ms=0 is the fastest
client.report_outcome(decision_id, reward=-2)  # what happened after it
client.ask(model_id, "…")            # a question in words
client.stop_model(model_id)          # turn serving off; the model is kept
client.openai_base_url               # base_url for an OpenAI client
```

[Serving a model](serving.md) walks through each of these and what the
answers hold.

## Checkpoints and session traces

The same as the `spine checkpoint`, `spine session` and
`spine billing checkpoint-storage` commands, in `spine` 0.6.1 and later. They
need the training side of the API, which is not served yet; until it is they
raise `spine.APIError` with status 404.

```python
path = "spine://run-1/sampler_weights/final"
client.checkpoints(limit=20)         # the newest across your runs; limit=None for all
client.checkpoints("run-1")          # every checkpoint of one run, oldest first
client.checkpoint(path)              # size, type, whether it is public, when it expires
client.download_checkpoint(path)     # into run-1_sampler_weights_final/, whole or not at all
client.publish_checkpoint(path)      # usable by anyone with the path; unpublish_checkpoint undoes it
client.set_checkpoint_ttl(path, 86400)  # delete it in a day; None keeps it
client.delete_checkpoint(path)
client.checkpoint_storage()["rows"]  # storage the organization's checkpoints take, by owner
client.export_trace("sess-1")        # the session's timeline, written to sess-1.trace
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

`device` accepts `auto`, `cpu` and `cuda`. With `auto`, the default, the platform places the
run. A run that must train on a GPU (`cuda`) is not open yet, and the platform refuses it.

`algorithm` accepts `auto`, `vtrace`, `ppo` and `mcts`. With `auto` the platform chooses, and
its default learning rule is V-trace. PPO is a synchronous comparison and MCTS adds planning
for tasks where looking ahead decides the outcome. The run's top-level fields record what was
asked for. A finished run reports the device it trained on in `result.device`, and the
algorithm in `result.algorithm` when you chose one. Time on the CPU counts toward the run's
time limit and adds no GPU-hours: a run on the CPU reports `result.cpu_hours` and a
`result.gpu_hours` of 0, a run on a GPU its `result.gpu_hours`. See
[the command-line example](cli.md#training-a-task).

`optimizer` accepts `auto`, `adam`, `adamw` and `muon`. With `auto` the platform uses Adam.
AdamW adds weight decay. Muon orthogonalizes the steps of the weight matrices between hidden
layers and suits networks with two or more hidden layers trained over many iterations. A
finished run reports the optimizer in `result.optimizer` when you chose one.

`precision` accepts `auto` (fp32), `fp32`, `bf16` and `fp64`, and `rollout_precision` accepts
`auto` and `nvfp4`. `bf16` is mixed precision on a GPU's tensor cores; the weights and the
optimizer's state stay in fp32, and on the CPU the run trains in fp32. `fp64` is the reference.
`nvfp4` plays the practice episodes in 4 bits on GPUs with FP4 tensor cores, for networks with
two or more hidden layers; it goes with `vtrace` and `auto`, not with `ppo` nor `fp64`. A finished run reports `result.precision` (what
it trained in) and `result.rollout_precision` when you chose them.

```python
client.start_run(task_id, 0.5, precision="bf16", rollout_precision="nvfp4")
```
