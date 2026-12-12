# Serving a model

A training run that finishes leaves a model. Serving turns that model on, so
that your own code can ask it what to do. You turn serving on and off; the
model itself is kept either way.

> **Where this stands.** Serving is not open yet. The commands and requests
> on this page are in the tool, the SDK and the API already; until serving
> opens, turning a model on answers "Serving is not open yet." and nothing
> is started. They need `spine` 0.3.0 or later.

## The short version

```sh
spine model list                      # the models your runs trained
spine model serve MODEL_ID            # turn serving on
spine model list --served             # what is served now
spine model decide MODEL_ID --state @state.json
spine model stop MODEL_ID             # turn serving off; the model is kept
```

`spine model enable` and `spine model disable` are other names for `serve`
and `stop`. The console's **Models** page shows the same models, with the
same on and off.

## 1. Look at the model

```sh
spine model info MODEL_ID
```

You see how long the model trained and on how much practice, how it did
against your current method on scenarios it never trained on, and two
forms:

- **what a state looks like**: the situation you ask about, as JSON;
- **what a decision looks like**: what the model answers with.

Those two forms are the model's whole interface. They come from your task:
the fields are the ones of your own data.

A model is served only if it did better than your current method. One that
did not is kept, and you can read its figures, but it cannot be turned on.

## 2. Turn serving on

```sh
spine model serve MODEL_ID
```

The model is `Starting` and then `Served`. `spine model info` shows which;
`spine model list --served` lists every model that is on. From Python:

```python
import spine

client = spine.Client()
client.serve_model(model_id)
client.model(model_id)["serving"]["status"]     # "starting", then "on"
client.models(served=True)                      # the models that are on
```

An organization can have two models served at once. Turn one off to serve
another.

### The numbers it answers in

A model is served in fp32 unless you ask for another precision when you turn it on:

```sh
spine model serve MODEL_ID --precision bf16
spine model serve MODEL_ID --precision nvfp4
spine model serve MODEL_ID --precision nvfp4 --nvfp4-activations
```

```python
client.serve_model(model_id, precision="nvfp4")
client.model(model_id)["serving"]["precision"]   # "nvfp4"
```

- `fp32`, the default, answers with the model's own weights.
- `bf16` computes in bfloat16, which is faster on GPUs.
- `nvfp4` quantizes the weights between the model's hidden layers to 4-bit numbers when it is
  loaded: each group of 16 values shares one scale, and the whole matrix has one more. The
  first layer and the output layers keep fp32. It needs a model with two or more hidden layers
  and a GPU with FP4 tensor cores, and the model waits as `Starting` until one is free. With
  `--nvfp4-activations` those layers' inputs are 4-bit too.

The stored model is the same in every precision, so you can serve it one way and then another.
To change how a served model answers, turn it off and serve it again. A 4-bit model can choose
a different action from the fp32 one for a few states, so compare the two on your own states
before you switch.

## 3. Ask for a decision

This is the route for software. You send a state and get the action the
model would take. **A decision never calls a language model**: it is the
model's own answer, in milliseconds.

```sh
spine model decide MODEL_ID --state '{"stock": 4, "day": 2}'
spine model decide MODEL_ID --state @state.json
cat state.json | spine model decide MODEL_ID --state -
```

```python
answer = client.decide(model_id, {"stock": 4, "day": 2})
answer["action"]          # what to do, in the model's decision form
answer["confidence"]      # 0 to 1
answer["alternatives"]    # the other actions it weighed, each with a probability
answer["value"]           # the outcome it expects
answer["policy_top"]      # the actions it weighed most, best first, each with a probability
answer["decision_id"]     # to report the outcome against
answer["search_stats"]    # simulations, depth, time_ms and backend: how it was found
```

Over HTTP, with any language:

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
  "search_stats": {"simulations": 64, "depth": 9, "time_ms": 12.4, "backend": "cpu"}
}
```

**The fastest answer.** `search_budget_ms` is how long the model may look
ahead before it answers, from 0 to 10000. With `0` the model answers from its
network alone, which is the fastest decision; without it, the model searches
as it was trained to.

```sh
spine model decide MODEL_ID --state @state.json --search-budget-ms 0
```

```python
client.decide(model_id, state, search_budget_ms=0)
```

**Comparing with what you do today.** Send `taken` beside the state, the
action your own system took, and the answer also says whether the two agree
(`agrees_with_taken`). This lets you run a model next to your current method
before you act on it.

```sh
spine model decide MODEL_ID --state @state.json --taken '{"order_cases": 0}'
```

The request takes a state and, if you like, `taken` and `search_budget_ms`.
Nothing else.

**Reporting what happened.** When you know how a decision turned out, send
its outcome: the reward it earned, in the units the task is scored in, what
happened in your own form (any JSON), or both. One outcome a decision. They
are kept with the decision, in your organization only, to watch whether the
model still fits your world and to train the next one.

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

This is the route for people and chat tools. It is OpenAI-compatible, so any
OpenAI client works: give it the address below, your Spine API key and the
model's id.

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
answer = client.ask(model_id, "Stock is at 4 on day 2. How much should I order?")   # spine.Client
answer["choices"][0]["message"]["content"]
answer["decision"]        # the decision the text was written from
```

The text is written from the model's own decision: the numbers in it are
the decision's numbers or yours. The decision itself comes with the answer,
under `decision`. If the question does not give the model enough to make a
state, the answer asks you for what is missing and carries no decision.

Two things to know:

- An answer in words takes much longer than a decision (tens of seconds).
  Software that needs the decision calls `decide`.
- `stream: true` is accepted; the whole text arrives in one piece.

`spine model info` says whether a served model answers questions in words
("Questions in words: Yes"). When it says No, `decide` still works.

The same route is also at `https://api.mythein.com/oai/api/v1`, for clients
set up for that layout. Both take the key as `Authorization: Bearer` or as
`X-API-Key`.

## 5. Turn serving off

```sh
spine model stop MODEL_ID
```

```python
client.stop_model(model_id)
```

The model stops answering and is kept. Turn it on again whenever you like.
To remove a model for good, turn it off and then `spine model delete MODEL_ID`.

## When a request is refused

| Answer | What it means |
| --- | --- |
| `401` | The key is missing or was rejected. |
| `403` "Serving is not open yet." | Serving has not opened. |
| `404` | There is no such model in your organization. A key of another organization gets this for your models. |
| `409` "The model is not being served." | Turn serving on first. |
| `409` on `serve` | The model did not beat your current method, or two models are served already. |
| `422` "The state is not in the form this model takes" | Compare the state with the form `spine model info` shows. The answer says which field, when it can. |
| `422` on any other field | A request takes `state` and `taken` only. |
| `503` "The model did not answer. Try again." | Try again; if it stays, turn serving off and on. |

## What you can and cannot see

You see how a model was trained in general terms (time, amount of practice,
GPU-hours), how it did, the form of its states and decisions, whether it is
served and how many decisions it has made. A model's files are not handed
out, and where and how a model runs is not part of any answer.
