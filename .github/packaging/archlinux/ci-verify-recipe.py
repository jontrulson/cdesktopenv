#!/usr/bin/env python3
"""Prepare and independently verify the CI copy of the AUR recipe."""
import argparse
import re
import sys
from pathlib import Path

ASSIGNMENT = re.compile(rb"^(pkgver|pkgrel)=(.*)$", re.M)
VALUES = {
    b"pkgver": re.compile(rb"[A-Za-z0-9._+~]+"),
    b"pkgrel": re.compile(rb"[0-9]+(?:\.[0-9]+)?"),
}


def ci_recipe(original: bytes, subdir: str) -> bytes:
    if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.+-]*", subdir):
        raise ValueError("Invalid desktop source directory")

    # Keep normal tag-based versions. Without a reachable tag Git uses the
    # abbreviated commit ID, so the mirror never needs synthetic tags.
    recipe, count = re.subn(
        rb"(?m)^([ \t]+git describe --long --tags)(?: --always)?(?= \| sed )",
        rb"\1 --always", original,
    )
    if count != 1 or b'cd "$srcdir/code/cde"' not in recipe:
        raise ValueError("Unexpected AUR source layout or pkgver command")
    # Only rewrite the desktop path component, including the xinetd files.
    return re.sub(rb'\$srcdir/code/cde(?=["/])', b"$srcdir/code/" + subdir.encode(), recipe)


def normalize(data: bytes) -> bytes:
    seen = {key: 0 for key in VALUES}

    def assignment(match: re.Match[bytes]) -> bytes:
        key, value = match.groups()
        seen[key] += 1
        # Allow literal quotes, but reject shell expansion and commands.
        if len(value) >= 2 and value[:1] in (b"'", b'"') and value[-1:] == value[:1]:
            value = value[1:-1]
        if VALUES[key].fullmatch(value) is None:
            raise ValueError(f"Nonliteral {key.decode()} assignment in AUR recipe")
        return key + b"=<native-makepkg-version>"

    result = ASSIGNMENT.sub(assignment, data)
    if any(count != 1 for count in seen.values()):
        raise ValueError("Expected exactly one plain pkgver and pkgrel assignment")
    return result


def verify(original: bytes, working: bytes) -> None:
    if normalize(original) != normalize(working):
        raise ValueError("AUR recipe changed beyond native pkgver/pkgrel metadata")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subdir", required=True)
    parser.add_argument("original", type=Path)
    parser.add_argument("working", type=Path, nargs="?", help="Verify this file instead of printing the CI recipe")
    args = parser.parse_args()
    try:
        expected = ci_recipe(args.original.read_bytes(), args.subdir)
        if args.working is None:
            sys.stdout.buffer.write(expected)
        else:
            verify(expected, args.working.read_bytes())
    except (OSError, ValueError) as error:
        raise SystemExit(f"FATAL: {error}")
