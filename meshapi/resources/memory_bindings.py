"""/v1/memories/bindings and /v1/memories/{slug_or_id}/copy-to-org endpoints."""

from __future__ import annotations

from typing import Any, Dict, Optional
from urllib.parse import quote

from .._conversations_types import (
    MemoryBinding,
    MemoryBindingDeleted,
    MemoryBindingList,
    MemoryBindingPreview,
    MemoryCopyResult,
)


def _seg(value: str) -> str:
    return quote(str(value), safe="")


def _clean(values: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in values.items() if v is not None}


class MemoryBindingsResource:
    """Bind memories to an org, team, project or key."""

    def __init__(self, http: Any) -> None:
        self._http = http

    def create(self, *, memory_id: str, scope_type: str, scope_id: Optional[str] = None, **extra: Any) -> MemoryBinding:
        """Create a binding (`POST /v1/memories/bindings`)."""
        body = _clean({"memory_id": memory_id, "scope_type": scope_type, "scope_id": scope_id, **extra})
        return MemoryBinding.model_validate(self._http.request("POST", "/v1/memories/bindings", json=body))

    def list(self, **filters: Any) -> MemoryBindingList:
        """List bindings (`GET /v1/memories/bindings`)."""
        return MemoryBindingList.model_validate(
            self._http.request("GET", "/v1/memories/bindings", params=_clean(filters))
        )

    def delete(self, binding_id: str) -> MemoryBindingDeleted:
        """Remove a binding (`DELETE /v1/memories/bindings/{binding_id}`)."""
        return MemoryBindingDeleted.model_validate(
            self._http.request("DELETE", f"/v1/memories/bindings/{_seg(binding_id)}")
        )

    def preview(self, **body: Any) -> MemoryBindingPreview:
        """Preview which memories apply to a request (`POST /v1/memories/bindings/preview`)."""
        return MemoryBindingPreview.model_validate(
            self._http.request("POST", "/v1/memories/bindings/preview", json=_clean(body))
        )

    def copy_to_org(self, slug_or_id: str, **body: Any) -> MemoryCopyResult:
        """Copy a memory to the organization (`POST /v1/memories/{slug_or_id}/copy-to-org`)."""
        return MemoryCopyResult.model_validate(
            self._http.request("POST", f"/v1/memories/{_seg(slug_or_id)}/copy-to-org", json=_clean(body))
        )


class AsyncMemoryBindingsResource:
    """Async variant of :class:`MemoryBindingsResource`."""

    def __init__(self, http: Any) -> None:
        self._http = http

    async def create(
        self, *, memory_id: str, scope_type: str, scope_id: Optional[str] = None, **extra: Any
    ) -> MemoryBinding:
        """Create a binding (`POST /v1/memories/bindings`)."""
        body = _clean({"memory_id": memory_id, "scope_type": scope_type, "scope_id": scope_id, **extra})
        return MemoryBinding.model_validate(await self._http.request("POST", "/v1/memories/bindings", json=body))

    async def list(self, **filters: Any) -> MemoryBindingList:
        """List bindings (`GET /v1/memories/bindings`)."""
        return MemoryBindingList.model_validate(
            await self._http.request("GET", "/v1/memories/bindings", params=_clean(filters))
        )

    async def delete(self, binding_id: str) -> MemoryBindingDeleted:
        """Remove a binding (`DELETE /v1/memories/bindings/{binding_id}`)."""
        return MemoryBindingDeleted.model_validate(
            await self._http.request("DELETE", f"/v1/memories/bindings/{_seg(binding_id)}")
        )

    async def preview(self, **body: Any) -> MemoryBindingPreview:
        """Preview which memories apply to a request (`POST /v1/memories/bindings/preview`)."""
        return MemoryBindingPreview.model_validate(
            await self._http.request("POST", "/v1/memories/bindings/preview", json=_clean(body))
        )

    async def copy_to_org(self, slug_or_id: str, **body: Any) -> MemoryCopyResult:
        """Copy a memory to the organization (`POST /v1/memories/{slug_or_id}/copy-to-org`)."""
        return MemoryCopyResult.model_validate(
            await self._http.request("POST", f"/v1/memories/{_seg(slug_or_id)}/copy-to-org", json=_clean(body))
        )
