"""Small client for the openFDA food enforcement (recall) endpoint. Standard library only."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

BASE_URL = "https://api.fda.gov/food/enforcement.json"
TIMEOUT_SECONDS = 20
MAX_LIMIT = 50
CLASSES = {"Class I", "Class II", "Class III"}
STATUSES = {"Ongoing", "Completed", "Terminated", "Pending"}
TEXT_FIELDS = ("product_description", "reason_for_recall", "recalling_firm")


class OpenFDAError(Exception):
    pass


def _clean_term(text: str) -> str:
    # Keep letters, digits, spaces, dashes and apostrophes; openFDA query syntax uses the rest.
    text = re.sub(r"[^\w\s\-']", " ", str(text or ""), flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()[:100]


def build_search(query: str = "", classification: str = "", status: str = "", firm: str = "") -> str:
    parts: list[str] = []
    term = _clean_term(query)
    if term:
        parts.append("(" + "+".join(f'{field}:"{term}"' for field in TEXT_FIELDS) + ")")
    firm_term = _clean_term(firm)
    if firm_term:
        parts.append(f'recalling_firm:"{firm_term}"')
    if classification in CLASSES:
        parts.append(f'classification:"{classification}"')
    if status in STATUSES:
        parts.append(f'status:"{status}"')
    return "+AND+".join(parts)


def fetch(search: str, limit: int = 10, api_key: str = "") -> dict[str, Any]:
    limit = max(1, min(int(limit or 10), MAX_LIMIT))
    query = f"limit={limit}&sort=report_date:desc"
    if search:
        # openFDA wants + and : unescaped inside search; quote the rest.
        query = "search=" + urllib.parse.quote(search, safe='+:"()') + "&" + query
    if api_key:
        query += "&api_key=" + urllib.parse.quote(api_key)
    request = urllib.request.Request(BASE_URL + "?" + query, headers={"User-Agent": "dify-fda-food-recalls/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {"meta": {"results": {"total": 0}}, "results": []}
        if exc.code == 429:
            raise OpenFDAError("openFDA rate limit reached. Try again later or add a free openFDA API key.") from None
        raise OpenFDAError(f"openFDA returned HTTP {exc.code}.") from None
    except (urllib.error.URLError, TimeoutError) as exc:
        raise OpenFDAError(f"Could not reach openFDA: {getattr(exc, 'reason', exc)}") from None


def _date(value: str) -> str:
    value = str(value or "")
    return f"{value[:4]}-{value[4:6]}-{value[6:8]}" if len(value) == 8 and value.isdigit() else value


def simplify(record: dict[str, Any]) -> dict[str, Any]:
    return {
        "recall_number": record.get("recall_number", ""),
        "report_date": _date(record.get("report_date", "")),
        "recall_initiation_date": _date(record.get("recall_initiation_date", "")),
        "classification": record.get("classification", ""),
        "status": record.get("status", ""),
        "recalling_firm": record.get("recalling_firm", ""),
        "product_description": record.get("product_description", ""),
        "reason_for_recall": record.get("reason_for_recall", ""),
        "code_info": record.get("code_info", ""),
        "distribution_pattern": record.get("distribution_pattern", ""),
        "voluntary_mandated": record.get("voluntary_mandated", ""),
        "city": record.get("city", ""),
        "state": record.get("state", ""),
    }


def search_recalls(query: str = "", classification: str = "", status: str = "", firm: str = "",
                   limit: int = 10, api_key: str = "") -> dict[str, Any]:
    data = fetch(build_search(query, classification, status, firm), limit, api_key)
    results = [simplify(r) for r in data.get("results") or []]
    total = ((data.get("meta") or {}).get("results") or {}).get("total", len(results))
    return {"total": total, "returned": len(results), "results": results}


def get_recall(recall_number: str, api_key: str = "") -> dict[str, Any] | None:
    number = re.sub(r"[^A-Za-z0-9\-]", "", str(recall_number or ""))[:30]
    if not number:
        return None
    data = fetch(f'recall_number:"{number}"', 1, api_key)
    results = data.get("results") or []
    return simplify(results[0]) if results else None


def to_text(item: dict[str, Any]) -> str:
    lines = [
        f"{item['recall_number']} | {item['classification']} | {item['status']} | reported {item['report_date']}",
        f"Firm: {item['recalling_firm']} ({item['city']}, {item['state']})",
        f"Product: {item['product_description'][:400]}",
        f"Reason: {item['reason_for_recall'][:400]}",
    ]
    if item.get("code_info"):
        lines.append(f"Codes/lots: {item['code_info'][:300]}")
    return "\n".join(lines)
