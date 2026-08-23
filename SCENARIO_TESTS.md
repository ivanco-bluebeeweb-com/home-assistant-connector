# Home Assistant Connector — Scenario Tests

## Offline boundary suite — passed

1. **Secure URL acceptance** — HTTPS instance URLs normalize correctly.
2. **Private-network HTTP gate** — HTTP is rejected by default; explicit opt-in accepts only localhost or literal private IP addresses.
3. **Unsafe request prevention** — invalid schemes, embedded credentials, query-bearing base URLs, traversal paths and absolute URL paths are rejected before network access.
4. **Secret handling** — an access token is required for requests and is never included in non-authorization output.
5. **Provider error normalization** — a Home Assistant HTTP failure becomes a bounded safe connector error.

## Release posture

The connector intentionally verifies a real instance only during a user-initiated `connect_home_assistant` call. No tenant URL or token is bundled into source, tests or deployment artifacts.
