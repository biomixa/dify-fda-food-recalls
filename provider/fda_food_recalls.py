from __future__ import annotations

from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.openfda_client import OpenFDAError, fetch


class FdaFoodRecallsProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        api_key = str(credentials.get("api_key") or "").strip()
        try:
            fetch("", 1, api_key)
        except OpenFDAError as exc:
            raise ToolProviderCredentialValidationError(f"Could not reach openFDA with these settings: {exc}") from None
