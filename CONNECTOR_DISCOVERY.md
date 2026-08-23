# Home Assistant Connector — Capability Discovery

**Date:** 2026-08-23
**Provider:** Home Assistant Core (user-controlled instance)
**Scope decision:** maximum safe connector coverage for the enthusiast smart-home segment.

## Primary sources verified

- REST API: https://developers.home-assistant.io/docs/api/rest/
- WebSocket API: https://developers.home-assistant.io/docs/api/websocket/
- Webhooks: https://www.home-assistant.io/integrations/webhook/
- Configuration: https://www.home-assistant.io/docs/configuration/

## Provider capability map

| Capability | Direction | Connector coverage |
|---|---|---|
| Instance configuration, discovery info, error log | Ingress | Read, audit and health checks |
| States and entity registry | Both | List/get states; write state only with explicit entity id |
| Services and service calls | Both | Discover domains/services; invoke only explicit service with structured data |
| History, logbook and statistics | Ingress | Bounded date-range reads and efficiency reports |
| Automations, scripts, scenes | Both | Discover, trigger, reload, toggle explicitly where Home Assistant permits |
| Areas, devices, labels, floors | Ingress | Inventory and room/device health reporting |
| Calendars and todos | Both | Read events/items and create/update items only where supported |
| WebSocket events | Ingress | Event subscription support is documented; connector exposes scoped read health rather than a permanent remote event stream |
| Backups, Supervisor, add-ons | Ingress | Capability discovery only; no backup/add-on destructive actions in v1 |

## Safety design

- BYOK: the user stores their own long-lived access token encrypted in Imperal.
- HTTPS is required by default. HTTP is permitted only for private RFC1918/localhost Home Assistant addresses when the user explicitly enables it.
- Never expose the token, authorization header, or raw configuration secrets.
- No arbitrary URL proxy or raw command executor.
- All service execution requires an explicit domain, service and structured service data.
- No restart, shutdown, delete, backup-restore, terminal, add-on install, or arbitrary file/config mutation action in this release.
- Pagination, history windows and returned rows are bounded.

## Imperal efficiency features

1. **Smart-home health snapshot**: unavailable entities, device battery issues, stale updates and unknown states.
2. **Automation hygiene audit**: disabled automations, unavailable referenced entities where discoverable, and recently failed automation states.
3. **Energy overview**: normalized statistics window for energy/power entities selected by the user.
4. **Room readiness summary**: entities grouped by area with availability and domain counts.
5. **Entity data-gap report**: find entities missing area, device class or friendly name without exposing sensitive state values.

## Release exclusions

Excluded by design because they create disproportionate physical, security or recovery risk: Supervisor host controls, backups and restores, add-on lifecycle, shell commands, arbitrary config writes, Home Assistant restart/shutdown, and persistent broad event ingestion.
