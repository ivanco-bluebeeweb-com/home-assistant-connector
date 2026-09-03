"""Chat actions for Home Assistant inventory, control and diagnostics."""
from __future__ import annotations

import json
import uuid
from collections import Counter
from datetime import datetime, timezone
from typing import Any

from imperal_sdk import ActionResult

from app import chat
import home_assistant_client as ha
from schemas import (
    AutomationToggleParams, CalendarEventsParams, ConnectionIdParams,
    ConnectHomeAssistantParams, DataGapsParams, EntityParams, HealthReportParams,
    HistoryParams, ListParams, LogbookParams, NoParams, ServiceCallParams,
    SetStateParams, StatisticsParams, TodoCreateParams, TodoItemsParams,
    HomeAssistantAudit, HomeAssistantCalendarEvents, HomeAssistantConfig,
    HomeAssistantConnection, HomeAssistantConnections, HomeAssistantDataGapReport,
    HomeAssistantEntity, HomeAssistantEntityList, HomeAssistantHealthReport,
    HomeAssistantHistory, HomeAssistantServices, HomeAssistantServiceResult,
    HomeAssistantStatistics, HomeAssistantTodoItems,
)

_SECRET = "home_assistant_connections"


async def _load_connections(ctx) -> list[dict[str, Any]]:
    raw = await ctx.secrets.get(_SECRET)
    if not raw:
        return []
    try:
        value = json.loads(raw)
        return value if isinstance(value, list) else []
    except (TypeError, ValueError):
        return []


async def _save_connections(ctx, connections: list[dict[str, Any]]) -> None:
    await ctx.secrets.set(_SECRET, json.dumps(connections))


async def _require(ctx, connection_id: str) -> tuple[dict[str, Any] | None, ActionResult | None]:
    connections = await _load_connections(ctx)
    item = next((row for row in connections if row.get("id") == connection_id), None) if connection_id else (connections[0] if connections else None)
    if item is None:
        return None, ActionResult.error("No Home Assistant instance is connected. Use connect_home_assistant first.", code="HOME_ASSISTANT_CONNECTION_MISSING")
    return item, None


def _safe_connection(item: dict[str, Any]) -> dict[str, Any]:
    return {"id": item.get("id"), "label": item.get("label") or "Home Assistant", "base_url": item.get("base_url"), "connected": True}


def _states(payload: Any, domain: str = "", limit: int = 100) -> list[dict[str, Any]]:
    rows = payload if isinstance(payload, list) else []
    if domain:
        rows = [row for row in rows if str(row.get("entity_id", "")).startswith(f"{domain}.")]
    return rows[:limit]


def _entity_summary(row: dict[str, Any]) -> dict[str, Any]:
    attributes = row.get("attributes") if isinstance(row.get("attributes"), dict) else {}
    return {
        "entity_id": row.get("entity_id"), "state": row.get("state"),
        "friendly_name": attributes.get("friendly_name", row.get("entity_id")),
        "device_class": attributes.get("device_class", ""),
        "unit_of_measurement": attributes.get("unit_of_measurement", ""),
        "last_changed": row.get("last_changed", ""), "last_updated": row.get("last_updated", ""),
        "attributes": attributes,
    }


@chat.function("connect_home_assistant", "Connect a user-owned Home Assistant instance with a long-lived access token after verifying its API.", action_type="write", chain_callable=True, event="home-assistant-connector.connected", effects=["home_assistant.provider.connected"], data_model=HomeAssistantConnection)
async def connect_home_assistant(ctx, params: ConnectHomeAssistantParams) -> ActionResult:
    """Execute connect home assistant safely."""
    try:
        base_url = ha.normalize_base_url(params.base_url, params.allow_private_http)
    except ha.HomeAssistantAPIError as exc:
        return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_URL_INVALID")
    connection = {"id": str(uuid.uuid4()), "label": params.label.strip(), "base_url": base_url, "access_token": params.access_token}
    try:
        config = await ha.get(connection, "config")
    except ha.HomeAssistantAPIError as exc:
        return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_CONNECTION_REJECTED")
    connection["instance_name"] = str(config.get("location_name") or config.get("name") or "Home Assistant") if isinstance(config, dict) else "Home Assistant"
    connections = await _load_connections(ctx)
    connections.append(connection)
    await _save_connections(ctx, connections)
    return ActionResult.success(_safe_connection(connection), "Home Assistant instance connected.", refresh_panels=["home_assistant_sidebar", "home_assistant_home", "home_assistant_settings"])


@chat.function("disconnect_home_assistant", "Disconnect a Home Assistant instance: deletes only Imperal's stored token and changes nothing in Home Assistant.", action_type="write", chain_callable=True, event="home-assistant-connector.disconnected", effects=["home_assistant.provider.disconnected"], data_model=HomeAssistantConnection)
async def disconnect_home_assistant(ctx, params: ConnectionIdParams) -> ActionResult:
    """Execute disconnect home assistant safely."""
    connections = await _load_connections(ctx)
    remaining = [row for row in connections if row.get("id") != params.connection_id]
    if len(remaining) == len(connections):
        return ActionResult.error("Home Assistant connection was not found.", code="HOME_ASSISTANT_CONNECTION_NOT_FOUND")
    await _save_connections(ctx, remaining)
    return ActionResult.success({"id": params.connection_id, "connected": False}, "Home Assistant instance disconnected.", refresh_panels=["home_assistant_sidebar", "home_assistant_home", "home_assistant_settings"])


@chat.function("list_connections", "List connected Home Assistant instances without exposing access tokens.", action_type="read", chain_callable=True, event="home-assistant-connector.connections.listed", data_model=HomeAssistantConnections)
async def list_connections(ctx, params: NoParams) -> ActionResult:
    """Execute list connections safely."""
    rows = [_safe_connection(row) for row in await _load_connections(ctx)]
    return ActionResult.success({"connections": rows, "count": len(rows)}, f"{len(rows)} Home Assistant connection(s).")


@chat.function("get_home_assistant_config", "Read the connected Home Assistant instance configuration and version metadata.", action_type="read", chain_callable=True, event="home-assistant-connector.config.loaded", data_model=HomeAssistantConfig)
async def get_home_assistant_config(ctx, params: ConnectionIdParams) -> ActionResult:
    """Execute get home assistant config safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, "config")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success(payload, "Home Assistant configuration loaded.")


@chat.function("list_entities", "List Home Assistant entities, optionally limited to a domain such as light, sensor, climate or automation.", action_type="read", chain_callable=True, event="home-assistant-connector.entities.listed", data_model=HomeAssistantEntityList)
async def list_entities(ctx, params: ListParams) -> ActionResult:
    """Execute list entities safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, "states")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    entities = [_entity_summary(row) for row in _states(payload, params.domain, params.limit)]
    return ActionResult.success({"entities": entities, "count": len(entities), "domain": params.domain}, f"Loaded {len(entities)} entity state(s).")


@chat.function("get_entity", "Read the current state and attributes of one explicit Home Assistant entity.", action_type="read", chain_callable=True, event="home-assistant-connector.entity.loaded", data_model=HomeAssistantEntity)
async def get_entity(ctx, params: EntityParams) -> ActionResult:
    """Execute get entity safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, f"states/{params.entity_id}")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success(_entity_summary(payload if isinstance(payload, dict) else {}), "Entity state loaded.")


@chat.function("set_entity_state", "Set the state of one explicit Home Assistant entity. Prefer call_home_assistant_service for real device control.", action_type="write", chain_callable=True, event="home-assistant-connector.entity.state_set", effects=["home_assistant.entity.state_changed"], data_model=HomeAssistantEntity)
async def set_entity_state(ctx, params: SetStateParams) -> ActionResult:
    """Execute set entity state safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    body = {"state": params.state, "attributes": params.attributes}
    try: payload = await ha.post(connection, f"states/{params.entity_id}", body)
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success(_entity_summary(payload if isinstance(payload, dict) else {}), "Entity state set.")


@chat.function("list_home_assistant_services", "List available Home Assistant services, optionally for one domain.", action_type="read", chain_callable=True, event="home-assistant-connector.services.listed", data_model=HomeAssistantServices)
async def list_home_assistant_services(ctx, params: ListParams) -> ActionResult:
    """Execute list home assistant services safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, "services")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    services = [row for row in (payload if isinstance(payload, list) else []) if not params.domain or str(row.get("domain")) == params.domain]
    return ActionResult.success({"services": services[:params.limit], "count": len(services[:params.limit])}, "Available Home Assistant services loaded.")


@chat.function("call_home_assistant_service", "Call one explicit Home Assistant domain.service with structured service data. This can cause physical changes, so entity targets must be explicit in service_data.", action_type="write", chain_callable=True, event="home-assistant-connector.service.called", effects=["home_assistant.service.called"], data_model=HomeAssistantServiceResult)
async def call_home_assistant_service(ctx, params: ServiceCallParams) -> ActionResult:
    """Execute call home assistant service safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.post(connection, f"services/{params.domain}/{params.service}", params.service_data, params={"return_response": "true"} if params.return_response else None)
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success({"domain": params.domain, "service": params.service, "result": payload}, f"Called {params.domain}.{params.service}.")


@chat.function("list_automations", "List Home Assistant automations and their enabled state.", action_type="read", chain_callable=True, event="home-assistant-connector.automations.listed", data_model=HomeAssistantEntityList)
async def list_automations(ctx, params: ListParams) -> ActionResult:
    """Execute list automations safely."""
    return await list_entities(ctx, ListParams(connection_id=params.connection_id, limit=params.limit, domain="automation"))


@chat.function("set_automation_enabled", "Enable or disable one explicit Home Assistant automation entity.", action_type="write", chain_callable=True, event="home-assistant-connector.automation.toggled", effects=["home_assistant.automation.toggled"], data_model=HomeAssistantServiceResult)
async def set_automation_enabled(ctx, params: AutomationToggleParams) -> ActionResult:
    """Execute set automation enabled safely."""
    if not params.entity_id.startswith("automation."):
        return ActionResult.error("entity_id must be an automation entity.", code="HOME_ASSISTANT_ENTITY_TYPE_INVALID")
    service = "turn_on" if params.enabled else "turn_off"
    return await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="automation", service=service, service_data={"entity_id": params.entity_id}))


@chat.function("trigger_automation", "Trigger one explicit Home Assistant automation immediately, optionally bypassing its enabled condition.", action_type="write", chain_callable=True, event="home-assistant-connector.automation.triggered", effects=["home_assistant.automation.triggered"], data_model=HomeAssistantServiceResult)
async def trigger_automation(ctx, params: EntityParams) -> ActionResult:
    """Execute trigger automation safely."""
    if not params.entity_id.startswith("automation."):
        return ActionResult.error("entity_id must be an automation entity.", code="HOME_ASSISTANT_ENTITY_TYPE_INVALID")
    return await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="automation", service="trigger", service_data={"entity_id": params.entity_id}))


@chat.function("list_scenes", "List available Home Assistant scenes.", action_type="read", chain_callable=True, event="home-assistant-connector.scenes.listed", data_model=HomeAssistantEntityList)
async def list_scenes(ctx, params: ListParams) -> ActionResult:
    """Execute list scenes safely."""
    return await list_entities(ctx, ListParams(connection_id=params.connection_id, limit=params.limit, domain="scene"))


@chat.function("activate_scene", "Activate one explicit Home Assistant scene.", action_type="write", chain_callable=True, event="home-assistant-connector.scene.activated", effects=["home_assistant.scene.activated"], data_model=HomeAssistantServiceResult)
async def activate_scene(ctx, params: EntityParams) -> ActionResult:
    """Execute activate scene safely."""
    if not params.entity_id.startswith("scene."):
        return ActionResult.error("entity_id must be a scene entity.", code="HOME_ASSISTANT_ENTITY_TYPE_INVALID")
    return await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="scene", service="turn_on", service_data={"entity_id": params.entity_id}))


@chat.function("list_scripts", "List Home Assistant scripts and their current state.", action_type="read", chain_callable=True, event="home-assistant-connector.scripts.listed", data_model=HomeAssistantEntityList)
async def list_scripts(ctx, params: ListParams) -> ActionResult:
    """Execute list scripts safely."""
    return await list_entities(ctx, ListParams(connection_id=params.connection_id, limit=params.limit, domain="script"))


@chat.function("run_script", "Run one explicit Home Assistant script.", action_type="write", chain_callable=True, event="home-assistant-connector.script.run", effects=["home_assistant.script.run"], data_model=HomeAssistantServiceResult)
async def run_script(ctx, params: EntityParams) -> ActionResult:
    """Execute run script safely."""
    if not params.entity_id.startswith("script."):
        return ActionResult.error("entity_id must be a script entity.", code="HOME_ASSISTANT_ENTITY_TYPE_INVALID")
    return await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="script", service="turn_on", service_data={"entity_id": params.entity_id}))


@chat.function("get_entity_history", "Read bounded state history for one Home Assistant entity over an explicit ISO 8601 range.", action_type="read", chain_callable=True, event="home-assistant-connector.history.loaded", data_model=HomeAssistantHistory)
async def get_entity_history(ctx, params: HistoryParams) -> ActionResult:
    """Execute get entity history safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    query = {"filter_entity_id": params.entity_id, "minimal_response": str(params.minimal_response).lower(), "no_attributes": str(params.no_attributes).lower()}
    if params.end_time: query["end_time"] = params.end_time
    try: payload = await ha.get(connection, f"history/period/{params.start_time}", query)
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success({"entity_id": params.entity_id, "history": payload}, "Entity history loaded.")


@chat.function("get_logbook", "Read Home Assistant logbook events for an explicit ISO 8601 range and optional entity.", action_type="read", chain_callable=True, event="home-assistant-connector.logbook.loaded", data_model=HomeAssistantHistory)
async def get_logbook(ctx, params: LogbookParams) -> ActionResult:
    """Execute get logbook safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    query = {"end_time": params.end_time} if params.end_time else {}
    if params.entity_id: query["entity"] = params.entity_id
    try: payload = await ha.get(connection, f"logbook/{params.start_time}", query)
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success({"events": payload if isinstance(payload, list) else []}, "Logbook loaded.")


@chat.function("get_statistics", "Read Home Assistant long-term statistics for explicitly selected statistic IDs and time range.", action_type="read", chain_callable=True, event="home-assistant-connector.statistics.loaded", data_model=HomeAssistantStatistics)
async def get_statistics(ctx, params: StatisticsParams) -> ActionResult:
    """Execute get statistics safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    query = {"start_time": params.start_time, "end_time": params.end_time, "statistic_ids": ",".join(params.statistic_ids), "period": params.period}
    try: payload = await ha.get(connection, "statistics/during-period", query)
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success({"statistics": payload, "statistic_ids": params.statistic_ids}, "Statistics loaded.")


@chat.function("list_calendar_events", "List events from one explicit Home Assistant calendar entity over an ISO 8601 range.", action_type="read", chain_callable=True, event="home-assistant-connector.calendar.events_listed", data_model=HomeAssistantCalendarEvents)
async def list_calendar_events(ctx, params: CalendarEventsParams) -> ActionResult:
    """Execute list calendar events safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, f"calendars/{params.entity_id}", {"start": params.start_time, "end": params.end_time})
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    return ActionResult.success({"events": payload if isinstance(payload, list) else []}, "Calendar events loaded.")


@chat.function("list_todo_items", "List to-do items from one explicit Home Assistant todo entity.", action_type="read", chain_callable=True, event="home-assistant-connector.todo.items_listed", data_model=HomeAssistantTodoItems)
async def list_todo_items(ctx, params: TodoItemsParams) -> ActionResult:
    """Execute list todo items safely."""
    service = await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="todo", service="get_items", service_data={"entity_id": params.entity_id, "status": params.status}, return_response=True))
    return service


@chat.function("create_todo_item", "Create a to-do item in one explicit Home Assistant todo entity.", action_type="write", chain_callable=True, event="home-assistant-connector.todo.item_created", effects=["home_assistant.todo.item_created"], data_model=HomeAssistantServiceResult)
async def create_todo_item(ctx, params: TodoCreateParams) -> ActionResult:
    """Execute create todo item safely."""
    data: dict[str, Any] = {"entity_id": params.entity_id, "item": params.summary}
    if params.description: data["description"] = params.description
    if params.due: data["due_datetime"] = params.due
    return await call_home_assistant_service(ctx, ServiceCallParams(connection_id=params.connection_id, domain="todo", service="add_item", service_data=data))


@chat.function("get_smart_home_health_report", "Build a read-only smart-home health report for unavailable entities, low batteries, unknown states and domain distribution.", action_type="read", chain_callable=True, event="home-assistant-connector.health_report.loaded", data_model=HomeAssistantHealthReport)
async def get_smart_home_health_report(ctx, params: HealthReportParams) -> ActionResult:
    """Execute get smart home health report safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, "states")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    rows = _states(payload, limit=500)
    unavailable = [row.get("entity_id") for row in rows if row.get("state") in {"unavailable", "unknown"}]
    batteries = []
    for row in rows:
        attributes = row.get("attributes") if isinstance(row.get("attributes"), dict) else {}
        value = attributes.get("battery_level", attributes.get("battery"))
        try:
            if value is not None and float(value) <= params.battery_low_percent:
                batteries.append({"entity_id": row.get("entity_id"), "battery_percent": value})
        except (TypeError, ValueError):
            pass
    domains = Counter(str(row.get("entity_id", "")).split(".", 1)[0] for row in rows if "." in str(row.get("entity_id", "")))
    return ActionResult.success({"entity_count": len(rows), "unavailable_or_unknown": unavailable[:100], "low_batteries": batteries[:100], "domains": dict(domains.most_common()), "generated_at": datetime.now(timezone.utc).isoformat()}, "Smart-home health report generated.")


@chat.function("find_entity_data_gaps", "Find entity records missing explicitly selected non-sensitive metadata fields.", action_type="read", chain_callable=True, event="home-assistant-connector.data_gaps.loaded", data_model=HomeAssistantDataGapReport)
async def find_entity_data_gaps(ctx, params: DataGapsParams) -> ActionResult:
    """Execute find entity data gaps safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    try: payload = await ha.get(connection, "states")
    except ha.HomeAssistantAPIError as exc: return ActionResult.error(str(exc), retryable=getattr(exc, "retryable", False), code="HOME_ASSISTANT_API_ERROR")
    gaps = []
    for row in _states(payload, limit=500):
        attributes = row.get("attributes") if isinstance(row.get("attributes"), dict) else {}
        missing = [field for field in params.fields_to_check if not attributes.get(field)]
        if missing: gaps.append({"entity_id": row.get("entity_id"), "missing_fields": missing})
    return ActionResult.success({"gaps": gaps[:200], "count": len(gaps)}, "Entity data-gap report generated.")


@chat.function("audit_home_assistant_connection", "Run a read-only Home Assistant connection audit covering configuration, states and service availability.", action_type="read", chain_callable=True, event="home-assistant-connector.audit.completed", data_model=HomeAssistantAudit)
async def audit_home_assistant_connection(ctx, params: ConnectionIdParams) -> ActionResult:
    """Execute audit home assistant connection safely."""
    connection, error = await _require(ctx, params.connection_id)
    if error: return error
    results: dict[str, Any] = {"connection": _safe_connection(connection), "checks": {}}
    for name, path in (("config", "config"), ("states", "states"), ("services", "services")):
        try:
            data = await ha.get(connection, path)
            results["checks"][name] = {"ok": True, "count": len(data) if isinstance(data, list) else None}
        except ha.HomeAssistantAPIError as exc:
            results["checks"][name] = {"ok": False, "error": str(exc)}
    results["ok"] = all(check["ok"] for check in results["checks"].values())
    return ActionResult.success(results, "Home Assistant connection audit completed.")
