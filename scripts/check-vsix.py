#!/usr/bin/env python3
"""Check installed VSIX contents, not just its source manifest."""
import json
from pathlib import Path, PurePosixPath
import sys
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
contract = json.loads((ROOT / "plugin-contract.json").read_text())
with ZipFile(sys.argv[1]) as archive:
    paths = archive.namelist()
    assert all(not PurePosixPath(p).is_absolute() and ".." not in PurePosixPath(p).parts for p in paths)
    assert len({p.casefold() for p in paths}) == len(paths), "duplicate or case-colliding ZIP entries"
    meta = json.loads(archive.read("extension/package.json"))
    assert meta["publisher"] == "yaaif" and meta["name"] == "yaaif-vscode"
    assert meta["version"] == contract["pluginVersions"]["vscode"]
    assert meta["author"]["name"] == "Karthikeyan Venkatesan"
    assert archive.read("extension/assets/logo.png") == (ROOT / "assets/logo.png").read_bytes()
    pin = contract.get("launcherPackages", {}).get("vscode", contract["mcpPackage"])
    assert json.loads(archive.read("extension/dist/mcp-entry.json")) == {"command": "npx", "args": ["-y", pin, "--client", "vscode"]}
    for name in contract["coreSkills"]:
        assert f"extension/skills/{name}/SKILL.md" in paths, name
print("VSIX identity, bridge, logo and bundled skills verified")
