# Serving a model

A finished training run produces a model. Serving turns that model on so your software can request decisions from it. You can turn serving on and off at any time without deleting the model.

> **Where this stands.** Model serving is not open to all accounts yet. The commands, SDK methods, and API endpoints on this page are already available in `spine` 0.3.0 and later. Until serving opens for your organization, turning a model on returns "Serving is not open yet." and starts nothing.

## The short version

```sh
spine model list                                  # list trained models
spine model serve MODEL_ID                        # turn serving on
spine model list --served                         # list models currently served
spine model decide MODEL_ID --state @state.json   # request a decision
spine model stop MODEL_ID                         # turn serving off while keeping the model
```

`spine model enable` and `spine model disable` are aliases for `serve` and `stop`. The console **Models** page displays the same models and serving controls.

## 1. Inspect the model

```sh
spine model info MODEL_ID
```

The output shows training duration, practice volume, evaluation scores against your baseline on unseen scenarios, and two JSON schemas:

- **State schema.** The situation you send to the model as JSON.
- **Decision schema.** The action object the model returns.

Those two schemas define the entire model interface and use the field names from your task data.

You can only serve a model that beat your baseline. A model that did not beat the baseline stays stored so you can inspect its metrics, but it cannot be served.

## 2. Turn serving on

```sh
spine model serve MODEL_ID
```

The model transitions from `Starting` to `Served`. Check status with `spine model info`, or list active models with `spine model list --served`. In Python:

```python
import spine

client = spine.Client()
client.serve_model(model_id)
client.model(model_id)["serving"]["status"]     # "starting", then "on"
client.models(served=True)                      # active models
```

An organization can serve up to two models at the same time. Stop one model before serving a third.

### Standard or low latency

Models serve in the `standard` tier unless you request `low-latency` when turning serving on:

```sh
spine model serve MODEL_ID --latency-tier low-latency
```

```python
client.serve_model(model_id, latency_tier="low-latency")
client.model(model_id)["serving"]["latency_tier"]   # "low-latency"
```

- `standard`, the default, runs the trained model as saved.
- `low-latency` runs faster on compatible hardware. The model stays in `Starting` until compatible hardware is available.

Both tiers use the same stored model, so you can switch between them by stopping the model and serving it again. Because `low-latency` can choose a different action on a small fraction of states, compare both tiers on your own test states before switching production traffic. `--latency-tier` requires `spine` 0.7.0 or later.

## 3. Request a decision

Use `decide` from application code. You send a state JSON object and receive the model's action in milliseconds without calling a language model.

```sh
spine model decide MODEL_ID --state '{"stock": 4, "day": 2}'
spine model decide MODEL_ID --state @state.json
cat state.json | spine model decide MODEL_ID --state -
```

```python
answer = client.decide(model_id, {"stock": 4, "day": 2})
answer["action"]          # action in the model's decision schema
answer["confidence"]      # number between 0 and 1
answer["alternatives"]    # other candidate actions with probabilities
answer["value"]           # expected outcome
answer["policy_top"]      # top actions sorted best first with probabilities
answer["decision_id"]     # identifier used to report the outcome
answer["latency_ms"]      # server latency in milliseconds when reported
```

Over HTTP from any language:

```sh
curl https://api.mythein.com/v1/models/MODEL_ID/decide \
  -H "Authorization: Bearer $SPINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"state": {"stock": 4, "day": 2}}'
```

```json
{
  "model": "MODEL_ID",
  "decision_id": "7d3c9a52-1f0e-4c6b-9a5e-2b8d4f1e6a90",
  "action": {"order_cases": 3},
  "confidence": 0.82,
  "alternatives": [
    {"action": {"order_cases": 3}, "probability": 0.82},
    {"action": {"order_cases": 2}, "probability": 0.11}
  ],
  "policy_top": [
    {"action": {"order_cases": 3}, "probability": 0.82},
    {"action": {"order_cases": 2}, "probability": 0.11}
  ],
  "value": -1.4,
  "latency_ms": 3.1
}
```

**Effort level.** Set `effort` to control how much computation the model spends on one decision. Supported values are `fast` for the lowest latency, `standard` by default, and `deep` for a more thorough search that takes longer.

```sh
spine model decide MODEL_ID --state @state.json --effort fast
```

```python
client.decide(model_id, state, effort="fast")
```

`--effort` requires `spine` 0.7.0 or later. The API refuses `search_budget_ms`, which earlier versions used.

**Shadow comparison.** Include `taken` alongside `state` to pass the action your current system chose. The response adds `agrees_with_taken` so you can evaluate the model beside your current method before acting on its output.

```sh
spine model decide MODEL_ID --state @state.json --taken '{"order_cases": 0}'
```

The `/decide` endpoint accepts `state`, optional `taken`, and optional `effort`. Any other field is rejected.

**Reporting outcomes.** After a decision plays out, send its `reward` in your task's score units, an arbitrary `outcome` JSON payload, or both. You can report one outcome per `decision_id`. Outcomes stay private to your organization so you can monitor performance and inform future training runs.

```sh
spine model outcome DECISION_ID --reward -2 --outcome '{"late_deliveries": 2}'
```

```python
client.report_outcome(answer["decision_id"], reward=-2, outcome={"late_deliveries": 2})
```

```sh
curl https://api.mythein.com/v1/outcomes \
  -H "Authorization: Bearer $SPINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"decision_id": "7d3c9a52-1f0e-4c6b-9a5e-2b8d4f1e6a90", "reward": -2}'
```

## 4. Ask a question in words

Use the chat endpoint for people and chat tools. It follows the OpenAI Chat Completions format, so any OpenAI client works when pointed at `https://api.mythein.com/v1` with your Spine API key and `MODEL_ID`:

```python
from openai import OpenAI

client = OpenAI(base_url="https://api.mythein.com/v1", api_key="<your Spine API key>")
answer = client.chat.completions.create(
    model="MODEL_ID",
    messages=[{"role": "user", "content": "Stock is at 4 on day 2. How much should I order?"}],
)
print(answer.choices[0].message.content)
```

```sh
spine model ask MODEL_ID "Stock is at 4 on day 2. How much should I order?"
```

```python
answer = client.ask(model_id, "Stock is at 4 on day 2. How much should I order?")
answer["choices"][0]["message"]["content"]
answer["decision"]        # underlying decision used to generate the text
```

The explanation comes directly from the model's decision, and every figure matches either your input or the returned `decision` object. If your message omits required state fields, the reply asks for the missing values and omits `decision`.

Keep two constraints in mind:

- Word answers take tens of seconds. Application code that only needs the action should call `decide`.
- Setting `stream: true` is accepted, and the complete reply arrives in one chunk.

`spine model info` reports whether a served model accepts word questions under "Questions in words". When it reports No, `decide` still works.

The same OpenAI-compatible route is also mounted at `https://api.mythein.com/oai/api/v1`. Both routes accept credentials via `Authorization: Bearer` or `X-API-Key`.

## 5. Turn serving off

```sh
spine model stop MODEL_ID
```

```python
client.stop_model(model_id)
```

Stopping a model halts serving while keeping the trained model stored so you can serve it again later. To delete a model permanently, stop it first and then run `spine model delete MODEL_ID`.

## When a request is refused

| Response | Meaning |
| --- | --- |
| `401` | The API key is missing or invalid. |
| `403` "Serving is not open yet." | Serving is not enabled for your organization yet. |
| `404` | No model with that ID exists in your organization. Keys from another organization receive `404`. |
| `409` "The model is not being served." | Turn serving on before calling `decide` or `ask`. |
| `409` on `serve` | The model did not beat the baseline, or two models are already served. |
| `422` "The state is not in the form this model takes" | Compare your JSON payload against the state schema in `spine model info`. |
| `422` on another field | `/decide` accepts only `state`, `taken`, and `effort`. |
| `503` "The model did not answer. Try again." | Retry the request. If it keeps failing, stop and serve the model again. |

## What you can and cannot see

The API exposes training duration, practice volume, GPU-hours, evaluation metrics, state and decision schemas, serving status, and decision counts. Model weight files and internal runtime infrastructure are not exposed in API responses.
