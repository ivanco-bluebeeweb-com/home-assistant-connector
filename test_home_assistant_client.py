"""Offline behavioural tests for the Home Assistant API boundary."""
from __future__ import annotations

import asyncio
import unittest

import httpx

import home_assistant_client as ha


class HomeAssistantClientTests(unittest.TestCase):
    def test_https_url_is_normalized(self):
        self.assertEqual(ha.normalize_base_url("https://home.example.com/"), "https://home.example.com")
        self.assertEqual(ha.normalize_base_url("https://home.example.com/ha/"), "https://home.example.com/ha")

    def test_http_needs_explicit_private_network_opt_in(self):
        with self.assertRaises(ha.HomeAssistantAPIError):
            ha.normalize_base_url("http://192.168.1.20")
        self.assertEqual(ha.normalize_base_url("http://192.168.1.20", True), "http://192.168.1.20")
        self.assertEqual(ha.normalize_base_url("http://localhost:8123", True), "http://localhost:8123")
        with self.assertRaises(ha.HomeAssistantAPIError):
            ha.normalize_base_url("http://8.8.8.8", True)
        with self.assertRaises(ha.HomeAssistantAPIError):
            ha.normalize_base_url("http://home.example.com", True)

    def test_rejects_unsafe_urls_and_paths(self):
        for value in ("", "ftp://home.example.com", "https://user:pass@home.example.com", "https://home.example.com/?x=1"):
            with self.assertRaises(ha.HomeAssistantAPIError):
                ha.normalize_base_url(value)
        for path in ("", "../config", "https://127.0.0.1", "states?x=1"):
            with self.assertRaises(ha.HomeAssistantAPIError):
                ha._path(path)

    def test_token_is_required_and_not_returned(self):
        with self.assertRaises(ha.HomeAssistantAPIError):
            ha._headers({})
        headers = ha._headers({"access_token": "secret-token"})
        self.assertEqual(headers["Authorization"], "Bearer secret-token")
        self.assertNotIn("secret-token", str({key: value for key, value in headers.items() if key != "Authorization"}))

    def test_http_error_is_normalized(self):
        class BrokenClient:
            async def __aenter__(self): return self
            async def __aexit__(self, *args): return None
            async def request(self, *args, **kwargs):
                request = httpx.Request("GET", "https://home.example.com/api/config")
                return httpx.Response(401, request=request, text="unauthorized")

        original = ha.httpx.AsyncClient
        ha.httpx.AsyncClient = lambda **kwargs: BrokenClient()
        try:
            with self.assertRaisesRegex(ha.HomeAssistantAPIError, "HTTP 401"):
                asyncio.run(ha.get({"base_url": "https://home.example.com", "access_token": "token"}, "config"))
        finally:
            ha.httpx.AsyncClient = original


if __name__ == "__main__":
    unittest.main()
