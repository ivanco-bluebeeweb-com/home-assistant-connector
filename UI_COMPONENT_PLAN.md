# Home Assistant Connector — UI component plan

Источники: `Docs/session-notes/UI_COMPONENT_VOCABULARY.md`, `UI_INTERFACE_STANDARD.md`,
`concepts/panels.md`. Основано на `POST_CONNECT_EXPERIENCE.md` этого приложения.

## 1. Компоненты

| Экран | Примитивы | Почему именно эти |
|---|---|---|
| Sidebar (left) | `ui.Column`(align="start") + `ui.Text`(instance name) + `ui.Divider` + navigation `ui.ListItem`(Entities/Automations/Areas/Logbook) + `ui.Button`("App settings") | Без карточек по стандарту. |
| Entity List (center, `center_overlay=True`) | `ui.Stats`(Online/Offline entities/Active automations) + `ui.Select`(domain_filter: light/switch/sensor/climate) + `ui.DataTable`(entity_id, friendly name, state Badge on/off/unavailable; sortable, editable=True на toggle-совместимых доменах) | Переключение light/switch entities прямо из таблицы через editable toggle-колонку. |
| Entity Detail | Back-button + `ui.KeyValue`(attributes: brightness/temperature/etc — динамически по домену) + `ui.Chart`(type="line" — history для sensor entities) + `ui.Row`(Button "Turn On", "Turn Off", если applicable) | `Chart` line — стандартная визуализация истории значений sensor entity (температура, влажность). |
| Area/Room View | `ui.Tree`(areas hierarchy: floor→area→entities) | Home Assistant Areas организованы иерархически — `Tree` точное соответствие. |
| Automation List | `ui.DataTable`(name, enabled Toggle-колонка editable, last triggered; sortable) | Включение/отключение автоматизации прямо из таблицы. |
| Automation Detail | Back-button + `ui.KeyValue`(trigger/condition summary) + `ui.Graph`(nodes=trigger→condition→action, edges=flow) + `ui.Button`("Run Now") | `Graph` — визуализация trigger→condition→action цепочки автоматизации. |
| Logbook/History | `ui.Select`(entity_filter) + `ui.Timeline`(state changes: entity, old→new state, time) | `Timeline` — прямое отражение журнала событий Home Assistant Logbook. |
| Service Call Dialog | `ui.Dialog`(title="Вызвать сервис?", content=`ui.Stack`([`ui.Select`(service), `ui.TextArea`(param_name="service_data", placeholder="YAML/JSON параметры...")]), confirm_label="Вызвать") | Произвольный service call может быть значимым действием (напр. lock.unlock) — обязателен `Dialog`. |
| App Settings | `ui.Accordion`([Connections+Disconnect, Instance URL/Long-Lived Token Config]) | Централизованные настройки по стандарту. |

## 2. User flow (валидно по panel lifecycle)

1. **SESSION INIT** → `__panel__ha_sidebar` рендерит instance + разделы, `auto_action`
   открывает Entity List с live-состояниями (WebSocket/REST poll).
2. Entity List: editable toggle "state" на light/switch доменах → `on_cell_edit`
   вызывает `call_service("turn_on"/"turn_off")` напрямую (обратимо) → `refresh_panels`.
3. Клик на строку (не toggle) или sensor entity → Entity Detail — `Chart` рендерит
   историю значений за период.
4. Area View доступен из сайдбара — `Tree` навигация по этажам/комнатам к сущностям.
5. Automation List: editable toggle "enabled" → прямой вызов, без Dialog.
6. Клик на автоматизацию → Automation Detail — `Graph` показывает trigger→action.
7. "Вызвать сервис" (продвинутый режим) → `ui.Dialog` подтверждение → `ui.Call`
   → `refresh_panels`.
8. App Settings — только через кнопку в сайдбаре, единственное место с disconnect.

## 3. Экраны/карточки (артефакты для реализации)

- `panels.py`: `__panel__ha_sidebar` (left).
- `panels_entities.py`: `__panel__entity_list` (center, `center_overlay=True`,
  editable toggle), `__panel__entity_detail` (center, параметризован `entity_id`).
- `panels_areas.py`: `__panel__area_tree` (center).
- `panels_automations.py`: `__panel__automation_list` (center, editable toggle),
  `__panel__automation_detail` (center, параметризован `automation_id`, Graph).
- `panels_logbook.py`: `__panel__logbook` (center, Timeline).
- `panels_settings.py`: `__panel__app_settings` (center overlay, Accordion,
  единственное место с disconnect).
