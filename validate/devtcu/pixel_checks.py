"""Check saved PNG connection and arrowhead ink against stored graph geometry."""
from itertools import combinations
import numpy as np
from PIL import Image

# ---------------------------------------------------------------- picture check: drawn lines == stored adjacency
def render_check(spec, layout, png_path):
    """Every stored connection is drawn, no line appears between unconnected regions, and (one-way networks) every
    arrowhead is drawn at the target end of its connection and not at the source end."""
    from generators.devtcu.connectome import (EDGE_RGB, NODE_R, curve, arrow_head, _tip_r, _poly_dist)

    d = spec["data"]
    img = np.asarray(Image.open(png_path).convert("RGB")).astype(int)
    H, W = img.shape[:2]
    ink = (np.abs(img - np.array(EDGE_RGB)).max(axis=2) < 60) & (img.max(axis=2) - img.min(axis=2) < 40)
    ox, oy, sx, sy = layout["data_to_px"]
    to_px = lambda p: np.array([ox + p[0] * sx, oy + p[1] * sy]) if np.ndim(p) == 1 else np.c_[ox + p[:, 0] * sx, oy + p[:, 1] * sy]
    pos = {nd["name"]: np.array([nd["x"], nd["y"]]) for nd in d["nodes"]}
    node = {n: to_px(p) for n, p in pos.items()}
    boxes = [(t["x0"] - 12, t["y0"] - 12, t["x1"] + 12, t["y1"] + 12) for t in layout["texts"]]   # incl. the label box border
    polys = {(u, v): to_px(curve(pos, u, v, b, 60)) for u, v, _, b in d["edges"]}
    heads = {(u, v): to_px(arrow_head(pos, u, v, b, _tip_r(d, v))[0]) for u, v, _, b in d["edges"]} if d["directed"] else {}

    ring = {d["input"]: 1.45, d["output"]: 1.45}

    def free(p, own=None):
        if any(np.linalg.norm(p - q) < NODE_R * ring.get(n, 1.12) * sx + 4 for n, q in node.items()):
            return False
        if any(b[0] <= p[0] <= b[2] and b[1] <= p[1] <= b[3] for b in boxes):
            return False
        others = [pts for e, pts in polys.items() if e != own]
        return (all(_poly_dist(p, pts) > 9 for pts in others)
                and all(_poly_dist(p, np.r_[h, h[:1]]) > 9 for e, h in heads.items() if e != own))

    def hit(p, r):
        x, y = int(round(p[0])), int(round(p[1]))
        return bool(ink[max(0, y - r):min(H, y + r + 1), max(0, x - r):min(W, x + r + 1)].any())

    missing, probes_e = [], 0
    for e, pts in polys.items():
        sample = [pts[i] for i in range(6, 55, 4)]
        sample = [p for p in sample if free(p, own=e)]
        probes_e += len(sample)
        if len(sample) < 2 or sum(hit(p, 2) for p in sample) < 0.8 * len(sample):
            missing.append("{}-{}".format(*e))
    linked = {frozenset(e) for e in polys}
    phantom, probes_n = [], 0
    for u, v in combinations(node, 2):
        if frozenset((u, v)) in linked:
            continue
        for f in (0.33, 0.5, 0.67):
            p = node[u] + f * (node[v] - node[u])
            if free(p):
                probes_n += 1
                if hit(p, 1):
                    phantom.append(f"{u}-{v}")
                    break
    bad_heads = []
    inh = {tuple(e) for e in d["rules"]["inhibitory"]} if d.get("rules") else set()
    for (u, v), tri in heads.items():
        tip, base_mid = tri[0], (tri[1] + tri[2]) / 2
        side = (tri[1] - tri[2]) / np.linalg.norm(tri[1] - tri[2])
        probe = tip + 0.6 * (base_mid - tip)
        filled = hit(probe + side * 4, 1) and hit(probe - side * 4, 1)
        if (u, v) in inh:     # inhibitory: a flat bar across the tip, and no filled arrowhead behind it
            half = np.linalg.norm(tri[1] - tri[2]) / 2
            bar_ok = hit(tip + side * 0.9 * half, 1) and hit(tip - side * 0.9 * half, 1)
            wide = 0.6 * half                       # inside a real arrowhead, well clear of the line's own width
            looks_filled = hit(probe + side * wide, 0) and hit(probe - side * wide, 0)
            if not bar_ok or looks_filled:
                bad_heads.append(f"{u}-|{v} bar {'missing' if not bar_ok else 'drawn as an arrowhead'}")
        elif not filled:
            bad_heads.append(f"{u}->{v} head missing")
        if any(e[:2] == [v, u] for e in d["edges"]):
            continue                                       # two-way pair: the other arrow really does end at u
        rev = to_px(arrow_head(pos, v, u, 0.0, _tip_r(d, u))[0])   # where a wrongly drawn head would sit
        rp = rev[0] + 0.6 * ((rev[1] + rev[2]) / 2 - rev[0])
        rside = (rev[1] - rev[2]) / np.linalg.norm(rev[1] - rev[2])
        if free(rp, own=(u, v)) and hit(rp + rside * 5, 1) and hit(rp - rside * 5, 1):
            bad_heads.append(f"{u}->{v} has a head at the source end")
    detail = (f"{len(polys)} stored connections, {probes_e} probes on drawn lines; missing: {missing[:4] or 'none'}; "
              f"{probes_n} probes between unconnected regions; phantom lines: {phantom[:4] or 'none'}")
    if d["directed"]:
        detail += (f"; {len(heads)} line ends checked ({len(inh)} inhibitory bars, {len(heads) - len(inh)} arrowheads) at "
                   f"target and source; wrong: {bad_heads[:4] or 'none'}")
    return {"name": "edges_match_adjacency", "pass": not missing and not phantom and not bad_heads, "detail": detail}
