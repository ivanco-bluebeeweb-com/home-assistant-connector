# Home Assistant Connector — идеальный первый запуск

Источник: `ONBOARDING_FIRST_LAUNCH_STANDARD.md`. Целевой пользователь: энтузиаст
умного дома/интегратор на self-hosted Home Assistant.

## 1. Credential type
Self-hosted: base_url (SSRF-защищённый, с явным `allow_private_http` для локальной
домашней сети — редкий и правильный кейс, когда private/localhost адрес это НЕ атака,
а нормальный сценарий использования) + long-lived access_token.

## 2. Идеальный флоу
1. **Первое открытие** — `Empty` со ссылкой "Profile > Long-Lived Access Tokens > Create
   Token" внутри самого Home Assistant + явное объяснение флажка "разрешить локальный
   адрес" (почему по умолчанию выключено, когда его стоит включить — домашняя сеть vs
   Nabu Casa/внешний туннель).
2. **Форма** — base_url (placeholder показывает и https://home.example.com, и
   http://192.168.1.x:8123 форматы) + access_token (password-type, длинный) +
   опциональный allow_private_http toggle с пояснением рядом, а не скрытым чекбоксом.
3. **После успеха** — сводка "домашнего здоровья": недоступные entities, низкий заряд
   батарей датчиков — сразу actionable, не просто список сущностей.
4. **Ошибка "private address rejected"** — конкретное объяснение: "адрес похож на
   локальный — если это ваша домашняя сеть, включите переключатель ниже", а не глухой
   security error без объяснения, что делать дальше.
5. **Token expiry** — long-lived tokens не истекают сами, но могут быть отозваны
   вручную в HA UI — конкретное сообщение об этом при ошибке 401.

## 3. Разница с реализацией сейчас
См. `UI_COMPONENT_PLAN.md` §0.
