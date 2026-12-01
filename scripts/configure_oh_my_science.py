#!/usr/bin/env python3
"""Project the shared science skill and configure a workspace-local MCP server."""
from __future__ import annotations

import argparse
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


def prepare(host: str, workspace: Path) -> list[tuple[Path, str | bytes]]:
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
    skill_text = (ROOT / "runtime-skills" / NAME / "SKILL.md").read_text(encoding="utf-8")
    locator_text = str(ROOT) + "\n"
    for path, expected in ((skill, skill_text), (locator, locator_text)):
        if path.exists() and path.read_text(encoding="utf-8") != expected:
            raise ValueError(f"existing file differs: {path}; resolve it before setup")
    for path, expected in references:
        if path.exists() and path.read_bytes() != expected:
            raise ValueError(f"existing file differs: {path}; resolve it before setup")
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
        writes = prepare(args.host, workspace)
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
