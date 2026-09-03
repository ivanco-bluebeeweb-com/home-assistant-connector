"""Safe async REST client for a user-owned Home Assistant instance."""
from __future__ import annotations

import ipaddress
from typing import Any
from urllib.parse import urlparse

import httpx


class HomeAssistantAPIError(RuntimeError):
    """Normalized provider error safe to return to an Imperal user."""

    def __init__(self, message: str, retryable: bool = False):
        super().__init__(message)
        self.retryable = retryable


def normalize_base_url(value: str, allow_private_http: bool = False) -> str:
    raw = value.strip().rstrip("/")
    parsed = urlparse(raw)
    if not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise HomeAssistantAPIError("Home Assistant URL must contain only a scheme, host and optional port/path.")
    if parsed.scheme == "https":
        return raw
    if parsed.scheme != "http" or not allow_private_http:
        raise HomeAssistantAPIError("Use HTTPS, or explicitly allow HTTP for a private-network Home Assistant instance.")
    host = parsed.hostname.lower()
    if host == "localhost":
        return raw
    try:
        address = ipaddress.ip_address(host)
    except ValueError as error:
        raise HomeAssistantAPIError("HTTP is allowed only for localhost or a literal private IP address.") from error
    if not (address.is_private or address.is_loopback):
        raise HomeAssistantAPIError("HTTP is allowed only for a private-network or localhost address.")
    return raw


def _headers(connection: dict[str, Any]) -> dict[str, str]:
    token = str(connection.get("access_token") or "")
    if not token:
        raise HomeAssistantAPIError("No Home Assistant token is stored for this connection.")
    return {"Authorization": f"Bearer {token}", "Accept": "application/json", "Content-Type": "application/json"}


def _path(value: str) -> str:
    value = value.strip().lstrip("/")
    if not value or ".." in value or "://" in value or "?" in value or "#" in value:
        raise HomeAssistantAPIError("Invalid Home Assistant API path.")
    return value


async def request(
    connection: dict[str, Any], method: str, path: str, *, params: dict[str, Any] | None = None,
    payload: Any = None, timeout: float = 20.0,
) -> Any:
    url = f"{connection['base_url']}/api/{_path(path)}"
    try:
        async with httpx.AsyncClient(timeout=timeout, follow_redirects=False) as client:
            response = await client.request(method, url, headers=_headers(connection), params=params, json=payload)
    except httpx.HTTPError as error:
        raise HomeAssistantAPIError(f"Could not reach Home Assistant: {error.__class__.__name__}.") from error
    if response.status_code == 429:
        raise HomeAssistantAPIError("Home Assistant's own rate limit was hit. Try again shortly.", retryable=True)
    if response.status_code >= 500:
        detail = response.text.strip()[:500]
        raise HomeAssistantAPIError(f"Home Assistant had a server-side problem (HTTP {response.status_code}){': ' + detail if detail else ''}.", retryable=True)
    if response.status_code >= 400:
        detail = response.text.strip()[:500]
        raise HomeAssistantAPIError(f"Home Assistant returned HTTP {response.status_code}{': ' + detail if detail else ''}")
    if not response.content:
        return {"ok": True}
    try:
        return response.json()
    except ValueError:
        return {"text": response.text[:10000]}


async def get(connection: dict[str, Any], path: str, params: dict[str, Any] | None = None) -> Any:
    return await request(connection, "GET", path, params=params)


async def post(connection: dict[str, Any], path: str, payload: Any = None, params: dict[str, Any] | None = None) -> Any:
    return await request(connection, "POST", path, params=params, payload=payload)


async def delete(connection: dict[str, Any], path: str) -> Any:
    return await request(connection, "DELETE", path)
