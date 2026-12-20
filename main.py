"""Fastest run-length encoder.

Reads the single /input/<id>.in file (one line of lowercase letters)
and writes its run-length encoding to /output/<id>.out, e.g. the line
aaabbc becomes a3b2c1.  MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override
the directories when set (the local grader hands them over that way).

Two paths, chosen by a cheap C-level scan for a doubled letter:

* No letter repeats adjacently, so every run has length 1 and the
  encoding is just the input interleaved with "1" bytes, built with
  two slice assignments.
* Otherwise itertools.groupby (C) finds the runs and a prebuilt
  table maps (letter, run length) straight to its output bytes, so
  the per-run Python work is one list build, one len and one index.
"""

import os


def encode(s):
    if not s:
        return b""
    present = [c for c in range(97, 123) if c in s]

    for c in present:
        if bytes((c, c)) in s:
            break
    else:
        buf = bytearray(2 * len(s))
        buf[0::2] = s
        buf[1::2] = b"1" * len(s)
        return bytes(buf)

    from itertools import groupby

    count_bytes = [str(i).encode() for i in range(64)]
    table = [None] * 123
    for c in present:
        table[c] = [bytes((c,)) + x for x in count_bytes]

    # The table covers run lengths below 64; only inputs holding a
    # run that long need the per-run length check and fallback.
    for c in present:
        if bytes((c,)) * 64 in s:
            return b"".join(
                table[k][n]
                if (n := len(list(g))) < 64
                else bytes((k,)) + str(n).encode()
                for k, g in groupby(s)
            )
    return b"".join(table[k][len(list(g))] for k, g in groupby(s))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = [f for f in os.listdir(in_dir) if f.endswith(".in")][0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read().rstrip(b"\r\n")
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
        fh.write(encode(data) + b"\n")


if __name__ == "__main__":
    main()
