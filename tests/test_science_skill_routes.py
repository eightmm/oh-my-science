import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts" / "route_science_skill.py"
CORE_DIR = "authored-skills/pubmed-search"
TREE = "vendor/gdm-science-skills"
GDM_DIR = f"{TREE}/skills/pubmed_database"
GDM_SKILL = f"{GDM_DIR}/SKILL.md"
COMMIT = "0b42509800f49e6eb7809505d96e20a890ef99bd"
CAPABILITY = "literature.pubmed"
NEW_ROUTES = {
    "literature.review": ("cx-literature-review", "authored-skills/literature-review"),
    "manuscript.prepare": ("cx-write-scientific-manuscript", "authored-skills/write-scientific-manuscript"),
}

_previous = sys.dont_write_bytecode
resolve_route = runpy.run_path(str(CLI))["resolve_route"]
sys.dont_write_bytecode = _previous


def run_cli(cwd: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args], cwd=cwd, capture_output=True, text=True, timeout=60,
    )


class RouteCliTest(unittest.TestCase):
    def test_new_core_routes_and_gdm_refusal(self) -> None:
        with tempfile.TemporaryDirectory() as cwd:
            for capability, (skill_id, directory) in NEW_ROUTES.items():
                with self.subTest(capability=capability):
                    result = run_cli(cwd, capability)
                    explicit = run_cli(cwd, capability, "--provider", "core")
                    self.assertEqual(0, result.returncode, result.stderr)
                    self.assertEqual(result.stdout, explicit.stdout)
                    self.assertEqual({
                        "capability": capability, "provider": "core", "skill_id": skill_id,
                        "revision": None, "skill_path": f"{directory}/SKILL.md",
                    }, json.loads(result.stdout))
                    refused = run_cli(cwd, capability, "--provider", "gdm")
                    self.assertEqual((1, ""), (refused.returncode, refused.stdout))
                    self.assertIn("not supported", refused.stderr)
                    self.assertNotIn("Traceback", refused.stderr)
            self.assertEqual([], os.listdir(cwd))

    def test_default_is_core_and_cwd_stays_empty(self) -> None:
        with tempfile.TemporaryDirectory() as cwd:
            default = run_cli(cwd, CAPABILITY)
            explicit = run_cli(cwd, CAPABILITY, "--provider", "core")
            self.assertEqual(0, default.returncode, default.stderr)
            self.assertEqual(default.stdout, explicit.stdout)
            self.assertEqual(
                {
                    "capability": CAPABILITY,
                    "provider": "core",
                    "skill_id": "cx-pubmed-search",
                    "revision": None,
                    "skill_path": f"{CORE_DIR}/SKILL.md",
                },
                json.loads(default.stdout),
            )
            self.assertEqual([], os.listdir(cwd))

    def test_gdm_reports_pinned_upstream_identity(self) -> None:
        with tempfile.TemporaryDirectory() as cwd:
            first = run_cli(cwd, CAPABILITY, "--provider", "gdm")
            second = run_cli(cwd, CAPABILITY, "--provider", "gdm")
            self.assertEqual(0, first.returncode, first.stderr)
            self.assertEqual(first.stdout, second.stdout)
            self.assertEqual(
                {
                    "capability": CAPABILITY,
                    "provider": "gdm",
                    "skill_id": "gdm-pubmed-database",
                    "revision": COMMIT,
                    "skill_path": GDM_SKILL,
                },
                json.loads(first.stdout),
            )
            self.assertEqual([], os.listdir(cwd))

    def test_unknown_choices_fail_clearly(self) -> None:
        cases = (
            (["literature.arxiv"], "unknown capability"),
            (["cx-pubmed-search"], "unknown capability"),
            ([CAPABILITY, "--provider", "kdense"], "unknown provider"),
            ([CAPABILITY, "--provider", ""], "unknown provider"),
        )
        with tempfile.TemporaryDirectory() as cwd:
            for args, message in cases:
                with self.subTest(args=args):
                    result = run_cli(cwd, *args)
                    self.assertEqual(1, result.returncode)
                    self.assertEqual("", result.stdout)
                    self.assertIn(message, result.stderr)
                    self.assertNotIn("Traceback", result.stderr)


class RouteRefusalTest(unittest.TestCase):
    def setUp(self) -> None:
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        base = Path(temporary.name)
        self.root = base / "project"
        self.outside = base / "outside"
        self.outside.mkdir()
        (self.root / "catalog").mkdir(parents=True)
        for name in ("inventory.json", "sources.json"):
            shutil.copy(ROOT / "catalog" / name, self.root / "catalog" / name)
        for relative in (CORE_DIR, TREE, *(directory for _, directory in NEW_ROUTES.values())):
            shutil.copytree(
                ROOT / relative, self.root / relative, ignore=shutil.ignore_patterns("__pycache__"),
            )

    def assert_refused(self, message: str, providers: tuple[str, ...] = ("gdm",)) -> None:
        for provider in providers:
            with self.subTest(provider=provider):
                with self.assertRaisesRegex((ValueError, OSError), message):
                    resolve_route(CAPABILITY, provider, root=self.root)

    def edit_json(self, name: str, change) -> None:
        path = self.root / "catalog" / name
        payload = json.loads(path.read_text(encoding="utf-8"))
        change(payload)
        path.write_text(json.dumps(payload), encoding="utf-8")

    def move_outside_and_link(self, relative: str) -> None:
        source = self.root / relative
        target = self.outside / source.name
        shutil.move(source, target)
        source.symlink_to(target, target_is_directory=target.is_dir())

    def test_unmodified_copy_resolves_both_providers(self) -> None:
        for provider in ("core", "gdm"):
            self.assertEqual(provider, resolve_route(CAPABILITY, provider, root=self.root)["provider"])

    def test_new_routes_require_single_active_identity_and_safe_file(self) -> None:
        inventory = self.root / "catalog" / "inventory.json"
        original = inventory.read_bytes()
        for capability, (skill_id, directory) in NEW_ROUTES.items():
            def entry(payload):
                return next(item for item in payload["skills"] if item["name"] == skill_id)

            changes = (
                lambda p: entry(p).update(status="inactive"),
                lambda p: p["skills"].remove(entry(p)),
                lambda p: p["skills"].append(dict(entry(p))),
                lambda p: entry(p).update(path="../outside"),
                lambda p: entry(p).update(source="gdm"),
            )
            for change in changes:
                with self.subTest(capability=capability, change=change):
                    self.edit_json("inventory.json", change)
                    with self.assertRaisesRegex(ValueError, "single active audited inventory entry"):
                        resolve_route(capability, root=self.root)
                    inventory.write_bytes(original)
            skill = self.root / directory / "SKILL.md"
            contents = skill.read_bytes()
            skill.unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                resolve_route(capability, root=self.root)
            skill.mkdir()
            with self.assertRaisesRegex(ValueError, "file type"):
                resolve_route(capability, root=self.root)
            skill.rmdir()
            skill.write_bytes(contents)
            self.move_outside_and_link(f"{directory}/SKILL.md")
            with self.assertRaisesRegex(ValueError, "symlink"):
                resolve_route(capability, root=self.root)
            skill.unlink()
            shutil.move(self.outside / "SKILL.md", skill)

    def test_changed_skill_is_refused(self) -> None:
        with (self.root / GDM_SKILL).open("ab") as handle:
            handle.write(b"\n")
        self.assert_refused("SKILL.md does not match")

    def test_changed_pinned_tree_is_refused(self) -> None:
        for relative in (f"{GDM_DIR}/scripts/pubmed_api.py", f"{TREE}/PROVENANCE.md"):
            with self.subTest(relative=relative):
                path = self.root / relative
                original = path.read_bytes()
                path.write_bytes(original + b"\n")
                self.assert_refused("vendored tree")
                path.write_bytes(original)

    def test_copied_cli_writes_nothing_and_refuses_changed_skill(self) -> None:
        (self.root / "scripts").mkdir()
        cli = shutil.copy(CLI, self.root / "scripts" / CLI.name)
        shutil.copytree(
            ROOT / "src" / "codex_science", self.root / "src" / "codex_science",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        # An inherited setting would hide cache writes by the CLI itself.
        env = {key: value for key, value in os.environ.items()
               if key not in ("PYTHONDONTWRITEBYTECODE", "PYTHONPYCACHEPREFIX")}

        def run() -> subprocess.CompletedProcess:
            return subprocess.run(
                [sys.executable, str(cli), CAPABILITY, "--provider", "gdm"],
                cwd=self.root, env=env, capture_output=True, text=True, timeout=60,
            )

        before = sorted(self.root.rglob("*"))
        accepted = run()
        self.assertEqual(0, accepted.returncode, accepted.stderr)
        self.assertEqual(before, sorted(self.root.rglob("*")))
        with (self.root / GDM_SKILL).open("ab") as handle:
            handle.write(b"\n")
        refused = run()
        self.assertEqual((1, ""), (refused.returncode, refused.stdout))
        self.assertIn("content digest", refused.stderr)
        self.assertEqual(before, sorted(self.root.rglob("*")))

    def test_missing_skill_is_refused(self) -> None:
        (self.root / GDM_SKILL).unlink()
        self.assert_refused("missing")

    def test_missing_core_skill_is_refused(self) -> None:
        (self.root / CORE_DIR / "SKILL.md").unlink()
        self.assert_refused("missing", ("core", "gdm"))

    def test_directory_in_place_of_skill_is_refused(self) -> None:
        (self.root / GDM_SKILL).unlink()
        (self.root / GDM_SKILL).mkdir()
        self.assert_refused("file type")

    def test_linked_skill_is_refused_even_with_identical_content(self) -> None:
        self.move_outside_and_link(GDM_SKILL)
        self.assert_refused("symlink")

    def test_linked_parents_are_refused(self) -> None:
        for relative in ("vendor", TREE, GDM_DIR):
            with self.subTest(relative=relative):
                self.move_outside_and_link(relative)
                self.assert_refused("symlink")
                link = self.root / relative
                target = link.resolve()
                link.unlink()
                shutil.move(target, link)

    def test_linked_tree_descendant_is_refused(self) -> None:
        (self.root / TREE / "extra").symlink_to(self.outside, target_is_directory=True)
        self.assert_refused("Symlink")

    def test_symlink_loop_is_refused(self) -> None:
        skill = self.root / GDM_SKILL
        skill.unlink()
        skill.symlink_to(skill.name)
        self.assert_refused("symlink")

    def test_linked_core_and_catalog_paths_are_refused(self) -> None:
        for relative in (f"{CORE_DIR}/SKILL.md", "catalog/inventory.json"):
            with self.subTest(relative=relative):
                self.move_outside_and_link(relative)
                self.assert_refused("symlink", ("core", "gdm"))

    def test_changed_source_pin_is_refused(self) -> None:
        original = {
            name: (self.root / "catalog" / name).read_bytes()
            for name in ("sources.json", "inventory.json")
        }
        for name, content in original.items():
            for field in ("repository", "commit", "content_sha256", "catalog_path", "kind"):
                with self.subTest(name=name, field=field):
                    def change(payload, field=field):
                        next(s for s in payload["sources"] if s["key"] == "gdm")[field] = "changed"

                    self.edit_json(name, change)
                    self.assert_refused("reviewed pin")
                    (self.root / "catalog" / name).write_bytes(content)

    def test_missing_source_pin_is_refused(self) -> None:
        self.edit_json(
            "sources.json",
            lambda p: p.update(sources=[s for s in p["sources"] if s["key"] != "gdm"]),
        )
        self.assert_refused("reviewed pin")

    def test_unusable_core_entry_is_refused_without_fallback(self) -> None:
        path = self.root / "catalog" / "inventory.json"
        original = path.read_bytes()

        def core(payload):
            return next(s for s in payload["skills"] if s["name"] == "cx-pubmed-search")

        changes = {
            "inactive": lambda p: core(p).update(status="inactive"),
            "removed": lambda p: p["skills"].remove(core(p)),
            "duplicated": lambda p: p["skills"].append(dict(core(p))),
            "redirected": lambda p: core(p).update(path="../outside"),
            "foreign source": lambda p: core(p).update(source="gdm"),
        }
        for label, change in changes.items():
            with self.subTest(label=label):
                self.edit_json("inventory.json", change)
                self.assert_refused("active audited inventory entry", ("core", "gdm"))
                path.write_bytes(original)

    def test_inactive_upstream_record_is_not_bypassed(self) -> None:
        path = self.root / "catalog" / "inventory.json"
        original = path.read_bytes()
        records = (
            {"name": "gdm-pubmed-database", "status": "inactive"},
            {"name": "gdm-renamed", "path": f"{TREE}/skills/pubmed_database", "status": "inactive"},
        )
        for record in records:
            with self.subTest(record=record["name"]):
                self.edit_json("inventory.json", lambda p: p["skills"].append(record))
                self.assert_refused("inactive in the inventory")
                path.write_bytes(original)


if __name__ == "__main__":
    unittest.main()
