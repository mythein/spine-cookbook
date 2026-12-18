"""Ask a live experience for a decision.

    python examples/ask_an_experience.py EXPERIENCE_ID state.json

Prints the experience status, turns live serving on if it is off, asks for a
decision for the state in the file, and leaves serving as it found it.
"""

import json
import sys
import time

import spine


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    experience_id, state_path = sys.argv[1], sys.argv[2]
    with open(state_path, encoding="utf-8") as f:
        state = json.load(f)

    client = spine.Client()
    exp = client.experiences.get(experience_id)
    status = exp.last_status
    print(f"{status.name}: stage={status.stage} ({status.summary})")
    if status.improvement is not None:
        print(f"Improvement: {status.improvement.verdict} - {status.improvement.headline}")

    was_live = status.serving.status == "live"
    started_here = False
    try:
        if not was_live:
            exp.serve()
            started_here = True
            for _ in range(60):
                if exp.status().serving.status == "live":
                    break
                time.sleep(2)
            else:
                print("The experience did not go live within two minutes.", file=sys.stderr)
                return 1

        answer = exp.decide(state)
        print("Action:", json.dumps(answer["action"]))
        if answer.get("decision_id"):
            print("Decision ID:", answer["decision_id"])
        if answer.get("confidence") is not None:
            print(f"Confidence: {answer['confidence']:.0%}")
        for other in answer.get("alternatives") or []:
            prob = other.get("probability", other.get("prob"))
            label = f": {prob:.0%}" if prob is not None else ""
            print(f"  weighed {json.dumps(other['action'])}{label}")
    finally:
        if started_here:
            exp.stop_serving()
    return 0


if __name__ == "__main__":
    sys.exit(main())
