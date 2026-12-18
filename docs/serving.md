# Serving an experience

When an experience produces a version that improves on your current method, Spine can serve it so your software can request structured decisions or ask plain-language questions. By default, `auto_serve` is enabled so new winning versions go live automatically. You can also turn serving on and off at any time without archiving the experience.

> **Where this stands.** Live serving is enabled gradually across organizations. The commands, SDK methods, and HTTP routes on this page are part of `spine` `0.10.0`.

## The short version

```sh
spine experience list                               # list experiences
spine experience status EXPERIENCE_ID               # inspect stage, schemas, and serving status
spine experience serve EXPERIENCE_ID                # turn live serving on
spine decide EXPERIENCE_ID --state @state.json      # request a decision
spine outcome DECISION_ID --reward 1.5              # report what happened
spine experience stop-serving EXPERIENCE_ID         # turn live serving off
```

## 1. Inspect the experience

```sh
spine experience status EXPERIENCE_ID
```

The output shows the current `stage`, plain-language `summary`, `improvement` verdict, serving status, budget usage, clarifying questions (if any), and two JSON schemas under `interface`:

- **Input schema (`input_schema`).** The state JSON object you send to `decide`.
- **Output schema (`output_schema`).** The action object returned by `decide`.

## 2. Turn serving on

```sh
spine experience serve EXPERIENCE_ID
```

The serving status transitions from `starting` to `live`. Check status with `spine experience status EXPERIENCE_ID`. In Python:

```python
import spine

client = spine.Client()
exp = client.experiences.get(experience_id)
exp.serve()
exp.status().serving.status     # "starting", then "live"
```

To control automatic serving or automatic idle sleep:

```sh
spine experience state EXPERIENCE_ID --auto-serve true --idle-sleep-hours 24
```

```python
exp.set_state(auto_serve=True, idle_sleep_hours=24)
```

## 3. Request a decision

Use `decide` from application code. You send a state JSON object matching `input_schema` and receive an action in milliseconds without calling a language model.

```sh
spine decide EXPERIENCE_ID --state '{"stock": 4, "day": 2}'
spine decide EXPERIENCE_ID --state @state.json
cat state.json | spine decide EXPERIENCE_ID --state -
```

```python
answer = exp.decide({"stock": 4, "day": 2})
answer["action"]          # action in output_schema
answer["confidence"]      # number between 0 and 1, or None
answer["alternatives"]    # other candidate actions with probabilities
answer["value"]           # expected outcome when reported
answer["decision_id"]     # identifier used to report the outcome
answer["latency_ms"]      # server latency in milliseconds when reported
```

Over HTTP from any language:

```sh
curl https://api.mythein.com/v1/experiences/EXPERIENCE_ID/decide \
  -H "X-API-Key: $SPINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"state": {"stock": 4, "day": 2}}'
```

```json
{
  "experience_id": "EXPERIENCE_ID",
  "decision_id": "7d3c9a52-1f0e-4c6b-9a5e-2b8d4f1e6a90",
  "action": {"order_cases": 3},
  "confidence": 0.82,
  "alternatives": [
    {"action": {"order_cases": 3}, "probability": 0.82},
    {"action": {"order_cases": 2}, "probability": 0.11}
  ],
  "value": -1.4,
  "latency_ms": 3.1
}
```

### Effort level

Set `effort` to control how much compute is spent on one decision: `fast` for the lowest latency, `standard` (default), or `deep` for a more thorough choice.

```sh
spine decide EXPERIENCE_ID --state @state.json --effort fast
```

```python
exp.decide(state, effort="fast")
```

### Shadow comparison

Include `taken` alongside `state` to pass the action your current system chose. The response adds `agrees_with_taken` so you can compare the live experience beside your existing method before switching traffic.

```sh
spine decide EXPERIENCE_ID --state @state.json --taken '{"order_cases": 0}'
```

### Stateful multi-step sessions

When `status.serving.supports_sessions` is `True`, pass `session_id` (1 to 64 ASCII characters: letters, digits, `.`, `_`, `:`, `-`) across sequential steps. Pass `reset_session` at episode boundaries, and optional `feedback` (when `supports_feedback` is `True`) using any subset of `prev_reward`, `prev_trial_done`, `trial_idx`, `trial_tick`, and `prev_action`:

```sh
spine decide EXPERIENCE_ID \
  --state @state.json \
  --session-id store-1 \
  --feedback '{"prev_reward": 1.0, "prev_trial_done": false}'
```

```python
exp.decide(
    state,
    session_id="store-1",
    reset_session=False,
    feedback={"prev_reward": 1.0, "prev_trial_done": False},
)
```

### Reporting outcomes

After a decision plays out, send its `reward` (a finite number in your score units), an `outcome` JSON payload, or both. You can report one outcome per `decision_id`. Outcomes stay private to your organization.

```sh
spine outcome DECISION_ID --reward -2 --outcome '{"late_deliveries": 2}'
```

```python
client.report_outcome(answer["decision_id"], reward=-2, outcome={"late_deliveries": 2})
```

```sh
curl https://api.mythein.com/v1/outcomes \
  -H "X-API-Key: $SPINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"decision_id": "7d3c9a52-1f0e-4c6b-9a5e-2b8d4f1e6a90", "reward": -2}'
```

## 4. Ask a question in words

When `status.serving.supports_chat` is `True`, use `ask` for plain-language explanations backed by the live experience's decision:

```sh
spine ask EXPERIENCE_ID "Stock is at 4 on day 2. How much should I order?"
```

```python
reply = exp.ask("Stock is at 4 on day 2. How much should I order?")
print(reply["answer"])
print(reply.get("decision"))   # underlying decision used to generate the text
```

Over HTTP:

```sh
curl https://api.mythein.com/v1/experiences/EXPERIENCE_ID/ask \
  -H "X-API-Key: $SPINE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"question": "Stock is at 4 on day 2. How much should I order?"}'
```

Word answers take longer than `decide`. Application code that only needs the action should call `decide`.

## 5. Turn serving off

```sh
spine experience stop-serving EXPERIENCE_ID
```

```python
exp.stop_serving()
```

Stopping serving halts live traffic while keeping the experience and its learned state intact so you can serve it again later. To stop both learning and serving and move the experience out of active views, run `spine experience archive EXPERIENCE_ID` (or `exp.archive()`).

## When a request is refused

| Response | Meaning |
| --- | --- |
| `401` | The API key is missing or invalid. |
| `403` | Live serving is not enabled for your organization yet. |
| `404` | No experience with that ID exists in your organization. Keys from another organization receive `404`. |
| `409` | The experience is not currently live, or does not yet have a version ready to serve. |
| `422` | Compare your JSON payload against `interface.input_schema` in `spine experience status`, or check allowed option fields. |
| `503` | The live experience did not answer. Retry, or stop and re-enable serving if it persists. |

## What you can and cannot see

The API exposes plain-language stage summaries, improvement verdicts, input and output JSON schemas, serving status, decision counts, update journals, uploaded file metadata, and GPU-hour budget usage. Internal training artifacts and runtime infrastructure are not exposed in API responses.
