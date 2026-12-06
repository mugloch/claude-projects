#!/usr/bin/env python3
"""
Pull the Max patches (text) out of a Max collective (.mxf) file, leaving the audio behind.

Usage (Mac Terminal or Windows Command Prompt):
    python3 extract-max-patches.py path/to/echome_pc.mxf

It creates a folder "echome_patches" in the current folder containing:
  - patch_001.maxpat, patch_002.maxpat, ...  every patch found
  - names.txt   file names mentioned inside the collective (patches, scripts, sounds)
  - report.txt  a summary
Nothing in the original file is changed.
"""
import mmap
import os
import re
import sys

MAX_PATCH_BYTES = 50 * 1024 * 1024  # stop if a "patch" runs longer than 50 MB


def match_braces(buf, start):
    """Return the index just past the JSON object starting at buf[start] == '{', or -1."""
    depth = 0
    in_str = False
    esc = False
    end_limit = min(len(buf), start + MAX_PATCH_BYTES)
    i = start
    while i < end_limit:
        c = buf[i]
        if in_str:
            if esc:
                esc = False
            elif c == 0x5C:      # backslash
                esc = True
            elif c == 0x22:      # quote
                in_str = False
        else:
            if c == 0x22:
                in_str = True
            elif c == 0x7B:      # {
                depth += 1
            elif c == 0x7D:      # }
                depth -= 1
                if depth == 0:
                    return i + 1
            elif c == 0:         # binary data: not a text patch
                return -1
        i += 1
    return -1


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    src = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "echome_patches"
    os.makedirs(out, exist_ok=True)

    with open(src, "rb") as f:
        buf = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        size = len(buf)
        print(f"Scanning {src} ({size / 1e6:.0f} MB)...")

        # 1) whole patches: JSON objects that begin with {"patcher" : {
        start_re = re.compile(rb'\{\s*"patcher"\s*:\s*\{')
        found, skipped, pos = 0, 0, 0
        while True:
            m = start_re.search(buf, pos)
            if not m:
                break
            s = m.start()
            e = match_braces(buf, s)
            if e == -1:
                skipped += 1
                pos = m.end()
                continue
            found += 1
            with open(os.path.join(out, f"patch_{found:03d}.maxpat"), "wb") as p:
                p.write(buf[s:e])
            pos = e  # nested subpatchers stay inside their parent file

        # 2) file names mentioned anywhere (helps identify the patches)
        name_re = re.compile(rb'[A-Za-z0-9_\-. ]{1,80}\.(?:maxpat|maxhelp|js|json|coll|txt|gendsp|wav|aif|aiff|mp3)')
        names = sorted({n.decode("latin-1").strip() for n in name_re.findall(buf)})
        with open(os.path.join(out, "names.txt"), "w", encoding="utf-8") as nf:
            nf.write("\n".join(names))

        patcher_mentions = len(re.findall(rb'"patcher"', buf))
        buf.close()

    report = (
        f"Source: {src} ({size / 1e6:.0f} MB)\n"
        f"Patches extracted: {found}\n"
        f"Patch starts that weren't plain text (skipped): {skipped}\n"
        f'Mentions of "patcher": {patcher_mentions}\n'
        f"File names found: {len(names)}\n"
    )
    if found == 0:
        report += ("\nNo plain-text patches found. The collective may store them compressed.\n"
                   "Please send report.txt and names.txt anyway; they still help.\n")
    with open(os.path.join(out, "report.txt"), "w", encoding="utf-8") as r:
        r.write(report)
    print(report)
    print(f"Done. Results are in the '{out}' folder. Zip it and upload it.")


if __name__ == "__main__":
    main()
