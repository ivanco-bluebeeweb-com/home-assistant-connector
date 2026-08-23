"""Home Assistant Connector sidebar and connection help panels."""
from __future__ import annotations

from imperal_sdk import ui

from app import ext
import handlers as h


def _settings_button() -> ui.UINode:
    return ui.Button("App settings", variant="secondary", size="sm", full_width=True,
                     on_click=ui.Call("__panel__home_assistant_settings"))


def _connection_rows(connections: list[dict]) -> ui.UINode:
    if not connections:
        return ui.Text("No Home Assistant instances connected yet.", variant="caption")
    children: list[ui.UINode] = []
    for index, connection in enumerate(connections):
        if index:
            children.append(ui.Divider())
        children.extend([
            ui.Text(connection.get("label") or connection.get("instance_name") or "Home Assistant", variant="body"),
            ui.Text(connection.get("base_url", ""), variant="caption"),
        ])
    return ui.Stack(direction="v", gap=1, align="stretch", children=children)


def _connect_form() -> ui.UINode:
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Button("How do I set this up?", variant="ghost", size="sm", icon="HelpCircle",
                  on_click=ui.Call("__panel__home_assistant_connect_help")),
        ui.Form(action="connect_home_assistant", submit_label="Verify and connect", children=[
            ui.Stack(direction="v", gap=1, align="stretch", children=[
                ui.Text("Home Assistant URL", variant="caption"),
                ui.Input(param_name="base_url", placeholder="https://home.example.com"),
            ]),
            ui.Stack(direction="v", gap=1, align="stretch", children=[
                ui.Text("Long-lived access token", variant="caption"),
                ui.Password(param_name="access_token", placeholder="Paste a Home Assistant long-lived access token"),
            ]),
            ui.Stack(direction="v", gap=1, align="stretch", children=[
                ui.Text("Connection label (optional)", variant="caption"),
                ui.Input(param_name="label", placeholder="e.g. Main home"),
            ]),
            ui.Stack(direction="v", gap=1, align="stretch", children=[
                ui.Text("Private-network HTTP (optional)", variant="caption"),
                ui.Checkbox(param_name="allow_private_http", label="Allow HTTP only for localhost or a private IP"),
            ]),
        ]),
    ])


@ext.panel("home_assistant_sidebar", slot="left", title="Home Assistant", icon="🏠",
           default_width=320, min_width=260, max_width=420)
async def home_assistant_sidebar(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    children: list[ui.UINode] = [ui.Header(text="Home Assistant", level=2, subtitle="Control and improve your smart home")]
    if connections:
        children += [ui.Text("Connected instances", variant="subtitle"), _connection_rows(connections), ui.Divider()]
    children += [_connect_form(), ui.Divider(), _settings_button()]
    return ui.Stack(direction="v", gap=4, align="stretch", children=children)


@ext.panel("home_assistant_connect_help", slot="center", title="How to connect Home Assistant", center_overlay=True)
async def home_assistant_connect_help(ctx, **kwargs) -> ui.UINode:
    return ui.Dialog(
        title="How to connect Home Assistant",
        content=ui.Stack(direction="v", gap=3, children=[
            ui.Alert(title="Use your own instance and token", message="The token is encrypted in Imperal and used only to call the Home Assistant instance you explicitly connect.", type="info"),
            ui.Text("1. In Home Assistant, open your profile and create a long-lived access token."),
            ui.Text("2. Copy the HTTPS address of your Home Assistant instance."),
            ui.Text("3. Paste both values here. The connector verifies the instance configuration before saving anything."),
            ui.Text("4. For a local-only HTTP address, use a literal private IP or localhost and explicitly enable the private-network option."),
            ui.Link(label="Open Home Assistant REST API documentation", href="https://developers.home-assistant.io/docs/api/rest/"),
        ]),
        confirm_label="", cancel_label="Close",
    )


@ext.panel("home_assistant_home", slot="center", title="Home Assistant", center_overlay=True)
async def home_assistant_home(ctx, **kwargs) -> ui.UINode:
    return ui.Empty(message="Connect your Home Assistant instance in the sidebar, then ask me to inspect, control or audit your smart home.", icon="🏠")
