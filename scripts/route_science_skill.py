#!/usr/bin/env python3
"""Resolve a science capability to one audited, project-relative SKILL.md.

Prints JSON with capability, provider, skill_id, revision (null for core) and
skill_path (relative to the project root, not the working directory). Nothing is
executed, installed, retrieved or written.

core (default) is the active catalog entry cx-pubmed-search. gdm is a reviewed
exception for one skill excluded from the catalog: it permits reading only the
returned SKILL.md as guidance. Its setup steps, helpers, references and commands
are not approved; retrieval still uses the core read-only PubMed tool, so gdm is
refused whenever core is. Routing never falls back to another provider.
"""

from __future__ import annotations

import argparse
import json
import os
import stat
import sys
from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.dont_write_bytecode = True  # the imports below must not leave caches behind

from codex_science.catalog import load_inventory, load_sources, source_content_digest  # noqa: E402


CAPABILITY = "literature.pubmed"
PROVIDERS = ("core", "gdm")

CORE_SKILL_ID = "cx-pubmed-search"
CORE_SOURCE_KEY = "cx"
CORE_RECORD_PATH = "authored-skills/pubmed-search"

# Reviewed values. A vendor update must be re-reviewed and changed here too.
GDM_SKILL_ID = "gdm-pubmed-database"
GDM_SOURCE = {
    "key": "gdm",
    "repository": "https://github.com/google-deepmind/science-skills",
    "commit": "0b42509800f49e6eb7809505d96e20a890ef99bd",
    "content_sha256": "74444bcb6ef6ea163f6c1cc55c1be3dd7936b46ccdebab88fbcb902e3899f947",
    "catalog_path": "vendor/gdm-science-skills/skills",
    "kind": "vendored",
}
GDM_TREE_PATH = "vendor/gdm-science-skills"
GDM_RECORD_PATH = f"{GDM_SOURCE['catalog_path']}/pubmed_database"
GDM_SKILL_SHA256 = "f1f4a89fb2b7be808db1352405a09858f049d5b5c2c12aec44cffcdac844d4e8"


def _safe_path(root: Path, relative: str, *, directory: bool = False) -> Path:
    """Return root/relative only if no component below root is linked or special."""
    path = root
    parts = relative.split("/")
    for index, part in enumerate(parts):
        path = path / part
        # lstat, not resolve(): newer Pythons resolve symlink loops without raising.
        try:
            mode = os.lstat(path).st_mode
        except OSError as error:
            raise ValueError(f"missing or unreadable approved path: {relative}: {error.strerror}") from error
        if stat.S_ISLNK(mode):
            raise ValueError(f"symlink in approved path: {relative}")
        wants_directory = directory or index < len(parts) - 1
        if not (stat.S_ISDIR(mode) if wants_directory else stat.S_ISREG(mode)):
            raise ValueError(f"unexpected file type in approved path: {relative}")
    return path


def _require_pinned_source(entries: list[dict], origin: str) -> None:
    matches = [entry for entry in entries if entry.get("key") == GDM_SOURCE["key"]]
    if len(matches) != 1 or any(matches[0].get(key) != value for key, value in GDM_SOURCE.items()):
        raise ValueError(f"gdm source in {origin} does not match the reviewed pin")


def resolve_route(capability: str, provider: str = "core", *, root: Path = ROOT) -> dict[str, str | None]:
    if capability != CAPABILITY:
        raise ValueError(f"unknown capability {capability!r}; supported: {CAPABILITY}")
    if provider not in PROVIDERS:
        raise ValueError(f"unknown provider {provider!r}; supported: {', '.join(PROVIDERS)}")
    root = root.resolve()
    inventory = load_inventory(_safe_path(root, "catalog/inventory.json"))

    core = [item for item in inventory["skills"] if item.get("name") == CORE_SKILL_ID]
    if len(core) != 1 or any(
        core[0].get(key) != value
        for key, value in (("status", "active"), ("source", CORE_SOURCE_KEY), ("path", CORE_RECORD_PATH))
    ):
        raise ValueError(f"{CORE_SKILL_ID} is not a single active audited inventory entry")
    skill_path = f"{CORE_RECORD_PATH}/SKILL.md"
    _safe_path(root, skill_path)
    skill_id, revision = CORE_SKILL_ID, None

    if provider == "gdm":
        # The exception covers a skill absent from the inventory, never a rejected one.
        if any(
            (item.get("name") == GDM_SKILL_ID or item.get("path") == GDM_RECORD_PATH)
            and item.get("status") != "active"
            for item in inventory["skills"]
        ):
            raise ValueError(f"{GDM_SKILL_ID} is inactive in the inventory")
        _require_pinned_source(load_sources(_safe_path(root, "catalog/sources.json")), "catalog/sources.json")
        _require_pinned_source(inventory.get("sources", []), "catalog/inventory.json")
        skill_path = f"{GDM_RECORD_PATH}/SKILL.md"
        approved = _safe_path(root, skill_path)
        tree = _safe_path(root, GDM_TREE_PATH, directory=True)
        if sha256(approved.read_bytes()).hexdigest() != GDM_SKILL_SHA256:
            raise ValueError(f"{skill_path} does not match the reviewed content digest")
        if source_content_digest(tree) != GDM_SOURCE["content_sha256"]:
            raise ValueError("gdm vendored tree does not match the reviewed content digest")
        skill_id, revision = GDM_SKILL_ID, GDM_SOURCE["commit"]

    return {
        "capability": capability,
        "provider": provider,
        "skill_id": skill_id,
        "revision": revision,
        "skill_path": skill_path,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("capability", help=f"capability to route; supported: {CAPABILITY}")
    parser.add_argument("--provider", default="core", help="core (default) or gdm (guidance-only upstream SKILL.md)")
    args = parser.parse_args()
    print(json.dumps(resolve_route(args.capability, args.provider), indent=2, sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, RecursionError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1)
