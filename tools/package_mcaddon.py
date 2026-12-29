#!/usr/bin/env python3
"""Package the Warchief Village add-on into a Bedrock .mcaddon file."""

from __future__ import annotations

import argparse
import json
import sys
from io import BytesIO
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
if __package__ in (None, ""):
    sys.path.insert(0, str(ROOT))

from tools import pack_badges

VERSION = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["version"]
DEFAULT_OUTPUT = ROOT / "dist" / f"Warchief_Village_Phase_06_{VERSION.replace('.', '-')}.mcaddon"
PACKS = (
    ("behavior_pack", "Warchief_Village_BP"),
    ("resource_pack", "Warchief_Village_RP"),
)
EXCLUDED_SUFFIXES = (".md", ".map")
EXCLUDED_NAMES = {".gitkeep"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a Minecraft Bedrock .mcaddon archive from behavior_pack and resource_pack."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help=f"Output .mcaddon path. Default: {DEFAULT_OUTPUT.relative_to(ROOT)}",
    )
    return parser.parse_args()


def should_include(path: Path) -> bool:
    if path.name in EXCLUDED_NAMES:
        return False
    return not path.name.endswith(EXCLUDED_SUFFIXES)


def read_manifest(pack_path: Path) -> dict:
    manifest_path = pack_path / "manifest.json"

    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing required manifest: {manifest_path.relative_to(ROOT)}")

    return json.loads(manifest_path.read_text(encoding="utf-8"))


def entries(folder):
    from tools.package_phase06 import generate

    root = ROOT / folder
    for path in sorted(root.rglob("*")):
        if path.is_file() and should_include(path):
            yield path.relative_to(root).as_posix(), path.read_bytes()
    if not (root / "pack_icon.png").exists():
        yield "pack_icon.png", pack_badges.icon(pack_badges.WORLD if folder == "behavior_pack" else pack_badges.PATROL)
    if folder == "behavior_pack":
        yield from generate()


def pack_bytes(folder):
    buffer = BytesIO()
    manifest = read_manifest(ROOT / folder)
    if ".".join(map(str, manifest["header"]["version"])) != VERSION:
        raise ValueError(f"Version mismatch in {folder}")
    with ZipFile(buffer, "w") as archive:
        for key, data in entries(folder):
            if key in archive.namelist():
                raise ValueError(f"Duplicate entry {key}")
            if key.endswith(".json"):
                json.loads(data)
            archive.writestr(ZipInfo(key), data, compress_type=ZIP_DEFLATED)
    with ZipFile(buffer) as archive:
        if damaged := archive.testzip():
            raise ValueError(f"Damaged entry {damaged}")
        if folder == "behavior_pack":
            for key in ("scripts/main.js", "scripts/phase05/attacks.js", "scripts/phase06/main.js"):
                if key not in archive.namelist():
                    raise ValueError(f"Missing {key}. Run npm run build.")
    return buffer.getvalue()


def bundle(output):
    # Finish both inner packs before touching the previous QC artifact.
    contents = [(name, pack_bytes(folder)) for folder, name in PACKS]
    with ZipFile(output, "w") as archive:
        for name, data in contents:
            archive.writestr(ZipInfo(name + ".mcpack"), data)
    with ZipFile(output) as archive:
        if archive.testzip() or len(archive.namelist()) != 2:
            raise ValueError("Incomplete Phase 06 archive")


def package(output_path: Path) -> None:
    output_path = ROOT / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    bundle(output_path)
    print(f"Created {output_path} with one Behavior Pack and one Resource Pack.")


def main() -> None:
    args = parse_args()
    package(args.output)


if __name__ == "__main__":
    main()
