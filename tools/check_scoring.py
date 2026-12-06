"""Offline smoke checks for the shared evaluator; never calls a model API.

Run from the repository root:
    python tools/check_scoring.py
    python tools/check_scoring.py --tasks tasks/final --out evidence/scoring_smoke.json
"""
from __future__ import annotations

import argparse
import copy
import datetime
import hashlib
import json
import math
from pathlib import Path
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval.scoring import normal_label, parse_answer, score_answer


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _display_path(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path.resolve())


def _wrong_answer(task: dict) -> tuple[object, str]:
    answer = copy.deepcopy(task["answer"])
    if task.get("pipeline") == "reconstruction":
        # Keep hole/candidate IDs unique and preserve the complete structure.
        # Move exactly one center beyond the stated tolerance so geometry, not
        # a malformed duplicate ID, makes this a wrong answer.
        tolerance = float(task.get("scoring", {}).get("center_tolerance_px", 30))
        answer[0]["center"][0] = float(answer[0]["center"][0]) + max(100.0, 10 * tolerance)
        return answer, "Move one center beyond tolerance; keep all IDs and other placements intact"
    kind = task["answer_type"]
    if kind in ("number", "integer"):
        truth = float(answer)
        tolerance = (0.0 if kind == "integer" else
                     float(task.get("tolerance_abs", abs(truth) * task.get("tolerance_rel", 0))))
        offset = max(1000000.0, 10 * abs(tolerance) + 1.0, .5 * abs(truth))
        wrong = truth + offset
        if not math.isfinite(wrong):
            wrong = truth - offset
        if not math.isfinite(wrong) or abs(wrong - truth) <= tolerance:
            raise ValueError("Cannot construct a finite wrong numeric answer outside tolerance")
        return (int(wrong) if kind == "integer" else wrong), "Change numeric value beyond accepted tolerance"
    if kind == "sequence":
        if not answer:
            return ["deliberately wrong sequence"], "Replace empty sequence with a nonempty sequence"
        if isinstance(answer[0], (int, float)) and not isinstance(answer[0], bool):
            answer[0] = float(answer[0]) + 1000000
        else:
            replacement = "deliberately wrong sequence element"
            while normal_label(replacement) == normal_label(answer[0]):
                replacement += " wrong"
            answer[0] = replacement
        return answer, "Change one sequence element while retaining its length"
    wrong = "deliberately wrong label"
    while normal_label(wrong) == normal_label(answer):
        wrong += " wrong"
    return wrong, "Replace the expected label with an unrelated label"


def _cases(task: dict) -> list[tuple[str, str, bool, str]]:
    wrong, mutation = _wrong_answer(task)
    malformed = "This is not an answer."
    if task["answer_type"] not in ("number", "integer"):
        while normal_label(malformed) == normal_label(task["answer"]):
            malformed += " Unusable."
    return [
        ("gold_json", "FINAL ANSWER: " + json.dumps(task["answer"], ensure_ascii=False, allow_nan=False),
         True, "Exact reference answer encoded as JSON"),
        ("wrong_answer_json", "FINAL ANSWER: " + json.dumps(wrong, ensure_ascii=False, allow_nan=False),
         False, mutation),
        ("malformed_nonanswer", "FINAL ANSWER: " + malformed, False, "Text containing no supplied answer"),
        ("malformed_empty_final_answer", "FINAL ANSWER:", False, "Answer marker without a value"),
        ("empty_raw_reply", "", False, "Empty response"),
        ("whitespace_final_answer", "FINAL ANSWER: \t\n  ", False, "Answer marker followed only by whitespace"),
    ]


def check(task_folder: Path, output: Path) -> dict:
    task_file = task_folder / "tasks.jsonl"
    report = {
        "purpose": "Offline parse/scoring smoke verification using synthetic replies; no model/API calls or model-performance claims.",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "runtime": {"python": sys.version, "executable": sys.executable,
                    "implementation": platform.python_implementation(), "platform": platform.platform()},
        "inputs": {"task_file": _display_path(task_file)},
        "code_sha256": {},
        "cases": [],
        "input_errors": [],
    }
    for source in (Path(__file__), ROOT / "eval/scoring.py", ROOT / "validate/visual_reconstruction/scoring.py"):
        if source.is_file():
            report["code_sha256"][_display_path(source)] = _sha256(source)
    tasks = []
    try:
        report["inputs"]["task_file_sha256"] = _sha256(task_file)
        for line_number, line in enumerate(task_file.read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if not isinstance(row, dict):
                raise ValueError(f"Line {line_number} is not a task object")
            tasks.append(row)
        if not tasks:
            raise ValueError("The task file has no records")
    except (OSError, ValueError, TypeError) as exc:
        report["input_errors"].append(f"{type(exc).__name__}: {exc}")
    if not report["input_errors"]:
        for task in tasks:
            try:
                samples = _cases(task)
            except (KeyError, ValueError, TypeError, IndexError, OverflowError) as exc:
                report["input_errors"].append(f"{task.get('task_id', '?')}: {type(exc).__name__}: {exc}")
                continue
            for name, response, expected, description in samples:
                case = {
                    "task_id": task.get("task_id"), "pipeline": task.get("pipeline"),
                    "answer_type": task["answer_type"], "case": name, "description": description,
                    "response": response, "expected_correct": expected,
                }
                try:
                    parsed = parse_answer(response, task)
                    scored = score_answer(task, parsed, task_folder)
                    case.update(parsed=parsed, score_result=scored,
                                passed=(bool(scored["correct"]) is expected))
                except Exception as exc:
                    case.update(parsed=None, score_result=None, passed=False,
                                exception={"type": type(exc).__name__, "message": str(exc)})
                report["cases"].append(case)
    passed = sum(case["passed"] for case in report["cases"])
    report["summary"] = {
        "task_count": len(tasks), "case_count": len(report["cases"]),
        "passed": passed, "failed": len(report["cases"]) - passed,
        "input_error_count": len(report["input_errors"]),
        "all_passed": bool(tasks) and not report["input_errors"]
                      and len(report["cases"]) == 6 * len(tasks)
                      and passed == len(report["cases"]),
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tasks", type=Path, default=ROOT / "tasks/final", help="Folder containing tasks.jsonl")
    parser.add_argument("--out", type=Path, default=ROOT / "evidence/scoring_smoke.json", help="Evidence JSON path")
    args = parser.parse_args()
    report = check(args.tasks.resolve(), args.out.resolve())
    print(json.dumps(report["summary"], indent=2))
    for error in report["input_errors"]:
        print("INPUT ERROR:", error)
    for case in report["cases"]:
        if not case["passed"]:
            print("FAIL:", case["task_id"], case["case"], case.get("exception", case.get("score_result")))
    print("Evidence:", args.out.resolve())
    return 0 if report["summary"]["all_passed"] else (2 if report["input_errors"] else 1)


if __name__ == "__main__":
    raise SystemExit(main())
