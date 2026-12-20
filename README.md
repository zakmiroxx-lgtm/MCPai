# MCPai

Локальный assistant для Roblox Studio на Windows: Chrome-расширение, native messaging bridge и self-hosted Mistral agent.

## Quick start

1. Распакуй ZIP с кодом.
2. Запусти **`Start-MCPai.bat`**. Он установит зависимости, зарегистрирует native host и запустит agent worker. Оконо оставь открытым.
3. В Chrome открой `chrome://extensions`, включи **Developer mode** и нажми **Load unpacked**. Выбери папку **`extension`**.
4. Открой popup MCPai и отправь сообщение. ID extension фиксированный, копировать его не нужно.

Для работы нужны Windows, latest Roblox Studio и Mistral API key с доступом к self-hosted agents. `uv` и зависимости установятся автоматически.

В Roblox Studio включи **Assistant → Manage MCP Servers → Enable Studio as MCP server** и открой тестовый place. Заполни `.env` из `.env.example`, особенно `MISTRAL_API_KEY`.

## Что умеет агент

Чтение работает без одобрения. Изменение скриптов, создание UI, генерация models/mesh/animations/avatars/materials, вставка ассетов, `execute_luau` и playtest требуют одобрения в extension.

## Проверки

```bash
uv run --extra test pytest
node --check extension/background.js
node --check extension/popup.js
```

## Troubleshooting

- Если popup показывает ошибку native bridge, открой `%LOCALAPPDATA%\MCPai\bridge-error.log`.
- Проверь, что `Start-MCPai.bat` запущен и agent worker работает.
- ID в `windows/com.mcpai.bridge.json` должен совпадать с ID на `chrome://extensions`; по умолчанию используется фиксированный ID из `extension/manifest.json`.

## Безопасность

- Native messaging использует `stdio`; публичного URL и TCP listener нет.
- `upload_image`, `open_place`, `close_place`, keyboard/mouse input, `screen_capture`, `subagent` и `submit_feedback` не доступны агенту.
- `save_place` не публикует игру.
- `.env` игнорируется Git; не коммить API key.
