"""StrictSymbolicEngine — Zero-Dependency Multi-Hop BFS GraphRAG & 0%-Hallucination Verifier.

CLI Usage:
    python symbolic_engine.py stats
    python symbolic_engine.py query "Atlas" --hops 2
    python symbolic_engine.py path "Storage" "Atlas"
    python symbolic_engine.py verify "Vanillin" "has_formula" "C8H8O3"
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any


class StrictSymbolicEngine:
    """Deterministic symbolic graph index supporting exact verification and multi-hop BFS."""

    def __init__(self, jsonl_path: str | Path = "dist/bodhi_knowledge_graph.jsonl") -> None:
        self.jsonl_path = Path(jsonl_path)
        self.triplets: list[dict[str, Any]] = []
        self.adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.rev_adj: dict[str, list[dict[str, Any]]] = defaultdict(list)
        self.exact_index: dict[tuple[str, str, str], dict[str, Any]] = {}
        self.entity_display: dict[str, str] = {}
        if self.jsonl_path.is_file():
            self.load(self.jsonl_path)

    @staticmethod
    def _norm(text: str) -> str:
        return " ".join(str(text).strip().lower().split())

    def load(self, path: Path) -> int:
        self.triplets.clear()
        self.adj.clear()
        self.rev_adj.clear()
        self.exact_index.clear()
        self.entity_display.clear()
        with path.open("r", encoding="utf-8") as stream:
            for line in stream:
                line = line.strip()
                if not line:
                    continue
                t = json.loads(line)
                s_raw, p_raw, o_raw = str(t["subject"]), str(t["predicate"]), str(t["object"])
                s_k, p_k, o_k = self._norm(s_raw), self._norm(p_raw), self._norm(o_raw)
                self.entity_display.setdefault(s_k, s_raw)
                self.entity_display.setdefault(o_k, o_raw)
                self.triplets.append(t)
                self.adj[s_k].append(t)
                self.rev_adj[o_k].append(t)
                self.exact_index[(s_k, p_k, o_k)] = t
        return len(self.triplets)

    def stats(self) -> dict[str, Any]:
        predicates = {self._norm(t["predicate"]) for t in self.triplets}
        sources: dict[str, int] = defaultdict(int)
        padded = 0
        for t in self.triplets:
            sources[str(t.get("source", "unknown"))] += 1
            if "connected_axis_" in str(t.get("predicate", "")).lower():
                padded += 1
        return {
            "total_triplets": len(self.triplets),
            "unique_entities": len(self.entity_display),
            "unique_predicates": len(predicates),
            "synthetic_padded_triplets": padded,
            "synthetic_padding_ratio": round((padded / max(len(self.triplets), 1)) * 100.0, 4),
            "sources": dict(sorted(sources.items())),
        }

    def verify(self, subject: str, predicate: str, obj: str) -> dict[str, Any]:
        """Strict zero-hallucination fact check: returns VERIFIED only if exact grounded edge exists."""
        key = (self._norm(subject), self._norm(predicate), self._norm(obj))
        hit = self.exact_index.get(key)
        if hit is not None:
            return {
                "verdict": "VERIFIED",
                "confidence": hit.get("confidence", 1.0),
                "evidence": hit,
            }
        return {
            "verdict": "UNSUPPORTED",
            "confidence": 0.0,
            "evidence": None,
        }

    def query(self, entity: str, hops: int = 2, limit: int = 25) -> dict[str, Any]:
        """Deterministic multi-hop BFS neighborhood retrieval with exact provenance."""
        start = self._norm(entity)
        if start not in self.entity_display:
            matches = [k for k in self.entity_display if start in k][:5]
            if not matches:
                return {"entity": entity, "found": False, "hops": hops, "facts": []}
            start = matches[0]

        visited: set[str] = {start}
        queue: deque[tuple[str, int]] = deque([(start, 0)])
        collected: list[dict[str, Any]] = []
        seen_keys: set[tuple[str, str, str]] = set()

        while queue and len(collected) < limit:
            curr, depth = queue.popleft()
            if depth >= hops:
                continue
            for edge in self.adj.get(curr, []):
                ek = (self._norm(edge["subject"]), self._norm(edge["predicate"]), self._norm(edge["object"]))
                if ek not in seen_keys:
                    seen_keys.add(ek)
                    collected.append({"hop": depth + 1, "direction": "out", **edge})
                nxt = ek[2]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, depth + 1))
                if len(collected) >= limit:
                    break
            for edge in self.rev_adj.get(curr, []):
                if len(collected) >= limit:
                    break
                ek = (self._norm(edge["subject"]), self._norm(edge["predicate"]), self._norm(edge["object"]))
                if ek not in seen_keys:
                    seen_keys.add(ek)
                    collected.append({"hop": depth + 1, "direction": "in", **edge})
                nxt = ek[0]
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, depth + 1))

        return {
            "entity": self.entity_display.get(start, entity),
            "found": True,
            "hops": hops,
            "fact_count": len(collected),
            "facts": collected,
        }

    def shortest_path(self, source_entity: str, target_entity: str, max_hops: int = 4) -> dict[str, Any]:
        """Finds shortest grounded reasoning chain between two entities via undirected BFS."""
        src = self._norm(source_entity)
        dst = self._norm(target_entity)
        if src not in self.entity_display or dst not in self.entity_display:
            return {"found": False, "source": source_entity, "target": target_entity, "path": []}
        if src == dst:
            return {"found": True, "source": self.entity_display[src], "target": self.entity_display[dst], "hops": 0, "path": []}

        visited: set[str] = {src}
        queue: deque[tuple[str, list[dict[str, Any]]]] = deque([(src, [])])
        while queue:
            curr, path = queue.popleft()
            if len(path) >= max_hops:
                continue
            neighbors = [(self._norm(e["object"]), e) for e in self.adj.get(curr, [])] + [
                (self._norm(e["subject"]), e) for e in self.rev_adj.get(curr, [])
            ]
            for nxt, edge in neighbors:
                new_path = [*path, edge]
                if nxt == dst:
                    return {
                        "found": True,
                        "source": self.entity_display[src],
                        "target": self.entity_display[dst],
                        "hops": len(new_path),
                        "path": new_path,
                    }
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append((nxt, new_path))
        return {"found": False, "source": self.entity_display[src], "target": self.entity_display[dst], "path": []}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bodhi-Metal StrictSymbolicEngine (0%-Hallucination GraphRAG CLI)")
    parser.add_argument("--graph", default="dist/bodhi_knowledge_graph.jsonl", help="Path to knowledge graph JSONL")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("stats", help="Show graph statistics and synthetic padding audit")

    p_q = sub.add_parser("query", help="Multi-hop BFS query around an entity")
    p_q.add_argument("entity")
    p_q.add_argument("--hops", type=int, default=2)
    p_q.add_argument("--limit", type=int, default=15)

    p_p = sub.add_parser("path", help="Find shortest reasoning path between two entities")
    p_p.add_argument("source")
    p_p.add_argument("target")
    p_p.add_argument("--max-hops", type=int, default=4)

    p_v = sub.add_parser("verify", help="Verify exact (subject, predicate, object) triplet")
    p_v.add_argument("subject")
    p_v.add_argument("predicate")
    p_v.add_argument("obj")

    args = parser.parse_args(argv)
    engine = StrictSymbolicEngine(args.graph)
    if not engine.triplets:
        print(json.dumps({"error": f"No triplets loaded from {args.graph}"}, ensure_ascii=False))
        return 1

    if args.cmd == "stats":
        out = engine.stats()
    elif args.cmd == "query":
        out = engine.query(args.entity, hops=args.hops, limit=args.limit)
    elif args.cmd == "path":
        out = engine.shortest_path(args.source, args.target, max_hops=args.max_hops)
    else:
        out = engine.verify(args.subject, args.predicate, args.obj)

    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
