"""Focused offline integration check; no model/API use.

Run from repository root with `python -m validate.devtcu.smoke_check`.
Outputs measured evidence to validate/devtcu/smoke_results.json.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import time

import matplotlib.pyplot as plt
from PIL import Image

from generators.devtcu.adapter import generate_task, validate_task


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def floyd_warshall_witness(data):
    """Third algorithm, independent of both NetworkX and the validator's Dijkstra."""
    nodes = [n["name"] for n in data["nodes"]]
    source, target = data["input"], data["output"]

    def distance(removed=None):
        distances = {(u, v): (0 if u == v else float("inf")) for u in nodes for v in nodes}
        for index, (u, v, weight, _) in enumerate(data["edges"]):
            if index == removed:
                continue
            distances[u, v] = weight
        for k in nodes:
            for u in nodes:
                for v in nodes:
                    distances[u, v] = min(distances[u, v], distances[u, k] + distances[k, v])
        return distances[source, target]

    baseline = distance()
    failures = []
    for index, (u, v, weight, _) in enumerate(data["edges"]):
        delay = distance(index)
        failures.append({"edge": [u, v], "delay": weight,
                         "after_removal": delay if delay != float("inf") else "unreachable",
                         "critical": delay > baseline})
    return {"source": source, "target": target, "baseline_delay_ms": baseline,
            "critical_count": sum(row["critical"] for row in failures), "all_edge_removals": failures}


def main():
    evidence = {"generator": "devtcu-1.2", "question_type": "critical_count_L6",
                "selected_seed": 1, "fresh_seed": 6, "model_api_calls": 0,
                "optional_ocr": "not used; exact RGBA rerender and graph-geometry pixel checks are executed"}
    first = Path(__file__).parent / "smoke" / "first"
    task = json.loads((first / "task.json").read_text(encoding="utf-8"))
    data = json.loads((first / task["data"]).read_text(encoding="utf-8"))
    evidence["selected_validation"] = validate_task(task, str(first))
    evidence["independent_floyd_warshall_witness"] = floyd_warshall_witness(data["data"])
    assert evidence["selected_validation"]["passed"]
    assert evidence["independent_floyd_warshall_witness"]["critical_count"] == task["answer"]

    mutations = {}
    changed = copy.deepcopy(task)
    changed["answer"] += 1
    mutations["wrong_answer"] = validate_task(changed, str(first))
    assert not mutations["wrong_answer"]["checks"]["answer_recomputed"]

    changed = copy.deepcopy(task)
    changed["seed"] += 1
    mutations["wrong_seed_metadata"] = validate_task(changed, str(first))
    assert not mutations["wrong_seed_metadata"]["checks"]["source_metadata_consistent"]

    with tempfile.TemporaryDirectory(prefix="devtcu_mutations_") as tmp:
        root = Path(tmp)
        (root / "images").mkdir()
        (root / "data").mkdir()
        (root / task["data"]).write_bytes((first / task["data"]).read_bytes())
        with Image.open(first / task["image"]) as original:
            Image.new("RGB", original.size, "white").save(root / task["image"])
        mutations["blank_image"] = validate_task(task, tmp)
        assert not mutations["blank_image"]["checks"]["image_reproduced_from_saved_data"]
        assert not mutations["blank_image"]["checks"]["edges_match_adjacency"]

        (root / task["image"]).write_bytes((first / task["image"]).read_bytes())
        changed_data = copy.deepcopy(data)
        changed_data["data"]["edges"][0][2] += 1
        (root / task["data"]).write_text(json.dumps(changed_data), encoding="utf-8")
        mutations["wrong_saved_edge_delay"] = validate_task(task, tmp)
        assert not mutations["wrong_saved_edge_delay"]["checks"]["image_reproduced_from_saved_data"]

        changed_data = copy.deepcopy(data)
        changed_data["layout"]["texts"][0]["text"] = "WRONG LABEL"
        (root / task["data"]).write_text(json.dumps(changed_data), encoding="utf-8")
        mutations["wrong_layout_text"] = validate_task(task, tmp)
        assert not mutations["wrong_layout_text"]["checks"]["layout_recomputed_from_saved_data"]

    evidence["mutation_checks"] = {name: {"rejected": not result["passed"],
                                         "failed_checks": [k for k, passed in result["checks"].items() if not passed]}
                                   for name, result in mutations.items()}
    print("Five mutations rejected; starting deterministic rebuild and fresh task", flush=True)

    with tempfile.TemporaryDirectory(prefix="devtcu_regen_") as tmp:
        start = time.monotonic()
        # Deliberately pollute global style to test member isolation.
        with plt.style.context("ggplot"):
            repeated = generate_task(1, "critical_count_L6", tmp)
        evidence["rebuild_elapsed_seconds"] = round(time.monotonic() - start, 3)
        evidence["determinism"] = {
            "image": digest(first / task["image"]) == digest(Path(tmp) / repeated["image"]),
            "data": digest(first / task["data"]) == digest(Path(tmp) / repeated["data"]),
            "question": task["question"] == repeated["question"],
            "answer": task["answer"] == repeated["answer"],
            "full_record": task == repeated,
            "image_sha256": digest(Path(tmp) / repeated["image"]),
            "data_sha256": digest(Path(tmp) / repeated["data"]),
        }
        assert all(evidence["determinism"][k] for k in ("image", "data", "question", "answer", "full_record"))
        print("Deterministic rebuild passed, including global-style isolation", flush=True)
        start = time.monotonic()
        fresh = generate_task(6, "critical_count_L6", tmp)
        evidence["fresh_elapsed_seconds"] = round(time.monotonic() - start, 3)
        evidence["fresh_task"] = fresh
        fresh_data = json.loads((Path(tmp) / fresh["data"]).read_text(encoding="utf-8"))["data"]
        evidence["fresh_independent_witness"] = floyd_warshall_witness(fresh_data)
        assert evidence["fresh_independent_witness"]["critical_count"] == fresh["answer"]
    evidence["passed"] = True
    evidence_path = Path(__file__).parent / "smoke_results.json"
    evidence_path.write_text(json.dumps(evidence, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": True, "selected_answer": task["answer"], "fresh_answer": fresh["answer"],
                      "evidence": str(evidence_path)}, indent=2))


if __name__ == "__main__":
    main()
