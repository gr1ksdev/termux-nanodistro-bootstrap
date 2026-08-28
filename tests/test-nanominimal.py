#!/usr/bin/env python3
"""Offline structural checks for a nanominimal bootstrap."""

from __future__ import annotations

import sys
import zipfile
from pathlib import Path


def main() -> int:
    archive = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(
        "dist/bootstrap-aarch64-debian-nanominimal.zip"
    )
    with zipfile.ZipFile(archive) as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        backups = {
            "share/bootstrap/debian-aarch64-stable.tar.zst",
            "share/bootstrap/archlinux-aarch64-stable.tar.zst",
        }
        present_backups = backups & names
        required = {
            "SYMLINKS.txt", "bin/dash", "bin/login", "bin/proot", "bin/tar",
            "bin/zstd", "libexec/proot/loader",
        }
        forbidden = {"bin/bash", "bin/pkg", "bin/proot-distro", "etc/profile"}
        assert required <= names, f"missing: {sorted(required - names)}"
        assert len(present_backups) == 1, f"expected one rootfs backup: {present_backups}"
        assert not (forbidden & names), f"unexpected: {sorted(forbidden & names)}"
        assert len(names) == 96, f"expected 96 members, found {len(names)}"
        login = zf.read("bin/login")
        assert b"--rootfs=$NANO_ROOTFS" in login
        assert b"proot-distro" not in login
        second_stage = (
            "etc/termux/termux-bootstrap/second-stage/"
            "termux-bootstrap-second-stage.sh"
        )
        assert zf.read(second_stage).endswith(b"exit 0\n")
    print(f"PASS: {archive} has the restored 96-member nanominimal layout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
