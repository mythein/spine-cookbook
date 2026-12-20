# Examples

These short Python scripts use the `spine` `0.10.0` SDK. Each script is stored in the [`examples/`](https://github.com/mythein/spine-cookbook/tree/main/examples) directory of this repository and rendered directly from source below.

Run any script after completing the [quickstart](quickstart.md) with the SDK installed and a key stored by `spine auth login`:

```sh
git clone https://github.com/mythein/spine-cookbook.git
cd spine-cookbook
python examples/first_connection.py
```

## Check a connection

Verifies that the active API key works and prints the signed-in email, organization, and prepaid balance. Run this first when troubleshooting connectivity.

{{ example: examples/first_connection.py }}

## A usage report

Sums the last seven days of GPU time by GPU type using the same data behind `spine billing usage`.

{{ example: examples/usage_report.py }}

## Ask an experience for a decision

Turns live serving on if needed, requests a decision for a state JSON file, and restores the prior serving state. [Serving an experience](serving.md) explains every call.

```sh
python examples/ask_an_experience.py EXPERIENCE_ID state.json
```

{{ example: examples/ask_an_experience.py }}

## Import traces or a dataset and follow status

Imports scored Langfuse traces (or a Hugging Face dataset split when Langfuse keys are unset) into an experience and follows its status while active. Omit `EXPERIENCE_ID` to export a normalized JSONL file locally without signing in.

```sh
python examples/import_traces.py EXPERIENCE_ID
```

{{ example: examples/import_traces.py }}
