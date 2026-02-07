import requests
from django.conf import settings

def nifi_execute_sql(sql: str) -> dict:
    url = settings.NIFI_BASE_URL.rstrip("/") + settings.NIFI_SQL_ENDPOINT
    payload = {"sql": sql}
    r = requests.post(url, json=payload, timeout=settings.NIFI_TIMEOUT_SEC)
    r.raise_for_status()
    return r.json()
