"""Import traces or a Hugging Face split into a task and follow training metrics.

Requires `spine` 0.9.0 or later and a stored API key from `spine auth login`.
Pass a task ID to upload straight to that task, or omit it to inspect a local
export first.
"""

import os
import sys

import spine


def print_live(run: dict) -> None:
    metrics = run.get("metrics") or {}
    best = metrics.get("best") or {}
    parts = [spine.progress_bar(run)]
    if metrics.get("iteration") is not None and metrics.get("total_iterations"):
        parts.append(f"iter {metrics['iteration']}/{metrics['total_iterations']}")
    if best.get("score") is not None:
        parts.append(f"best {best['score']:.1f}")
    if metrics.get("episodes_per_sec"):
        parts.append(f"{metrics['episodes_per_sec']:.0f} ep/s")
    print("  |  ".join(parts))


def main() -> None:
    client = spine.Client()
    task_id = sys.argv[1] if len(sys.argv) > 1 else None

    if os.environ.get("LANGFUSE_PUBLIC_KEY") and os.environ.get("LANGFUSE_SECRET_KEY"):
        if task_id:
            imported = client.import_langfuse(task_id, only_scored=True, limit=200)
        else:
            imported = spine.import_langfuse(only_scored=True, limit=200, output="langfuse_traces.jsonl")
    else:
        dataset = os.environ.get("HF_DATASET", "gradiated/yoda")
        if task_id:
            imported = client.import_huggingface(dataset, task_id, split="train", limit=100)
        else:
            imported = spine.import_huggingface(dataset, split="train", limit=100, output="dataset.jsonl")

    print(f"Prepared {len(imported.records)} records ({imported.data_filename}).")
    if not task_id or not client.training_open():
        return

    run = client.start_run(task_id, max_gpu_hours="0.5", profile="balanced")
    done = client.wait_run(run["id"], on_progress=print_live)
    print(f"Final status: {done['status']}  result: {done.get('result')}")


if __name__ == "__main__":
    main()
