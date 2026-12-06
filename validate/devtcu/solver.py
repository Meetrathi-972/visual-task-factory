"""Independent handwritten shortest-path/max-flow validator. No NetworkX.

Preserved from the teammate handoff and separated from generation.
"""
import heapq
from collections import deque

# ---------------------------------------------------------------- second solver (no NetworkX)
def _adj(d):
    adj = {nd["name"]: {} for nd in d["nodes"]}
    for u, v, w, _ in d["edges"]:
        adj[u][v] = w if d["weighted"] else 1
        if not d["directed"]:
            adj[v][u] = adj[u][v]
    return adj


def _dijkstra(adj, s, t, drop=None, drops=()):
    """drop: one (u, v, both_ways) to skip; drops: a list of them."""
    skip = set()
    for u0, v0, both in ([drop] if drop else []) + list(drops):
        skip.add((u0, v0))
        if both:
            skip.add((v0, u0))
    dist, heap = {s: 0}, [(0, s)]
    while heap:
        du, u = heapq.heappop(heap)
        if u == t:
            return du
        if du > dist[u]:
            continue
        for v, w in adj[u].items():
            if (u, v) in skip:
                continue
            if du + w < dist.get(v, float("inf")):
                dist[v] = du + w; heapq.heappush(heap, (du + w, v))
    return float("inf")


def _max_flow_unit(adj, s, t):
    """Edmonds-Karp, capacity 1 on every arc (both arcs of an undirected edge) = number of edge-disjoint paths."""
    cap = {}
    for u in adj:
        for v in adj[u]:
            cap[(u, v)] = cap.get((u, v), 0) + 1
            cap.setdefault((v, u), 0)
    nbr = {u: set() for u in adj}
    for u, v in cap:
        nbr[u].add(v)
    flow = 0
    while True:
        prev, q = {s: None}, deque([s])
        while q and t not in prev:
            u = q.popleft()
            for v in sorted(nbr[u]):
                if v not in prev and cap[(u, v)] > 0:
                    prev[v] = u; q.append(v)
        if t not in prev:
            return flow
        v = t
        while prev[v] is not None:
            u = prev[v]; cap[(u, v)] -= 1; cap[(v, u)] += 1; v = u
        flow += 1


def _adj_rules(d, drops=()):
    """Level 5, written separately from _effective: skip inhibitory arcs, arcs touching the lesion, and failed arcs;
    each arc costs its line delay plus the processing delay of the region it enters (OUT adds none)."""
    r, t = d["rules"], d["output"]
    banned = {tuple(e) for e in r["inhibitory"]} | {tuple(e) for e in drops}
    adj = {nd["name"]: {} for nd in d["nodes"]}
    for u, v, w, _ in d["edges"]:
        if (u, v) in banned or r["lesion"] in (u, v):
            continue
        adj[u][v] = w + (0 if v == t else r["node_delay"][v])
    return adj


def resolve(d, qtype):
    if d.get("rules"):
        s, t = d["input"], d["output"]
        if qtype == "delay_after_failure":
            return _dijkstra(_adj_rules(d, [d["candidates"]["X"], d["candidates"]["Y"]]), s, t)
        d0 = _dijkstra(_adj_rules(d), s, t)
        return sum(_dijkstra(_adj_rules(d, [(u, v)]), s, t) > d0 for u, v, _, _ in d["edges"])
    adj = _adj(d)
    if qtype == "min_edge_cut":
        return _max_flow_unit(adj, d["input"], d["output"])
    s, t, both = d["input"], d["output"], not d["directed"]
    d0 = _dijkstra(adj, s, t)
    if qtype == "critical_count":
        return sum(_dijkstra(adj, s, t, drop=(u, v, both)) > d0 for u, v, _, _ in d["edges"])
    if qtype == "delay_after_failure":
        return _dijkstra(adj, s, t, drops=[(*d["candidates"]["X"], both), (*d["candidates"]["Y"], both)])
    keep = [L for L, (u, v) in d["candidates"].items()
            if _dijkstra(adj, d["input"], d["output"], drop=(u, v, not d["directed"])) == d0]
    return keep[0] if len(keep) == 1 else f"AMBIGUOUS{keep}"


