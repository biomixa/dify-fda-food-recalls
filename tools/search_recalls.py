from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.openfda_client import OpenFDAError, search_recalls, to_text


class SearchRecallsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key") or "").strip()
        try:
            data = search_recalls(
                query=str(tool_parameters.get("query") or ""),
                firm=str(tool_parameters.get("firm") or ""),
                classification=str(tool_parameters.get("classification") or ""),
                status=str(tool_parameters.get("status") or ""),
                limit=int(tool_parameters.get("limit") or 10),
                api_key=api_key,
            )
        except OpenFDAError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return

        yield self.create_json_message(data)
        if not data["results"]:
            yield self.create_text_message("No FDA recall records match this search.")
            return
        header = f"{data['total']} matching FDA recall records, showing the newest {data['returned']}:"
        body = "\n\n".join(to_text(item) for item in data["results"])
        note = "\n\nSource: openFDA food enforcement data. Compare lot codes before acting; this is not medical advice."
        yield self.create_text_message(header + "\n\n" + body + note)
