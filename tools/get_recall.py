from __future__ import annotations

from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.openfda_client import OpenFDAError, get_recall, to_text


class GetRecallTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        api_key = str(self.runtime.credentials.get("api_key") or "").strip()
        try:
            item = get_recall(str(tool_parameters.get("recall_number") or ""), api_key)
        except OpenFDAError as exc:
            yield self.create_text_message(f"Error: {exc}")
            return
        if not item:
            yield self.create_text_message("No FDA food recall record with this number.")
            return
        yield self.create_json_message(item)
        text = to_text(item)
        if item.get("distribution_pattern"):
            text += f"\nDistribution: {item['distribution_pattern'][:400]}"
        yield self.create_text_message(text)
