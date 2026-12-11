"""Ask a served model for a decision.

    python examples/ask_a_model.py MODEL_ID state.json

Prints the model's training figures, turns serving on if it is off and open,
asks for a decision for the state in the file, and leaves serving as it found it.
"""

import json
import sys
import time

import spine


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    model_id, state_path = sys.argv[1], sys.argv[2]
    with open(state_path, encoding="utf-8") as f:
        state = json.load(f)

    client = spine.Client()
    model = client.model(model_id)
    training, evaluation = model["training"], model["evaluation"]
    print(f"{model['name']}: trained in {training['seconds']:.0f} s, result: {evaluation['verdict']}")

    was_on = model["serving"]["status"] == "on"
    if not was_on:
        if not client.serving_open():
            print("Serving is not open yet, so this model cannot be asked.")
            return 1
        client.serve_model(model_id)
        for _ in range(60):
            if client.model(model_id)["serving"]["status"] == "on":
                break
            time.sleep(2)
        else:
            print("The model did not start within two minutes.")
            return 1

    try:
        answer = client.decide(model_id, state)
        print("Action:", json.dumps(answer["action"]))
        print(f"Confidence: {answer['confidence']:.0%}")
        for other in answer["alternatives"]:
            print(f"  weighed {json.dumps(other['action'])}: {other['probability']:.0%}")
    finally:
        if not was_on:
            client.stop_model(model_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())
