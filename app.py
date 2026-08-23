"""Home Assistant Connector extension declaration and lifecycle hooks."""
from __future__ import annotations

from imperal_sdk import ChatExtension, Extension

ext = Extension(
    "home-assistant-connector",
    version="0.1.0",
    display_name="Home Assistant",
    description=(
        "Connect your own Home Assistant instance to inspect devices, entities, "
        "automations and energy data, run explicit services, and improve smart-home reliability."
    ),
    icon="icon.svg",
    capabilities=["home_assistant:read", "home_assistant:write"],
    actions_explicit=True,
    system=False,
)

chat = ChatExtension(
    ext,
    tool_name="home_assistant",
    description=(
        "Home Assistant operations for a user-owned smart home: entity inventory, "
        "services, scenes, automations, history, calendars, todos and health diagnostics."
    ),
)

ext.secret(
    "home_assistant_connections",
    "Vault-encrypted JSON array of user-owned Home Assistant connections and long-lived access tokens.",
    required=False,
    write_mode="both",
    max_bytes=65536,
    rotation_hint_days=90,
)(lambda: None)


@ext.health_check
async def health_check(ctx):
    raw = await ctx.secrets.get("home_assistant_connections")
    return {"ok": True, "configured": bool(raw)}
