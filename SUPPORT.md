# Support — Home Assistant Connector

## Getting started

1. In Home Assistant, create a **Long-Lived Access Token** from your user profile.
2. In Imperal, install Home Assistant Connector and open **App settings**.
3. Provide your Home Assistant URL and token, then choose **Verify and connect**.

Use HTTPS whenever possible. For a private LAN-only instance, HTTP is supported only when you explicitly opt in and use `localhost` or a literal private IP address.

## Common issues

- **Connection verification fails:** confirm the URL opens normally in your browser and that the token belongs to a Home Assistant user allowed to access the requested data.
- **A service call fails:** inspect available services first, then use the exact Home Assistant domain, service name and supported service data.
- **An entity is unavailable:** use the smart-home health report and entity history to diagnose device availability, battery state and recent transitions.

## Safety boundaries

The connector intentionally does not provide raw configuration/YAML writes, arbitrary network proxying, shell commands, restarts, shutdowns, backups/restores, or Supervisor and add-on administration.

## Contact

For connector support, open an issue in this repository with a redacted description of the behavior, Home Assistant version, and the non-secret action you attempted.
