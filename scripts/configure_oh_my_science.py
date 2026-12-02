#!/usr/bin/env python3
"""Project the shared science skill and configure a workspace-local MCP server."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import stat
import tempfile
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = "oh-my-science"
# Phase-one projections shipped at revision 9069b19516c71667c287c4a44bd259f337c54d21.
PHASE_ONE_HASHES = {
    "SKILL.md": "0319b39be415b75bf9380fd8edf6cfb311f7f7b151ca591d3f31a1aec94d2a6b",
    "references/index.json": "1009a29026129a809e892fa513e7ce9ba7f9f9621b0879cc18847f975973bfe4",
    "references/route-and-evidence.md": "a99c6d0f70dc599686c0cf514d581f9351a869956400db2f4079528ff7e91098",
}
HOSTS = {
    "codex": (".agents/skills", ".codex/config.toml"),
    "antigravity": (".agents/skills", ".agents/mcp_config.json"),
    "claude": (".claude/skills", ".mcp.json"),
    "opencode": (".opencode/skills", "opencode.json"),
}


def safe_path(workspace: Path, relative: str) -> Path:
    path = workspace / relative
    current = workspace
    for component in Path(relative).parts:
        current = current / component
        if current.is_symlink():
            raise ValueError(f"symlink in workspace path: {current}")
    return path


def strict_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise ValueError(f"invalid JSON constant: {value}")


def finite_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"JSON number out of range: {value}")
    return number


def atomic_write(path: Path, content: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else None
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            if mode is not None:
                os.fchmod(output.fileno(), mode)
            output.write(content.encode("utf-8") if isinstance(content, str) else content)
            output.flush()
            os.fsync(output.fileno())
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def prepare(host: str, workspace: Path, refresh: bool = False) -> list[tuple[Path, str | bytes]]:
    if host == "opencode" and (workspace / "opencode.jsonc").exists():
        raise ValueError("opencode.jsonc exists; manually add the local MCP entry there or remove it before setup")
    if host == "opencode" and (workspace / "opencode.jsonc").is_symlink():
        raise ValueError("opencode.jsonc is a symlink; resolve it before setup")
    skill_dir, config_name = HOSTS[host]
    skill = safe_path(workspace, f"{skill_dir}/{NAME}/SKILL.md")
    locator = safe_path(workspace, f"{skill_dir}/{NAME}/runtime-root.txt")
    references = [
        (safe_path(workspace, f"{skill_dir}/{NAME}/references/{name}"),
         (ROOT / "runtime-skills" / NAME / "references" / name).read_bytes())
        for name in ("index.json", "route-and-evidence.md")
    ]
    config = safe_path(workspace, config_name)
    skill_text = (ROOT / "runtime-skills" / NAME / "SKILL.md").read_bytes()
    locator_text = str(ROOT) + "\n"
    if locator.exists() and locator.read_text(encoding="utf-8") != locator_text:
        raise ValueError(f"existing file differs: {locator}; resolve it before setup")
    upgrading = False
    for path, expected, name in [(skill, skill_text, "SKILL.md"), *(
        (path, content, f"references/{path.name}") for path, content in references
    )]:
        if path.exists():
            existing = path.read_bytes()
            if existing != expected:
                if not refresh or hashlib.sha256(existing).hexdigest() != PHASE_ONE_HASHES[name]:
                    raise ValueError(f"existing file differs: {path}; resolve it before setup")
                upgrading = True
    if upgrading and not locator.exists():
        raise ValueError("refresh requires the existing runtime locator")
    command = [os.path.abspath(sys.executable), str(ROOT / "scripts/science_mcp.py")]
    original = config.read_text(encoding="utf-8") if config.exists() else ""
    if host == "codex":
        data = tomllib.loads(original)
        servers = data.get("mcp_servers", {})
        if not isinstance(servers, dict):
            raise ValueError("mcp_servers must be a table")
        entry = {"command": command[0], "args": command[1:]}
        if NAME in servers and servers[NAME] != entry:
            raise ValueError(f"existing {NAME} MCP configuration differs")
        if upgrading and NAME not in servers:
            raise ValueError("refresh requires the existing managed MCP configuration")
        if NAME not in servers:
            # JSON basic strings are valid TOML basic strings.
            original = original.rstrip() + ("\n\n" if original.strip() else "")
            original += f'[mcp_servers.{NAME}]\ncommand = {json.dumps(command[0], ensure_ascii=False)}\nargs = {json.dumps(command[1:], ensure_ascii=False)}\n'
        tomllib.loads(original)  # Reject layouts that cannot accept an appended table.
        config_text = original
    else:
        data = json.loads(original, object_pairs_hook=strict_object, parse_constant=reject_constant, parse_float=finite_float) if config.exists() else {}
        if not isinstance(data, dict):
            raise ValueError("configuration must be a JSON object")
        key = "mcp" if host == "opencode" else "mcpServers"
        servers = data.setdefault(key, {})
        if not isinstance(servers, dict):
            raise ValueError(f"{key} must be an object")
        entry = ({"type": "local", "command": command, "enabled": True} if host == "opencode"
                 else {"command": command[0], "args": command[1:]})
        if NAME in servers and servers[NAME] != entry:
            raise ValueError(f"existing {NAME} MCP configuration differs")
        if upgrading and NAME not in servers:
            raise ValueError("refresh requires the existing managed MCP configuration")
        if NAME in servers:
            config_text = original
        else:
            servers[NAME] = entry
            config_text = json.dumps(data, indent=2, ensure_ascii=True, allow_nan=False) + "\n"
    return [(skill, skill_text), (locator, locator_text), *references, (config, config_text)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host", choices=HOSTS)
    parser.add_argument("workspace", type=Path, help="existing project directory")
    parser.add_argument("--refresh", action="store_true", help="upgrade known phase-one projected files")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    if not workspace.is_dir():
        parser.error("workspace must be an existing directory")
    home = Path.home().resolve()
    codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser().resolve()
    if workspace in (home, ROOT.resolve(), codex_home):
        parser.error("workspace must not be the user home, runtime checkout, or Codex home")
    if (workspace / ".codex/config.toml").resolve() == (codex_home / "config.toml").resolve():
        parser.error("workspace configuration must not be the user-wide Codex configuration")
    try:
        writes = prepare(args.host, workspace, refresh=args.refresh)
        for path, content in writes:
            safe_path(workspace, str(path.relative_to(workspace)))
            if not path.exists() or (path.read_bytes() if isinstance(content, bytes) else path.read_text(encoding="utf-8")) != content:
                safe_path(workspace, str(path.relative_to(workspace)))
                atomic_write(path, content)
        for path, _ in writes:
            print(path)
    except (OSError, ValueError) as exc:
        print(f"setup failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
