from pathlib import Path


def test_launcher_keeps_window_and_does_not_open_chrome_url() -> None:
    root = Path(__file__).resolve().parent.parent
    content = (root / "Start-MCPai.bat").read_text()
    assert 'start "" "chrome://extensions"' not in content
    assert "Open chrome://extensions manually in Chrome." in content
    assert "pause" in content
    assert 'if not exist ".env" copy ".env.example" ".env"' in content
    assert "irm https://astral.sh/uv/install.ps1" in content
    assert '"%UV%" run --env-file .env agents serve .' in content
    assert "MISTRAL_API_KEY is not set in .env" in content


def test_installer_uses_default_registry_value() -> None:
    root = Path(__file__).resolve().parent.parent
    content = (root / "windows" / "Install-MCPaiBridge.ps1").read_text()
    assert "$ErrorActionPreference = 'Stop'" in content
    assert "-Name '(default)'" in content
