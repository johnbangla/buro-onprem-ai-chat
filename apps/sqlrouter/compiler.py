from django.conf import settings
from .join_expander import build_join_clauses

def _oracle_time_token_to_sql(val: str) -> str:
    if val == "LAST_6_MONTHS":
        return "ADD_MONTHS(TRUNC(SYSDATE), -6)"
    if val == "LAST_12_MONTHS":
        return "ADD_MONTHS(TRUNC(SYSDATE), -12)"
    if val == "TODAY":
        return "TRUNC(SYSDATE)"
    if val == "YESTERDAY":
        return "TRUNC(SYSDATE) - 1"
    return f"'{str(val).replace("'", "''")}'"

def compile_oracle_sql(plan: dict) -> str:
    tables = plan["tables"]
    select_items = []

    for s in plan.get("select", []):
        col = s["col"]
        agg = s.get("agg", "NONE")
        alias = s.get("as") or col.split(".")[-1].lower()
        if agg == "NONE":
            select_items.append(f"{col} AS {alias}")
        else:
            select_items.append(f"{agg}({col}) AS {alias}")

    if not select_items:
        select_items = [tables[0] + ".*"]

    inner = "SELECT " + ", ".join(select_items) + "\n"
    from_sql, _warnings = build_join_clauses(tables=tables, base_table=tables[0])
    inner += from_sql

    filters = plan.get("filters", [])
    if filters:
        where = []
        for f in filters:
            col = f["col"]
            op = f["op"]
            val = f["val"]
            if isinstance(val, str) and val.isupper():
                rhs = _oracle_time_token_to_sql(val)
            else:
                rhs = _oracle_time_token_to_sql(val)
            where.append(f"{col} {op} {rhs}")
        inner += "WHERE " + " AND ".join(where) + "\n"

    gb = plan.get("group_by", [])
    if gb:
        inner += "GROUP BY " + ", ".join(gb) + "\n"

    ob = plan.get("order_by", [])
    if ob:
        order = [f"{x['col']} {x.get('dir','ASC')}" for x in ob]
        inner += "ORDER BY " + ", ".join(order) + "\n"

    limit = int(plan.get("limit", settings.DEFAULT_SQL_ROW_LIMIT))
    sql = f"SELECT * FROM (\n{inner}) WHERE ROWNUM <= {limit}"
    return sql
