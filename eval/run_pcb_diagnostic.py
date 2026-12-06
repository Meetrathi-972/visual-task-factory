"""Observe both models on a supplied PCB image; no validity or accuracy claim.

The PCB generator and independent validators are absent. This diagnostic does
not add the PCB example to the reported validated set or score model failures.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from eval.run_eval import MODELS, RESPONSE_INSTRUCTIONS, dump, request_one
from eval.scoring import parse_answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--handoff", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--task-id", default="pcb_03")
    parser.add_argument("--max-tokens", type=int, default=64000)
    args = parser.parse_args()
    folder = args.handoff / "tasks"
    tasks = [json.loads(line) for line in (folder / "tasks.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    task = next(t for t in tasks if t["task_id"] == args.task_id)
    config = {"temperature": 0, "reasoning": {"effort": "high"}, "max_tokens": args.max_tokens}
    dump(args.out / "run_config.json", {
        "scope": "unvalidated PCB diagnostic; excluded from reported task scores",
        "models": MODELS, **config, "response_instructions": RESPONSE_INSTRUCTIONS,
        "task_id": task["task_id"], "question": task["question"],
        "limitation": "Supplied reference and image cannot be independently regenerated or validated without missing source.",
    })
    def run(model):
        saved = request_one(task, folder, model, config, args.out)
        return {"model": model, "task_id": task["task_id"], "response": saved["response"],
                "parsed": parse_answer(saved["response"], task), "supplied_reference_unverified": task["answer"],
                "finish_reason": saved["finish_reason"], "scored": False,
                "scope": "unvalidated diagnostic; excluded from final accuracy"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        rows = list(pool.map(run, MODELS))
    dump(args.out / "observations.json", {"all_responses_complete": True, "scored": False, "observations": rows})
    for row in rows:
        print(f"PCB diagnostic {row['model']}: complete, parsed={row['parsed']!r}, not scored", flush=True)


if __name__ == "__main__":
    main()
