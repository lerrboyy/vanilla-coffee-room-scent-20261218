#!/usr/bin/env python3
"""Write the vanilla-coffee room scent recipe to /output/entry.txt.

Stdlib only, deterministic. The recipe text is fixed; this program
validates it against the gate (UTF-8, 1-800 characters, non-blank)
and writes it atomically with mode 0o644.
"""

import os
import stat
import sys
import tempfile

ENTRY = """Toasted-Rice Vanilla-Coffee Room Scent
Need: 3 tbsp short-grain rice; 2 tbsp coffee beans, cracked; 1 vanilla pod, split, seeds out; 1 tsp dark brown sugar; 1 strip orange peel, pith trimmed; 1 cardamom pod, bruised; 1/8 tsp salt; 750 ml water.
1. Toast rice dry, medium heat, 4 min, stirred, till golden/nutty.
2. Add coffee 60 sec, fragrant, never smoking: cracked beans perfume, no bitter bite.
3. Off heat, add vanilla pod+seeds, sugar, orange, cardamom, salt.
4. Add water, cover, steep 10 min; vanilla infuses unscorched.
5. Simmer uncovered, lowest heat, 20 min, attended; top up to refresh.
Scent: vanilla custard over espresso, toasted pastry beneath, hint of orange/cardamom - hotel-lounge luxury, balanced, never syrupy. Room scent only, never on skin; discard after.
"""

REQUIRED = (
    "vanilla", "coffee", "rice", "tbsp", "tsp", "ml",
    "1.", "2.", "3.", "4.", "5.", "Scent:", "Room scent only",
    "never on skin",
)
FORBIDDEN = ("alcohol", "vodka", "ethanol", "apply to skin", "rub on")


def validate(text: str) -> bytes:
    data = text.encode("utf-8")
    if not 1 <= len(text) <= 800:
        raise ValueError(f"entry length {len(text)} outside 1-800 chars")
    if not text.strip():
        raise ValueError("entry is only white space")
    for token in REQUIRED:
        if token not in text:
            raise ValueError(f"entry missing required element: {token}")
    lowered = text.lower()
    for token in FORBIDDEN:
        if token in lowered:
            raise ValueError(f"entry contains unsafe element: {token}")
    if data.decode("utf-8") != text:
        raise ValueError("entry does not round-trip as UTF-8")
    return data


def main() -> int:
    data = validate(ENTRY)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, os.path.join(out_dir, "entry.txt"))
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    # Read back and verify bytes and mode.
    final = os.path.join(out_dir, "entry.txt")
    with open(final, "rb") as fh:
        if fh.read() != data:
            raise RuntimeError("read-back bytes differ from entry")
    mode = stat.S_IMODE(os.stat(final).st_mode)
    if mode != 0o644:
        raise RuntimeError(f"entry.txt mode {oct(mode)} != 0o644")
    print(f"wrote {final}: {len(ENTRY)} chars, {len(data)} bytes, mode 0o644")
    return 0


if __name__ == "__main__":
    sys.exit(main())
