# Home Assistant Connector — Preparation

**Version:** 0.1.0
**Date:** 2026-08-23
**Product owner:** Imperal Cloud

## App passport

Home Assistant Connector connects an Imperal user to their own Home Assistant Core instance. It turns a fragmented smart-home dashboard into controlled natural-language operations, diagnostic insight and repeatable household routines.

This is built for the **20% enthusiast segment**: users who operate several integrations, rooms, devices, scenes and automations; value control and observability; and are comfortable issuing a long-lived Home Assistant token for their own instance.

## Human problem

When an enthusiast needs to understand why a home routine failed, assess device health, find stale or unavailable entities, or operate several related devices, they must navigate multiple Home Assistant screens, inspect entity history and remember service names. That costs attention and makes preventive maintenance harder.

## Jobs to be done

- Connect one or more self-hosted or Home Assistant Cloud instances safely.
- Browse entities, areas, devices, services, automations, scenes and scripts.
- Execute a clearly specified Home Assistant service against explicit targets.
- Trigger approved routines and toggle enabled automations/scripts.
- Investigate state history, logbook activity and statistics.
- Surface battery, availability, staleness, room readiness and automation hygiene issues.
- Make energy analysis easier using user-selected Home Assistant statistics.

## Product boundaries

The external authorization token is a user-owned Home Assistant long-lived access token. Home Assistant remains the authority for access and execution.

The connector does not provide arbitrary HTTP routing, raw YAML/config writes, shell commands, restarts, shutdowns, backups/restores, Supervisor/add-on lifecycle management, or physical security bypasses. Actions with a physical outcome remain explicit service invocations in the user's own Home Assistant permissions boundary.

## UX plan

- Left sidebar: connected instance list, token connection form and a single final **App settings** button.
- Connection help is in a modal; the sidebar does not repeat it.
- Every input has a visible label and a contextual placeholder.
- Forms stretch to the sidebar width.
- Settings provides connection diagnostics and a safe disconnect action.

## Data and privacy

- The token and internal URLs are stored only as Vault-encrypted secrets.
- Results redact authorization and do not persist Home Assistant state data inside Imperal.
- Read reports aggregate only fields returned by the user's own instance.
- History and statistics calls use explicit, bounded windows.

## Release Definition of Done

- Discovery and this preparation record complete.
- Typed schemas, safe async client, handlers, panels, settings, icon, manifest, tool prices and offline tests exist.
- Tests, Python compilation, import check, `imperal build .` and `imperal validate .` pass cleanly.
- App source is committed and pushed to a new public GitHub repository with no credentials.
- Imperal app is created from that repository, deployed, priced, pricing verified, then submitted for review.

## Pricing strategy

Connection and disconnect are free. Lightweight reads are 8 tokens; bounded operational writes are 16; aggregate analyses are 20; no action exceeds the standard 60-token ceiling.
