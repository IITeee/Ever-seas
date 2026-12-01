#!/usr/bin/env python3
"""Decode site/assets/*.b64 into the screenshot files used by the site."""
from __future__ import annotations

import base64
import re
from collections import defaultdict
from pathlib import Path


def main() -> None:
    assets = Path(__file__).resolve().parent / "assets"
    files = sorted(assets.glob("*.b64"))
    if not files:
        raise SystemExit(f"No .b64 screenshot files found in {assets}")

    part_re = re.compile(r"^(?P<stem>.+)\.part(?P<n>\d+)\.b64$")
    groups: dict[str, list[Path]] = defaultdict(list)
    singles: list[Path] = []
    for src in files:
        m = part_re.match(src.name)
        if m:
            groups[m.group("stem")].append(src)
        else:
            singles.append(src)

    for src in singles:
        dest = src.with_name(src.name[: -len(".b64")])
        dest.write_bytes(base64.b64decode(src.read_text(encoding="ascii")))
        print(f"wrote {dest.name}")

    for stem, parts in groups.items():
        parts = sorted(parts, key=lambda p: part_re.match(p.name).group("n"))
        payload = "".join(p.read_text(encoding="ascii") for p in parts)
        dest = assets / stem
        dest.write_bytes(base64.b64decode(payload))
        print(f"wrote {dest.name} from {len(parts)} parts")


if __name__ == "__main__":
    main()
