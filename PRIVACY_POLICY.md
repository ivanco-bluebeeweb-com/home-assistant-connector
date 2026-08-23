# Privacy Policy — Home Assistant Connector

**Effective date:** 2026-08-23

The Home Assistant Connector lets a user connect their own Home Assistant instance to Imperal Cloud.

## Data processed

- The user supplies a Home Assistant URL and a long-lived access token.
- The token is stored through Imperal's encrypted secrets vault and is used only to make requests to that user's specified Home Assistant instance.
- The connector may process provider-returned smart-home metadata and state data, including entity names, states, device or area labels, automation status, history, logbook entries, calendar data, todo items and selected statistics.

## How we use data

Data is used only to fulfil actions the user explicitly requests, such as listing entities, running a named Home Assistant service, or preparing a smart-home health report. The connector does not sell data, build advertising profiles, or share data between Imperal users.

## Data controls

- A user can remove a connection at any time from **App settings**. This deletes the stored connection credentials from Imperal; it does not change Home Assistant itself.
- Home Assistant remains the authorization authority. Its access-token permissions and its own API controls apply to every provider request.
- The connector does not provide arbitrary network proxying, raw configuration writes, shell commands, or Supervisor/add-on administration.

## Contact

For privacy requests concerning this connector, contact the developer through the Imperal Marketplace listing.
