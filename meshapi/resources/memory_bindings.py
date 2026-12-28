"""/v1/memories/bindings and /v1/memories/{slug_or_id}/copy-to-org."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from .._types_conversations import (
    MemoryBinding,
    MemoryBindingList,
    MemoryBindingPreview,
    MemoryCopyResult,
)


def _seg(value: str) -> str:
    if not value:
        raise ValueError("path parameter must be a non-empty string")
    return quote(str(value), safe="")


class MemoryBindingsResource:
    """Bind memories to an org, team, project or API key."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def list(self, **params: Any) -> MemoryBindingList:
        """List bindings (``GET /v1/memories/bindings``)."""
        clean = {k: v for k, v in params.items() if v is not None}
        data = self._http.request("GET", "/v1/memories/bindings", params=clean)
        return MemoryBindingList.model_validate(data)

    def create(self, **body: Any) -> MemoryBinding:
        """Create a binding (``POST /v1/memories/bindings``)."""
        data = self._http.request("POST", "/v1/memories/bindings", json=body)
        return MemoryBinding.model_validate(data)

    def preview(self, **body: Any) -> MemoryBindingPreview:
        """Preview which memories apply (``POST /v1/memories/bindings/preview``)."""
        data = self._http.request("POST", "/v1/memories/bindings/preview", json=body)
        return MemoryBindingPreview.model_validate(data or {})

    def delete(self, binding_id: str) -> Any:
        """Remove a binding (``DELETE /v1/memories/bindings/{binding_id}``)."""
        return self._http.request(
            "DELETE", f"/v1/memories/bindings/{_seg(binding_id)}"
        )

    def copy_to_org(self, slug_or_id: str, **body: Any) -> MemoryCopyResult:
        """Copy a memory to the organization
        (``POST /v1/memories/{slug_or_id}/copy-to-org``)."""
        data = self._http.request(
            "POST", f"/v1/memories/{_seg(slug_or_id)}/copy-to-org", json=body
        )
        return MemoryCopyResult.model_validate(data or {})


class AsyncMemoryBindingsResource:
    """Async variant of :class:`MemoryBindingsResource`."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def list(self, **params: Any) -> MemoryBindingList:
        clean = {k: v for k, v in params.items() if v is not None}
        data = await self._http.request("GET", "/v1/memories/bindings", params=clean)
        return MemoryBindingList.model_validate(data)

    async def create(self, **body: Any) -> MemoryBinding:
        data = await self._http.request("POST", "/v1/memories/bindings", json=body)
        return MemoryBinding.model_validate(data)

    async def preview(self, **body: Any) -> MemoryBindingPreview:
        data = await self._http.request(
            "POST", "/v1/memories/bindings/preview", json=body
        )
        return MemoryBindingPreview.model_validate(data or {})

    async def delete(self, binding_id: str) -> Any:
        return await self._http.request(
            "DELETE", f"/v1/memories/bindings/{_seg(binding_id)}"
        )

    async def copy_to_org(self, slug_or_id: str, **body: Any) -> MemoryCopyResult:
        data = await self._http.request(
            "POST", f"/v1/memories/{_seg(slug_or_id)}/copy-to-org", json=body
        )
        return MemoryCopyResult.model_validate(data or {})


__all__ = ["MemoryBindingsResource", "AsyncMemoryBindingsResource"]
