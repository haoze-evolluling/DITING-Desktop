#!/usr/bin/env python3
"""Verify the desktop Rust workspace end to end.

Default: formatting, clippy (warnings are errors) and the Rust test suite of every
workspace crate plus the locked DITING-Engine checkout.

    python rust/verify.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

RUST_DIR = Path(__file__).resolve().parent


def run(label: str, command: list[str], cwd: Path) -> bool:
    print(f"[verify] {label}: {' '.join(command)}", flush=True)
    result = subprocess.run(command, cwd=cwd)
    if result.returncode != 0:
        print(f"[verify] {label}: 失败 (exit {result.returncode})", file=sys.stderr, flush=True)
        return False
    return True


def diting_core_root() -> Path | None:
    result = subprocess.run(
        ["cargo", "metadata", "--format-version", "1", "--locked"],
        cwd=RUST_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if result.returncode != 0:
        print(
            f"[verify] core: 无法解析 DITING-Engine 检出: {result.stderr.strip()}",
            file=sys.stderr,
            flush=True,
        )
        return None
    metadata = json.loads(result.stdout)
    for package in metadata.get("packages", []):
        source = str(package.get("source") or "")
        if package.get("name") == "diting-runtime" and source.startswith(
            "git+https://github.com/haoze-evolluling/DITING-Engine"
        ):
            return Path(package["manifest_path"]).parent.parent
    return None


def main() -> int:
    steps: list[tuple[str, list[str], Path]] = [
        ("fmt", ["cargo", "fmt", "--all", "--check"], RUST_DIR),
        ("clippy", ["cargo", "clippy", "--all-targets", "--", "-D", "warnings"], RUST_DIR),
        ("test", ["cargo", "test"], RUST_DIR),
    ]
    core_root = diting_core_root()
    if core_root is None:
        print("[verify] core: 找不到 DITING-Engine 的 Cargo 检出", file=sys.stderr)
        return 1
    steps.extend(
        [
            ("core-fmt", ["cargo", "fmt", "--all", "--check"], core_root),
            ("core-clippy", ["cargo", "clippy", "--all-targets", "--", "-D", "warnings"], core_root),
            ("core-test", ["cargo", "test", "--workspace"], core_root),
        ]
    )

    failed = [label for label, command, cwd in steps if not run(label, command, cwd)]
    if failed:
        print(f"[verify] 失败步骤: {', '.join(failed)}", file=sys.stderr)
        return 1
    print(f"[verify] 全部通过（{len(steps)} 步）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
