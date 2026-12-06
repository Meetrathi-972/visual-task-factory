"""Publish readable evaluation evidence and standard CSV without model calls."""
import argparse
import csv
import json
from pathlib import Path

COLUMNS = ["model", "task_id", "status", "parsed", "question_type", "response", "ref_answer", "correct", "finish_reason", "error"]


def compact(value):
    text = json.dumps(value, ensure_ascii=False) if isinstance(value, (dict, list)) else str(value)
    return text.replace("|", "\\|").replace("\n", " ")


def write_report(tasks, rows, details, results_dir, config):
    results_dir = Path(results_dir)
    models = list(dict.fromkeys(row["model"] for row in rows))
    assert len(rows) == len(tasks) * len(models)
    assert len({(r["model"], r["task_id"]) for r in rows}) == len(rows)
    assert all(r["status"] == "ok" and r["finish_reason"] == "stop" and not r["error"] for r in rows)
    with (results_dir / "responses.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(row[k], ensure_ascii=False) if isinstance(row[k], (list, dict)) else row[k] for k in COLUMNS})
    lines = ["# Evaluation of the current validated task set", "",
             f"{len(tasks)} validated tasks; {len(rows)} complete model responses. Every response has status `ok`, finish_reason `stop`, and an empty error field.", "",
             f"Requested settings: temperature `{config['temperature']}`, reasoning effort `{config['reasoning']['effort']}`, fixed max_tokens `{config['max_tokens']}` for both models. The exact prompts, image hashes and settings are in each `raw/` record; the full model registry and input contract are in `run_config.json`.", "",
             "OpenRouter's registry omits temperature from these models' supported parameters. The requests include temperature 0, but the API responses do not attest whether a provider enforces it.", "",
             "| Model | Correct | Accuracy |", "|---|---:|---:|"]
    for model in models:
        subset = [r for r in rows if r["model"] == model]
        correct = sum(r["correct"] for r in subset)
        lines.append(f"| `{model}` | {correct}/{len(subset)} | {100 * correct / len(subset):.1f}% |")
    lines += ["", "## Per-task outcomes", "", "| Task | Reference | " + " | ".join(models) + " |", "|---|---|" + "---|" * len(models)]
    lookup = {(r["model"], r["task_id"]): r for r in rows}
    for task in tasks:
        tid = task["task_id"]
        ref = "Five-placement array (see task record)" if task["pipeline"] == "reconstruction" else compact(task["answer"])
        cells = []
        for model in models:
            row = lookup[model, tid]
            result = details.get(f"{model}/{tid}", {})
            answer = (f"{round(result.get('score', 0) * 5)}/5 placements fully correct" if task["pipeline"] == "reconstruction" else f"answer {compact(row['parsed'])}")
            cells.append(f"{'Correct' if row['correct'] else 'Incorrect'}; {answer}")
        lines.append(f"| `{tid}` | {ref} | " + " | ".join(cells) + " |")
    lines += ["", "## Scope and audit trail", "",
              "All reported validated tasks and both models are retained, including correct answers. There is no selection of the best reply from repeated attempts. Cached replies are reused only when the exact question, images, instructions, model and settings match.", "",
              "`responses.csv` and `responses.jsonl` contain the same scored rows. `scoring_details.json` records placement-level reconstruction checks. `raw/` contains full provider responses, including available reasoning, completion metadata, request fingerprints and usage. `history/` contains superseded publication snapshots, not additional independent experiments.", "",
              "The PCB handoff and unvalidated diagnostic observations are supplementary material and are excluded from these accuracy totals. This current set is still below the ten-task target.", ""]
    (results_dir / "REPORT.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", required=True, type=Path)
    parser.add_argument("--results", required=True, type=Path)
    args = parser.parse_args()
    tasks = [json.loads(line) for line in (args.tasks / "tasks.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = [json.loads(line) for line in (args.results / "responses.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
    details = json.loads((args.results / "scoring_details.json").read_text(encoding="utf-8"))
    config = json.loads((args.results / "run_config.json").read_text(encoding="utf-8"))
    write_report(tasks, rows, details, args.results, config)
    print(f"Published CSV and report for {len(rows)} responses")
