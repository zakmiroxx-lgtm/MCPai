# MCPai

Локальный assistant для Roblox Studio на Windows: Chrome-расширение, native messaging bridge и self-hosted Mistral agent.

Агент подключается к встроенному Roblox Studio MCP через `stdio`. Чтение работает без одобрения. Изменение скриптов, создание UI, генерация моделей/mesh/анимаций/аватаров/materials, вставка ассетов, `execute_luau` и playtest требуют явного одобрения в extension.

## Требования

- Windows 10/11 и latest Roblox Studio.
- Python 3.12+ и `uv`.
- Mistral API key с доступом к self-hosted agents.

## Настройка

1. В Roblox Studio открой **Assistant → Manage MCP Servers → Enable Studio as MCP server** и открой тестовый place.
2. Скопируй `.env.example` в `.env` и заполни `MISTRAL_API_KEY`.
3. Установи зависимости: `uv sync`.
4. Запусти self-hosted agent: `uv run --env-file .env agents serve .`.
5. В Chrome открой `chrome://extensions`, включи Developer mode и загрузи распакованное расширение из `extension/`. Скопируй его ID.
6. Зарегистрируй native host в PowerShell:

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\windows\Install-MCPaiBridge.ps1 -ExtensionId <ID_РАСШИРЕНИЯ>
   ```

7. Открой popup расширения и отправь сообщение. Bridge запустится автоматически через `windows/mcpai_bridge.bat`.

## Проверки

```bash
uv run --extra test pytest
node --check extension/background.js
node --check extension/popup.js
```

## Troubleshooting

- Если popup показывает `Native bridge disconnected`, открой `%LOCALAPPDATA%\MCPai\bridge-error.log`.
- Повтори `uv sync` и проверь, что существует `.venv\Scripts\python.exe`.
- ID в `windows/com.mcpai.bridge.json` должен совпадать с ID на `chrome://extensions`.
- Self-hosted agent должен быть запущен командой `uv run --env-file .env agents serve .`.

## Безопасность

- Native messaging использует `stdio`; публичного URL и TCP listener нет.
- `upload_image`, `open_place`, `close_place`, keyboard/mouse input, `screen_capture`, `subagent` и `submit_feedback` не доступны агенту.
- `save_place` не публикует игру. Для публикации используются отдельные действия Roblox Studio.
- `.env` игнорируется Git; не коммить API key.
