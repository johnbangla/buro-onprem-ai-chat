from __future__ import annotations

from collections import deque, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from .models import JoinRule

@dataclass(frozen=True)
class Edge:
    a: str
    b: str
    a_col: str
    b_col: str
    join_type: str

def _load_edges() -> List[Edge]:
    edges: List[Edge] = []
    for jr in JoinRule.objects.select_related("left_table", "right_table").all():
        a = jr.left_table.name
        b = jr.right_table.name
        jt = (jr.join_type or "INNER").upper()
        edges.append(Edge(a=a, b=b, a_col=jr.left_column, b_col=jr.right_column, join_type=jt))
        edges.append(Edge(a=b, b=a, a_col=jr.right_column, b_col=jr.left_column, join_type=jt))
    return edges

def build_join_clauses(tables: List[str], base_table: Optional[str] = None) -> Tuple[str, List[str]]:
    """Build JOIN clauses connecting all tables using JoinRule graph.

    Returns (from_sql, warnings). Raises ValueError if graph can't connect.
    """
    if not tables:
        raise ValueError("No tables provided")

    base = base_table or tables[0]
    want: Set[str] = set(tables)
    if base not in want:
        base = tables[0]

    edges = _load_edges()
    adj: Dict[str, List[Edge]] = defaultdict(list)
    for e in edges:
        adj[e.a].append(e)

    parent: Dict[str, Tuple[str, Edge]] = {}
    q = deque([base])
    seen = {base}

    while q:
        cur = q.popleft()
        for e in adj.get(cur, []):
            nxt = e.b
            if nxt in seen:
                continue
            seen.add(nxt)
            parent[nxt] = (cur, e)
            q.append(nxt)

    missing = sorted(list(want - seen))
    if missing:
        raise ValueError(f"Join graph cannot connect tables: {missing}. Add JoinRules to connect them.")

    warnings: List[str] = []
    join_lines: List[str] = []

    # spanning-tree joins in the same order as requested tables
    for t in tables:
        if t == base:
            continue
        p, e = parent[t]
        jt = e.join_type
        if jt not in {"INNER", "LEFT", "RIGHT", "FULL"}:
            warnings.append(f"Unknown join_type {jt} for {p}->{t}; defaulted to INNER")
            jt = "INNER"
        join_lines.append(f"{jt} JOIN {t} ON {p}.{e.a_col} = {t}.{e.b_col}")

    from_sql = "FROM " + base + "\n"
    if join_lines:
        from_sql += "\n".join(join_lines) + "\n"
    return from_sql, warnings
