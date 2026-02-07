from django.conf import settings
from apps.sqlrouter.models import Table, Column

ALLOWED_OPS = {"=", "!=", ">", ">=", "<", "<=", "LIKE", "IN", "BETWEEN"}
ALLOWED_AGG = {"SUM", "COUNT", "AVG", "MIN", "MAX", "NONE"}

def validate_plan(plan: dict, user) -> tuple[bool, str]:
    if "error" in plan:
        return False, plan.get("error", "invalid_plan")

    domain = plan.get("domain", "dw")
    if not user.can_query_domain(domain):
        return False, f"access_denied_domain:{domain}"

    limit = int(plan.get("limit", settings.DEFAULT_SQL_ROW_LIMIT))
    if limit > settings.DEFAULT_SQL_ROW_LIMIT:
        plan["limit"] = settings.DEFAULT_SQL_ROW_LIMIT
    if limit <= 0:
        plan["limit"] = settings.DEFAULT_SQL_ROW_LIMIT

    tables = plan.get("tables") or []
    if not tables:
        return False, "no_tables_in_plan"

    db_tables = {t.name for t in Table.objects.filter(name__in=tables)}
    if set(tables) != db_tables:
        return False, "unknown_table_in_plan"

    for s in plan.get("select", []):
        col = s.get("col", "")
        agg = s.get("agg", "NONE")
        if agg not in ALLOWED_AGG:
            return False, "bad_agg"
        if not _col_allowed(col, user):
            return False, "column_not_allowed"

    for f in plan.get("filters", []):
        if f.get("op") not in ALLOWED_OPS:
            return False, "bad_filter_op"
        if not _col_allowed(f.get("col", ""), user):
            return False, "filter_column_not_allowed"

    for c in plan.get("group_by", []):
        if not _col_allowed(c, user):
            return False, "groupby_column_not_allowed"

    return True, "ok"

def _col_allowed(full_col: str, user) -> bool:
    parts = full_col.split(".")
    if len(parts) < 3:
        return False
    table_name = ".".join(parts[:2])
    col_name = parts[2]

    try:
        c = Column.objects.select_related("table").get(table__name=table_name, name=col_name)
    except Column.DoesNotExist:
        return False

    if c.is_sensitive and not (user.is_superuser or user.department == "HR"):
        return False
    return True
