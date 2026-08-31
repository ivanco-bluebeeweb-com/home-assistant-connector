"""Typed action models for the Home Assistant Connector."""
from __future__ import annotations

from typing import Any, Literal

from imperal_sdk import sdl
from pydantic import BaseModel, Field, field_validator


class HomeAssistantRecord(sdl.Entity):
    """A safe, normalized Home Assistant record returned by an action."""
    id: str = ""
    title: str = ""
    detail: str = ""
    status: str = ""
    data: dict[str, Any] = Field(default_factory=dict)


class HomeAssistantRecordList(sdl.Entity):
    """A bounded collection of safe Home Assistant records."""
    id: str = ""
    title: str = ""
    records: list[HomeAssistantRecord] = Field(default_factory=list)
    count: int = 0
    detail: str = ""


class HomeAssistantReport(sdl.Entity):
    """A normalized read-only smart-home report."""
    id: str = ""
    title: str = ""
    healthy: bool = False
    detail: str = ""
    findings: list[HomeAssistantRecord] = Field(default_factory=list)
    data: dict[str, Any] = Field(default_factory=dict)


class HomeAssistantConnection(sdl.Entity):
    """A connection reference without its access token."""
    id: str = ""
    title: str = ""
    connected: bool = False
    base_url: str = ""
    detail: str = ""


class HomeAssistantServiceResult(sdl.Entity):
    """The non-secret result envelope from an explicit Home Assistant service call."""
    id: str = ""
    title: str = ""
    detail: str = ""
    data: dict[str, Any] = Field(default_factory=dict)


class HomeAssistantConfig(sdl.Entity):
    """Safe Home Assistant configuration metadata."""
    id: str = "home_assistant_config"
    title: str = "Home Assistant configuration"
    detail: str = ""
    data: dict[str, Any] = Field(default_factory=dict)


class HomeAssistantEntity(HomeAssistantRecord):
    """A normalized state entity."""
    entity_id: str = ""
    state: str = ""


class HomeAssistantEntityList(HomeAssistantRecordList):
    """A bounded list of normalized state entities."""
    records: list[HomeAssistantEntity] = Field(default_factory=list)


class HomeAssistantAudit(HomeAssistantReport):
    """A read-only connection availability audit."""
    id: str = "home_assistant_audit"
    title: str = "Home Assistant connection audit"


class HomeAssistantHealthReport(HomeAssistantReport):
    """A read-only entity and device health report."""
    id: str = "smart_home_health"
    title: str = "Smart-home health report"


class HomeAssistantDataGapReport(HomeAssistantReport):
    """A read-only entity metadata completeness report."""
    id: str = "entity_data_gaps"
    title: str = "Entity data-gap report"


class HomeAssistantHistory(HomeAssistantRecordList):
    """A bounded normalized history or logbook result."""
    pass


class HomeAssistantStatistics(HomeAssistantRecordList):
    """A bounded selected-statistics result."""
    pass


class HomeAssistantCalendarEvents(HomeAssistantRecordList):
    """A bounded calendar event collection."""
    pass


class HomeAssistantTodoItems(HomeAssistantRecordList):
    """A bounded todo item collection."""
    pass


class HomeAssistantServices(HomeAssistantRecordList):
    """A bounded Home Assistant service catalogue."""
    pass


class HomeAssistantConnections(HomeAssistantRecordList):
    """A safe collection of connection references."""
    records: list[HomeAssistantConnection] = Field(default_factory=list)


class NoParams(BaseModel):
    pass


class ConnectionIdParams(BaseModel):
    connection_id: str = Field(min_length=1, max_length=100)


class ConnectHomeAssistantParams(BaseModel):
    base_url: str = Field(description="Home Assistant URL, e.g. https://home.example.com")
    access_token: str = Field(min_length=20, description="A Home Assistant long-lived access token")
    label: str = Field(default="", max_length=80)
    allow_private_http: bool = Field(default=False, description="Allow HTTP only for a private-network or localhost instance")


class ListParams(ConnectionIdParams):
    limit: int = Field(default=100, ge=1, le=500)
    domain: str = Field(default="", max_length=80)


class EntityParams(ConnectionIdParams):
    entity_id: str = Field(min_length=3, max_length=255)


class SetStateParams(EntityParams):
    state: str = Field(min_length=1, max_length=255)
    attributes: dict[str, Any] = Field(default_factory=dict)


class ServiceCallParams(ConnectionIdParams):
    domain: str = Field(min_length=1, max_length=80)
    service: str = Field(min_length=1, max_length=80)
    service_data: dict[str, Any] = Field(default_factory=dict)
    return_response: bool = False

    @field_validator("domain", "service")
    @classmethod
    def safe_identifier(cls, value: str) -> str:
        value = value.strip().lower()
        if not value.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Use only letters, numbers, hyphens and underscores.")
        return value


class AutomationToggleParams(EntityParams):
    enabled: bool


class HistoryParams(EntityParams):
    start_time: str = Field(description="ISO 8601 start time")
    end_time: str = Field(default="", description="Optional ISO 8601 end time")
    minimal_response: bool = True
    no_attributes: bool = True


class LogbookParams(ConnectionIdParams):
    start_time: str = Field(description="ISO 8601 start time")
    end_time: str = Field(default="", description="Optional ISO 8601 end time")
    entity_id: str = Field(default="", max_length=255)


class StatisticsParams(ConnectionIdParams):
    statistic_ids: list[str] = Field(min_length=1, max_length=25)
    start_time: str = Field(description="ISO 8601 start time")
    end_time: str = Field(description="ISO 8601 end time")
    period: Literal["5minute", "hour", "day", "week", "month"] = "hour"


class CalendarEventsParams(ConnectionIdParams):
    entity_id: str = Field(min_length=3, max_length=255)
    start_time: str = Field(description="ISO 8601 start time")
    end_time: str = Field(description="ISO 8601 end time")


class TodoItemsParams(ConnectionIdParams):
    entity_id: str = Field(min_length=3, max_length=255)
    status: Literal["needs_action", "completed", "all"] = "all"


class TodoCreateParams(TodoItemsParams):
    summary: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=4000)
    due: str = Field(default="", max_length=64)


class HealthReportParams(ConnectionIdParams):
    stale_after_hours: int = Field(default=48, ge=1, le=720)
    battery_low_percent: int = Field(default=20, ge=1, le=99)


class DataGapsParams(ConnectionIdParams):
    fields_to_check: list[Literal["friendly_name", "device_class", "area_id"]] = Field(
        default_factory=lambda: ["friendly_name", "device_class", "area_id"], min_length=1
    )
