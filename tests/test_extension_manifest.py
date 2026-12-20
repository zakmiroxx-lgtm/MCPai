import base64
import hashlib
import json
from pathlib import Path


def test_extension_id_matches_installer() -> None:
    root = Path(__file__).resolve().parent.parent
    manifest = json.loads((root / "extension" / "manifest.json").read_text())
    public_der = base64.b64decode(manifest["key"])
    digest = hashlib.sha256(public_der).digest()[:16]
    extension_id = "".join(chr(ord("a") + int(char, 16)) for char in digest.hex())
    assert extension_id == "ebckpfkbimkdopkiiebiahdehbeaangb"
    installer = (root / "windows" / "Install-MCPaiBridge.ps1").read_text()
    assert extension_id in installer
