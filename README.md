# Home Assistant Connector for Imperal

Connect your own Home Assistant instance to Imperal for safe, explicit smart-home operations and diagnostics.

## What it does

- Lists Home Assistant entities, services, automations, scenes and scripts.
- Reads configuration, state history, logbook events, statistics, calendar events and todo items.
- Runs an explicitly named Home Assistant service with structured data.
- Triggers automations, scenes and scripts; toggles automations.
- Produces entity-availability, battery, staleness and automation hygiene reports.

## Safety

- Uses a user-owned Home Assistant long-lived access token held in Imperal's encrypted vault.
- Requires HTTPS by default; private-network HTTP needs an explicit opt-in and only accepts localhost or literal private IP addresses.
- Does not expose arbitrary URL proxying, raw YAML/configuration writes, shell execution, restarts, shutdowns, backups/restores, or Supervisor/add-on lifecycle actions.
- Every physical-world action uses a named Home Assistant service and explicit payload.

## Development

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m unittest -v test_home_assistant_client.py
.venv/bin/imperal build .
.venv/bin/imperal validate .
```

## Privacy

See [PRIVACY_POLICY.md](PRIVACY_POLICY.md).
