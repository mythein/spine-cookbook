"""Import traces or a Hugging Face split into an experience, or export locally.

Requires `spine` 0.10.0 or later. Pass an experience ID (with a stored key from
`spine auth login` or `SPINE_API_KEY`) to upload straight to that experience and
follow active progress, or omit it to inspect a local JSONL export without
signing in.
"""

import os
import sys

import spine


def print_status(status: spine.ExperienceStatus) -> None:
    pct = f" ({status.progress_percent}%)" if status.progress_percent is not None else ""
    print(f"[{status.stage}{pct}] {status.summary}")


def main() -> None:
    experience_id = sys.argv[1] if len(sys.argv) > 1 else None
    use_langfuse = bool(
        os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY")
    )
    dataset = os.environ.get("HF_DATASET", "gradiated/yoda")

    if not experience_id:
        if use_langfuse:
            imported = spine.import_langfuse(only_scored=True, limit=200, output="langfuse_traces.jsonl")
        else:
            imported = spine.import_huggingface(dataset, split="train", limit=100, output="dataset.jsonl")
        print(f"Exported {len(imported.records)} records to {imported.output_path}.")
        return

    client = spine.Client()
    if use_langfuse:
        imported = client.import_langfuse(experience_id, only_scored=True, limit=200)
    else:
        imported = client.import_huggingface(experience_id, dataset, split="train", limit=100)
    print(f"Uploaded {len(imported.records)} records ({imported.data_filename}).")

    exp = client.experiences.get(experience_id)
    status = exp.last_status
    print_status(status)
    if status.stage in ("setting_up", "training", "updating"):
        done = exp.wait_ready(on_status=print_status)
        print(f"Settled: {done.stage} - {done.summary}")


if __name__ == "__main__":
    main()
