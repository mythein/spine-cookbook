# Examples

Short programs that use the Python SDK. Each is a file in the cookbook's
[`examples/`](https://github.com/mythein/spine-cookbook/tree/main/examples)
folder, shown here as it is there.

Run one after the [quickstart](quickstart.md), with the SDK installed and a key
stored by `spine auth login`:

```sh
git clone https://github.com/mythein/spine-cookbook.git
cd spine-cookbook
python examples/first_connection.py
```

## Check a connection

Checks that a key works and prints whose it is. The first thing to run when
something does not connect.

{{ example: examples/first_connection.py }}

## A usage report

Adds up the last seven days of GPU time by GPU type, from the same figures
`spine billing usage` shows.

{{ example: examples/usage_report.py }}

## Ask a model for a decision

Turns a model on, asks it for a decision for the state in a file and leaves
serving as it found it. [Serving a model](serving.md) explains each call.

```sh
python examples/ask_a_model.py MODEL_ID state.json
```

{{ example: examples/ask_a_model.py }}
