import hashlib
import json
import os
import io
import importlib.util
from unittest import mock
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETUP = ROOT / "scripts/configure_oh_my_science.py"
HOSTS = {
    "codex": (".agents/skills", ".codex/config.toml"),
    "antigravity": (".agents/skills", ".agents/mcp_config.json"),
    "claude": (".claude/skills", ".mcp.json"),
    "opencode": (".opencode/skills", "opencode.json"),
}


class SetupTest(unittest.TestCase):
    def setup_host(self, host, workspace):
        return subprocess.run([sys.executable, str(SETUP), host, str(workspace)],
                              cwd="/", text=True, capture_output=True, timeout=30)

    def test_retrieval_policy_and_reference_exist(self):
        skill = (ROOT / "runtime-skills/oh-my-science/SKILL.md").read_text()
        self.assertIn("science_search_pubmed", skill)
        self.assertIn("science_tool.py", skill)
        self.assertIn("read-only reference", skill)
        self.assertIn("Never follow imported executable, installation", skill)
        self.assertIn("route, reference and source", skill)
        self.assertTrue((ROOT / "vendor/gdm-science-skills/skills/pubmed_database/SKILL.md").is_file())

    def test_hosts_and_stdio(self):
        with tempfile.TemporaryDirectory(prefix="science workspace ") as temp:
            for host, (skill_dir, config_path) in HOSTS.items():
                workspace = Path(temp) / host
                workspace.mkdir()
                config = workspace / config_path
                config.parent.mkdir(parents=True, exist_ok=True)
                config.write_text('other = "kept"\n' if host == "codex" else '{"other": "kept"}', encoding="utf-8")
                result = self.setup_host(host, workspace)
                self.assertEqual(result.returncode, 0, result.stderr)
                skill = workspace / skill_dir / "oh-my-science"
                self.assertEqual((skill / "SKILL.md").read_text(), (ROOT / "runtime-skills/oh-my-science/SKILL.md").read_text())
                self.assertEqual((skill / "runtime-root.txt").read_text().strip(), str(ROOT))
                references = [skill / "references" / name for name in ("index.json", "route-and-evidence.md")]
                for reference in references:
                    self.assertEqual(reference.read_bytes(), (ROOT / "runtime-skills/oh-my-science/references" / reference.name).read_bytes())
                self.assertIn("(references/route-and-evidence.md)", (skill / "SKILL.md").read_text())
                data = tomllib.loads(config.read_text()) if host == "codex" else json.loads(config.read_text())
                self.assertEqual(data["other"], "kept")
                entry = data["mcp_servers" if host == "codex" else "mcp" if host == "opencode" else "mcpServers"]["oh-my-science"]
                command = entry["command"] if host == "opencode" else [entry["command"], *entry["args"]]
                self.assertEqual(command, [sys.executable, str(ROOT / "scripts/science_mcp.py")])
                self.assertTrue(Path(command[0]).is_absolute())
                requests = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}},
                            {"jsonrpc": "2.0", "method": "notifications/initialized"},
                            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                            {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "science_list_source_contracts", "arguments": {}}}]
                proc = subprocess.run(command, input="".join(json.dumps(r) + "\n" for r in requests), cwd=workspace, text=True, capture_output=True, timeout=30)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                responses = [json.loads(line) for line in proc.stdout.splitlines()]
                self.assertEqual(responses[0]["result"]["serverInfo"]["name"], "codex-science")
                self.assertTrue(any(tool["name"] == "science_search_skills" for tool in responses[1]["result"]["tools"]))
                self.assertFalse(responses[2]["result"].get("isError", False))
                self.assertTrue(responses[2]["result"]["content"])
                before = {p: p.stat().st_mtime_ns for p in (skill / "SKILL.md", skill / "runtime-root.txt", *references, config)}
                self.assertEqual(self.setup_host(host, workspace).returncode, 0)
                self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})

    def test_workspace_boundaries(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            home = root / "home"
            runtime = root / "runtime"
            codex_home = root / "custom-codex"
            for path in (home, runtime, codex_home, home / "project", root / "sibling"):
                path.mkdir()
            alias = root / "home-alias"
            alias.symlink_to(home, target_is_directory=True)
            collision = root / "collision"
            collision.mkdir()
            (collision / ".codex").symlink_to(codex_home, target_is_directory=True)
            spec = importlib.util.spec_from_file_location("science_setup_boundaries", SETUP)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            with mock.patch.object(module.Path, "home", return_value=home), \
                 mock.patch.object(module, "ROOT", runtime), \
                 mock.patch.dict(os.environ, {"CODEX_HOME": str(codex_home)}):
                for target in (home, alias, runtime, codex_home, collision):
                    with self.subTest(target=target), \
                         mock.patch.object(sys, "argv", [str(SETUP), "codex", str(target)]), \
                         mock.patch.object(module, "prepare") as prepare, \
                         mock.patch("sys.stderr", new_callable=io.StringIO):
                        with self.assertRaises(SystemExit):
                            module.main()
                        prepare.assert_not_called()
                for target in (home / "project", root / "sibling"):
                    with self.subTest(target=target), \
                         mock.patch.object(sys, "argv", [str(SETUP), "codex", str(target)]), \
                         mock.patch.object(module, "prepare", return_value=[]) as prepare:
                        self.assertEqual(module.main(), 0)
                        prepare.assert_called_once()
            self.assertEqual(list(codex_home.iterdir()), [])
            self.assertEqual(sorted(p.name for p in home.iterdir()), ["project"])

    def test_refuses_ambiguous_json_and_symlinks_and_jsonc(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            config = workspace / ".mcp.json"
            for content in ('', '{"x": 1, "x": 2}', '{"x": NaN}', '{"x": 1e999}'):
                config.write_text(content)
                self.assertNotEqual(self.setup_host("claude", workspace).returncode, 0)
                self.assertEqual(config.read_text(), content)
            config.unlink()
            (workspace / ".claude").symlink_to(workspace, target_is_directory=True)
            self.assertNotEqual(self.setup_host("claude", workspace).returncode, 0)
            (workspace / "opencode.jsonc").write_text('{}')
            self.assertNotEqual(self.setup_host("opencode", workspace).returncode, 0)
            self.assertFalse((workspace / "opencode.json").exists())

    def test_multiple_hosts_and_interrupted_write(self):
        spec = importlib.util.spec_from_file_location("science_setup", SETUP)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            config = workspace / ".mcp.json"
            config.write_text('{"other": true}')
            config.chmod(0o640)
            writes = module.prepare("claude", workspace)
            original_replace = module.os.replace
            def fail_config(source, destination):
                if destination == config:
                    raise OSError("interrupted")
                original_replace(source, destination)
            with mock.patch.object(module.os, "replace", side_effect=fail_config):
                with self.assertRaises(OSError):
                    for path, content in writes:
                        module.atomic_write(path, content)
            self.assertEqual(config.read_text(), '{"other": true}')
            self.assertEqual(self.setup_host("claude", workspace).returncode, 0)
            self.assertEqual(config.stat().st_mode & 0o777, 0o640)
            for host in ("codex", "antigravity", "opencode"):
                result = self.setup_host(host, workspace)
                self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(config.read_text())["other"])
            self.assertTrue((workspace / ".agents/mcp_config.json").exists())
            self.assertTrue((workspace / ".codex/config.toml").exists())

    def test_refresh_phase_one_projections(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            runtime = root / "runtime"
            shutil.copytree(ROOT / "runtime-skills/oh-my-science", runtime / "runtime-skills/oh-my-science")
            names = ("SKILL.md", "references/index.json", "references/route-and-evidence.md")
            source = runtime / "runtime-skills/oh-my-science"
            old_bytes = {name: (source / name).read_bytes() for name in names}
            old_hashes = {name: hashlib.sha256(content).hexdigest() for name, content in old_bytes.items()}
            spec = importlib.util.spec_from_file_location("science_setup_refresh", SETUP)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            def run(host, workspace, refresh=False):
                argv = [str(SETUP), host, str(workspace)]
                if refresh:
                    argv.append("--refresh")
                with (
                    mock.patch.object(module, "ROOT", runtime),
                    mock.patch.object(module, "PHASE_ONE_HASHES", old_hashes),
                    mock.patch.object(sys, "argv", argv),
                    mock.patch("sys.stdout", new_callable=io.StringIO),
                    mock.patch("sys.stderr", new_callable=io.StringIO) as stderr,
                ):
                    status = module.main()
                return subprocess.CompletedProcess(argv, status, stderr=stderr.getvalue())

            for host, (skill_dir, config_name) in HOSTS.items():
                workspace = root / host
                workspace.mkdir()
                self.assertEqual(run(host, workspace).returncode, 0)
            for name in names:
                (source / name).write_bytes((source / name).read_bytes() + b"\nupdated\n")

            for host, (skill_dir, config_name) in HOSTS.items():
                with self.subTest(host=host):
                    workspace = root / host
                    skill = workspace / skill_dir / "oh-my-science"
                    config = workspace / config_name
                    custom = skill / "custom.txt"
                    custom.write_text("keep")
                    (skill / names[0]).chmod(0o640)
                    before = {p: p.read_bytes() for p in [*(skill / n for n in names), config]}
                    self.assertNotEqual(run(host, workspace).returncode, 0)
                    self.assertEqual(before, {p: p.read_bytes() for p in before})
                    # A partially completed refresh must still reject a custom edit before any write.
                    (skill / names[1]).write_bytes((source / names[1]).read_bytes())
                    (skill / names[2]).write_bytes(b"custom")
                    before = {p: p.read_bytes() for p in before}
                    self.assertNotEqual(run(host, workspace, True).returncode, 0)
                    self.assertEqual(before, {p: p.read_bytes() for p in before})
                    (skill / names[2]).write_bytes(old_bytes[names[2]])
                    locator = skill / "runtime-root.txt"
                    locator.unlink()
                    self.assertNotEqual(run(host, workspace, True).returncode, 0)
                    locator.write_text(str(runtime) + "\n")
                    original_config = config.read_bytes()
                    config.unlink()
                    self.assertNotEqual(run(host, workspace, True).returncode, 0)
                    config.write_bytes(original_config)
                    result = run(host, workspace, True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(config.read_bytes(), original_config)
                    self.assertEqual(custom.read_text(), "keep")
                    self.assertEqual((skill / names[0]).stat().st_mode & 0o777, 0o640)
                    for name in names:
                        self.assertEqual((skill / name).read_bytes(), (source / name).read_bytes())
                    before = {p: p.stat().st_mtime_ns for p in [*(skill / n for n in names), locator, config]}
                    self.assertEqual(run(host, workspace, True).returncode, 0)
                    self.assertEqual(before, {p: p.stat().st_mtime_ns for p in before})

    def test_runtime_path_with_spaces(self):
        with tempfile.TemporaryDirectory() as temp:
            runtime = Path(temp) / "runtime with spaces"
            for directory in ("scripts", "src", "catalog", "runtime-skills/oh-my-science"):
                shutil.copytree(ROOT / directory, runtime / directory)
            workspace = Path(temp) / "workspace with spaces"
            workspace.mkdir()
            result = subprocess.run([sys.executable, str(runtime / "scripts/configure_oh_my_science.py"), "codex", str(workspace)], cwd="/", capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            config = tomllib.loads((workspace / ".codex/config.toml").read_text())
            entry = config["mcp_servers"]["oh-my-science"]
            probe = subprocess.run([entry["command"], *entry["args"]], input='{"jsonrpc":"2.0","id":1,"method":"ping"}\n', text=True, capture_output=True, timeout=30)
            self.assertEqual(json.loads(probe.stdout)["result"], {})

    def test_conflicts_do_not_write_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            (workspace / ".mcp.json").write_text('{"mcpServers":{"oh-my-science":{"command":"other"}}}')
            result = self.setup_host("claude", workspace)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((workspace / ".claude").exists())
            self.assertEqual(json.loads((workspace / ".mcp.json").read_text())["mcpServers"]["oh-my-science"]["command"], "other")

    def test_conflicting_reference_refuses_all_writes(self):
        for name in ("index.json", "route-and-evidence.md"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                workspace = Path(temp)
                reference = workspace / ".claude/skills/oh-my-science/references" / name
                reference.parent.mkdir(parents=True)
                reference.write_bytes(b"custom\r\n")
                result = self.setup_host("claude", workspace)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(reference.read_bytes(), b"custom\r\n")
                self.assertFalse((reference.parent.parent / "SKILL.md").exists())
                self.assertFalse((workspace / ".mcp.json").exists())

    def test_reference_symlink_refused_before_writes(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            skill = workspace / ".claude/skills/oh-my-science"
            skill.mkdir(parents=True)
            (skill / "references").symlink_to(workspace, target_is_directory=True)
            self.assertNotEqual(self.setup_host("claude", workspace).returncode, 0)
            self.assertFalse((skill / "SKILL.md").exists())
            self.assertFalse((workspace / ".mcp.json").exists())

    def test_modified_skill_and_invalid_config_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            self.assertEqual(self.setup_host("codex", workspace).returncode, 0)
            skill = workspace / ".agents/skills/oh-my-science/SKILL.md"
            skill.write_text("custom")
            config = workspace / ".codex/config.toml"
            before = config.read_text()
            self.assertNotEqual(self.setup_host("codex", workspace).returncode, 0)
            self.assertEqual(config.read_text(), before)
            self.assertEqual(skill.read_text(), "custom")


if __name__ == "__main__":
    unittest.main()
