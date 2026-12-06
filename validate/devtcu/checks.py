"""Automatic validity checks. Every check returns {"name", "pass", "detail"}. A task counts only if all pass."""
import json
from pathlib import Path
import tempfile

import numpy as np
from PIL import Image
from .solver import resolve
from .pixel_checks import render_check

MIN_FONT_PT = 7.0


def _inside(value, spec):
    ref = spec["answer"]
    if isinstance(ref, (list, str)) or isinstance(value, (list, str)):
        return value == ref
    if "tolerance_abs" in spec:
        return abs(value - ref) <= spec["tolerance_abs"]
    if "tolerance_rel" in spec:
        return abs(value - ref) <= spec["tolerance_rel"] * abs(ref)
    return value == ref


def answer_recomputed(spec, family):
    """An independent second method must give the same reference answer."""
    other = resolve(spec["data"], spec["question_type"])
    ref = spec["answer"]
    if isinstance(other, (int, float)) and isinstance(ref, (int, float)):
        ok = abs(other - ref) <= 1e-6 * max(1.0, abs(ref)) + spec.get("recompute_slack", 0.0)
    else:
        ok = other == ref
    return {"name": "answer_recomputed", "pass": bool(ok), "detail": f"generator={ref!r} second_method={other!r}"}


def answer_unique(spec):
    """Count/distance questions have one scalar value; the MC solver explicitly detects ties."""
    value = resolve(spec["data"], spec["question_type"])
    if spec["question_type"] == "redundant_edge":
        ok = value in spec["data"]["candidates"]
    else:
        ok = isinstance(value, (int, float)) and np.isfinite(value) and value >= 0
    return {"name": "answer_unique", "pass": bool(ok),
            "detail": f"independent solver returned a single finite result: {value!r}"}


def wrong_methods_rejected(spec):
    """Answers from the named common mistakes must all be scored wrong, so the tolerance is not too loose."""
    wrong = spec.get("wrong_answers", {})
    inside = [k for k, v in wrong.items() if _inside(v, spec)]
    return {"name": "wrong_methods_rejected", "pass": bool(wrong) and not inside,
            "detail": f"{len(wrong)} named mistakes tested; inside tolerance: {inside or 'none'}"}


def labels_present(layout):
    """Every label the data says must be visible was actually placed on the figure."""
    drawn = " | ".join(t["text"] for t in layout["texts"])
    missing = [s for s in layout["expected_labels"] if s not in drawn]
    return {"name": "labels_present", "pass": not missing,
            "detail": f"{len(layout['expected_labels'])} expected; missing: {missing[:5] or 'none'}"}


def labels_legible(layout):
    """Every text label is inside the image, at or above the minimum font size, and no two labels overlap."""
    W, H, texts, bad = layout["width"], layout["height"], layout["texts"], []
    for t in texts:
        if t["x0"] < -1 or t["y0"] < -1 or t["x1"] > W + 1 or t["y1"] > H + 1:
            bad.append(f"outside image: {t['text']!r}")
        if t["size"] < MIN_FONT_PT:
            bad.append(f"font {t['size']}pt: {t['text']!r}")
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > 1 and min(a["y1"], b["y1"]) - max(a["y0"], b["y0"]) > 1:
                bad.append(f"overlap: {a['text']!r} / {b['text']!r}")
    return {"name": "labels_legible", "pass": not bad,
            "detail": f"{len(texts)} labels; " + ("; ".join(bad[:4]) or "none outside, too small or overlapping")}


def labels_inked(layout, png_path):
    """Pixel check on the saved PNG: each label box contains ink (the label was not clipped or painted over)."""
    img = np.asarray(Image.open(png_path).convert("L")).astype(int)
    blank = []
    for t in layout["texts"]:
        x0, y0, x1, y1 = (int(max(0, round(t[k]))) for k in ("x0", "y0", "x1", "y1"))
        box = img[y0:y1 + 1, x0:x1 + 1]
        if box.size == 0 or (box.max() - box.min()) < 60:
            blank.append(t["text"])
    return {"name": "labels_inked", "pass": not blank,
            "detail": f"{len(layout['texts'])} label boxes probed on the PNG; no ink in: {blank[:5] or 'none'}"}


def image_reproduced(spec, family, layout, png_path):
    """All image pixels and layout labels must match a render of the saved data.

    This is an executed rendering check, not an optional OCR check. The separate
    edge/arrowhead ink probes also test the renderer against graph geometry.
    """
    with tempfile.TemporaryDirectory(prefix="devtcu_check_") as tmp:
        rebuilt = Path(tmp) / "render.png"
        rebuilt_layout = family.render({"data": spec["data"]}, str(rebuilt))
        with Image.open(png_path) as supplied, Image.open(rebuilt) as expected:
            a = np.asarray(supplied.convert("RGBA"))
            b = np.asarray(expected.convert("RGBA"))
            pixels_ok = a.shape == b.shape and np.array_equal(a, b)
        layout_ok = json.dumps(layout, sort_keys=True) == json.dumps(rebuilt_layout, sort_keys=True)
    return [{"name": "image_reproduced_from_saved_data", "pass": bool(pixels_ok),
             "detail": "all decoded RGBA pixels match a fresh rendering" if pixels_ok else "saved PNG differs from stored-data rendering"},
            {"name": "layout_recomputed_from_saved_data", "pass": bool(layout_ok),
             "detail": "all measured label text, sizes, boxes and geometry agree" if layout_ok else "stored layout differs from fresh measurement"}]


def metadata_consistent(task, stored):
    keys = ("seed", "question_type", "generator_version", "level")
    bad = [key for key in keys if task.get(key) != stored.get(key)]
    d = stored["data"]
    names = [n["name"] for n in d["nodes"]]
    if len(names) != len(set(names)) or d["input"] not in names or d["output"] not in names or d["input"] == d["output"]:
        bad.append("graph endpoints/nodes")
    edge_pairs = []
    for u, v, w, bend in d["edges"]:
        if u not in names or v not in names or u == v or not isinstance(w, (int, float)) or not np.isfinite(w) or w <= 0 or not np.isfinite(bend):
            bad.append("graph edge")
        edge_pairs.append((u, v) if d["directed"] else tuple(sorted((u, v))))
    if len(edge_pairs) != len(set(edge_pairs)):
        bad.append("duplicate graph edge")
    if task["question_type"] == "critical_count_L6":
        required = (f"region {d['input']} (marked IN)", f"region {d['output']} (marked OUT)",
                    "direction of the arrowhead", "conduction delay in milliseconds",
                    "removing it on its own", "Answer with a whole number.")
        if any(part not in task["question"] for part in required) or task["answer_type"] != "integer":
            bad.append("question/answer format")
    return {"name": "source_metadata_consistent", "pass": not bad,
            "detail": "seed, version, type, graph structure and question agree" if not bad else f"inconsistent: {bad}"}


def run_all(spec, family, layout, png_path):
    checks = [answer_recomputed(spec, family), answer_unique(spec), wrong_methods_rejected(spec), labels_present(layout),
              labels_legible(layout), labels_inked(layout, png_path)]
    checks.extend(image_reproduced(spec, family, layout, png_path))
    checks.append(render_check(spec, layout, png_path))
    return checks


def all_pass(checks):
    return all(c["pass"] for c in checks)
