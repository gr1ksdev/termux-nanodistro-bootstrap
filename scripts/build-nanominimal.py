#!/usr/bin/env python3
"""Build the Debian-only nanominimal bootstrap from a Termux bootstrap ZIP."""

from __future__ import annotations

import argparse
import hashlib
import os
import stat
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
LOGIN = ROOT / "overlay/bin/login"
SECOND_STAGE = (
    ROOT / "overlay/etc/termux/termux-bootstrap/second-stage/"
    "termux-bootstrap-second-stage.sh"
)
DEFAULT_BACKUP_NAME = "share/bootstrap/debian-aarch64-stable.tar.zst"
DEFAULT_PREFIX = "/data/data/com.termux/files/usr"

BINARIES = {
    "attr", "chacl", "dash", "getfacl", "getfattr", "pcre2-config", "proot",
    "setfacl", "setfattr", "tar", "termux-chroot", "zstd", "zstdgrep", "zstdless",
}
LIBRARIES = {
    "libacl.so", "libandroid-glob.so", "libandroid-selinux.so",
    "libandroid-shmem.so", "libattr.so", "libcharset.so", "libiconv.so",
    "liblzma.so.5.8.3", "libpcre2-16.so", "libpcre2-32.so", "libpcre2-8.so",
    "libpcre2-posix.so", "libtalloc.so.2.4.3", "libz.so.1.3.2",
    "libzstd.so.1.5.7",
}
PKGCONFIG = {
    "libacl.pc", "libattr.pc", "liblzma.pc", "libpcre2-16.pc",
    "libpcre2-32.pc", "libpcre2-8.pc", "libpcre2-posix.pc", "libzstd.pc",
    "talloc.pc", "zlib.pc",
}
INCLUDE_ROOTS = {
    "glob.h", "iconv.h", "libcharset.h", "localcharset.h", "lzma.h",
    "pcre2.h", "pcre2posix.h", "talloc.h", "zconf.h", "zdict.h", "zlib.h",
    "zstd.h", "zstd_errors.h",
}
SYMLINKS = """zstd←./bin/unzstd
zstd←./bin/zstdcat
zstd←./bin/zstdmt
dash←./bin/sh
libz.so.1.3.2←./lib/libz.so
libz.so.1.3.2←./lib/libz.so.1
liblzma.so.5.8.3←./lib/liblzma.so
liblzma.so.5.8.3←./lib/liblzma.so.5
libzstd.so.1←./lib/libzstd.so
libzstd.so.1.5.7←./lib/libzstd.so.1
libtalloc.so.2.4.3←./lib/libtalloc.so
libtalloc.so.2.4.3←./lib/libtalloc.so.2
"""


def keep(name: str) -> bool:
    if name == "etc/xattr.conf":
        return True
    if name.startswith("bin/"):
        return name.removeprefix("bin/") in BINARIES
    if name.startswith("include/"):
        rest = name.removeprefix("include/")
        return rest in INCLUDE_ROOTS or rest.split("/", 1)[0] in {
            "acl", "attr", "lzma", "selinux", "sys"
        }
    if name.startswith("lib/"):
        rest = name.removeprefix("lib/")
        return (
            rest in LIBRARIES
            or rest.startswith("cmake/zstd/")
            or (
                rest.startswith("pkgconfig/")
                and rest.removeprefix("pkgconfig/") in PKGCONFIG
            )
        )
    return name in {
        "libexec/rmt", "libexec/proot/loader", "libexec/proot/loader32",
        "share/info/tar.info", "share/info/tar.info-1", "share/info/tar.info-2",
        "share/info/tar.info-3",
    }


def write_file(zf: zipfile.ZipFile, source: Path, name: str, mode: int) -> None:
    info = zipfile.ZipInfo.from_file(source, arcname=name)
    info.create_system = 3
    info.external_attr = (stat.S_IFREG | mode) << 16
    info.compress_type = zipfile.ZIP_STORED if source.suffix == ".zst" else zipfile.ZIP_DEFLATED
    with source.open("rb") as src, zf.open(info, "w") as dst:
        while chunk := src.read(1024 * 1024):
            dst.write(chunk)


def customized_script(source: Path, prefix: str) -> bytes:
    """Rewrite the legacy Termux prefix in a text overlay script."""
    return source.read_text().replace(DEFAULT_PREFIX, prefix).encode()


def login_script(container: str, distribution: str, backup_name: str, prefix: str) -> bytes:
    """Derive a distro-specific login while preserving the Debian source."""
    data = LOGIN.read_text().replace(DEFAULT_PREFIX, prefix)
    if container == "debian" and distribution == "Debian" and backup_name == DEFAULT_BACKUP_NAME:
        return data.encode()
    return (
        data.replace("Direct Debian login", f"Direct {distribution} login")
        .replace('NANO_STATE="$NANO_PREFIX/var/lib/debian-nano"',
                 f'NANO_STATE="$NANO_PREFIX/var/lib/{container}-nano"')
        .replace('NANO_ROOTFS="$NANO_STATE/debian/rootfs"',
                 f'NANO_ROOTFS="$NANO_STATE/{container}/rootfs"')
        .replace('NANO_BACKUP="$NANO_PREFIX/share/bootstrap/debian-aarch64-stable.tar.zst"',
                 f'NANO_BACKUP="$NANO_PREFIX/{backup_name}"')
        .replace("Debian backup", f"{distribution} backup")
        .replace("Debian extraction", f"{distribution} extraction")
        .replace("bundled Debian environment", f"bundled {distribution} environment")
        .replace("Debian allocates", f"{distribution} allocates")
        .replace("Debian's group", f"{distribution}'s group")
        .replace("TERMUX_DEBIAN_AUTOLOGIN", "TERMUX_ARCHLINUX_AUTOLOGIN")
        .replace(".disable-debian-autologin", ".disable-archlinux-autologin")
        .encode()
    )


def write_data(zf: zipfile.ZipFile, data: bytes, name: str, mode: int) -> None:
    info = zipfile.ZipInfo(name)
    info.create_system = 3
    info.external_attr = (stat.S_IFREG | mode) << 16
    info.compress_type = zipfile.ZIP_DEFLATED
    zf.writestr(info, data)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path, help="Termux ultraminimal bootstrap ZIP")
    parser.add_argument("backup", type=Path, help="proot-distro rootfs backup (.tar.zst)")
    parser.add_argument("output", type=Path)
    parser.add_argument("--container", default="debian", help="top-level name in the backup")
    parser.add_argument("--distribution", default="Debian", help="display name used in messages")
    parser.add_argument(
        "--backup-name",
        default=DEFAULT_BACKUP_NAME,
        help="path of the embedded backup inside the bootstrap",
    )
    parser.add_argument(
        "--prefix",
        default=DEFAULT_PREFIX,
        help="absolute application prefix embedded in scripts",
    )
    args = parser.parse_args()
    for path in (args.source, args.backup, LOGIN, SECOND_STAGE):
        if not path.is_file():
            parser.error(f"file not found: {path}")
    if args.output.resolve() == args.source.resolve():
        parser.error("output must differ from source")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{args.output.name}.", dir=args.output.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with zipfile.ZipFile(args.source) as src, zipfile.ZipFile(tmp, "w", allowZip64=True) as dst:
            for info in src.infolist():
                if not info.is_dir() and keep(info.filename):
                    dst.writestr(info, src.read(info.filename))
            symlinks = zipfile.ZipInfo("SYMLINKS.txt")
            symlinks.compress_type = zipfile.ZIP_DEFLATED
            symlinks.external_attr = (stat.S_IFREG | 0o600) << 16
            dst.writestr(symlinks, SYMLINKS.encode())
            write_data(
                dst,
                customized_script(SECOND_STAGE, args.prefix),
                "etc/termux/termux-bootstrap/second-stage/termux-bootstrap-second-stage.sh",
                0o755,
            )
            write_data(
                dst,
                login_script(args.container, args.distribution, args.backup_name, args.prefix),
                "bin/login",
                0o755,
            )
            write_file(dst, args.backup, args.backup_name, 0o600)

        with zipfile.ZipFile(tmp) as result:
            bad = result.testzip()
            if bad:
                raise RuntimeError(f"corrupt ZIP member: {bad}")
            names = set(result.namelist())
            required = {"SYMLINKS.txt", "bin/login", args.backup_name}
            if not required <= names:
                raise RuntimeError("required nanominimal members are missing")
        os.replace(tmp, args.output)
        args.output.chmod(0o644)
        digest = hashlib.sha256(args.output.read_bytes()).hexdigest()
        print(f"{digest}  {args.output.name}")
        return 0
    finally:
        tmp.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
