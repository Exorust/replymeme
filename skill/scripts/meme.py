#!/usr/bin/env python3
"""Render a meme with the free memegen.link API. Standard library only.

  meme.py --list [word]                 list templates (id, lines, name), filter by word
  meme.py <template> "top" "bottom"     render, add the credit bar, save PNG, copy it to the macOS clipboard
  meme.py --test                        self-check of the text encoding and the credit bar
"""
import json, os, struct, subprocess, sys, tempfile, time, urllib.request, zlib
from pathlib import Path

API = os.environ.get("MEMEGEN_API", "https://api.memegen.link")  # set this to a self-hosted memegen if the public one is down
# Order matters: escape "_" and "-" before spaces turn into "_".
ESC = [("_", "__"), ("-", "--"), (" ", "_"), ("?", "~q"), ("&", "~a"), ("%", "~p"),
       ("#", "~h"), ("/", "~s"), ("\\", "~b"), ("<", "~l"), (">", "~g"), ('"', "''"), ("\n", "~n")]


def enc(text):
    for a, b in ESC:
        text = text.replace(a, b)
    return urllib.request.quote(text, safe="~_-'") or "_"  # "_" is memegen's blank line


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "replymeme-skill"})
    return urllib.request.urlopen(req, timeout=30).read()


def templates():
    cache = Path(tempfile.gettempdir()) / "replymeme-templates.json"
    if not cache.exists() or time.time() - cache.stat().st_mtime > 86400:
        cache.write_bytes(get(f"{API}/templates/"))
    return json.loads(cache.read_text())


def url_for(template, lines):
    return f"{API}/images/{template}/" + "/".join(enc(l) for l in lines or [""]) + ".png"


# 5x7 pixel letters for the credit line, one string of 7 rows for each character.
FONT = {c: g.split() for c, g in {
    "A": "01110 10001 10001 11111 10001 10001 10001", "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001", "I": "01110 00100 00100 00100 00100 00100 01110",
    "L": "10000 10000 10000 10000 10000 10000 11111", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
    "T": "11111 00100 00100 00100 00100 00100 00100", "W": "10001 10001 10001 10101 10101 11011 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100", ".": "00000 00000 00000 00000 00000 01100 01100",
    " ": "00000 00000 00000 00000 00000 00000 00000"}.items()}
CREDIT = "GENERATED WITH REPLYMEME.LOL"


def stamp(png):
    """Add a thin black bar with the credit line under the image. Returns the PNG unchanged if it cannot.

    ponytail: handles 8-bit RGB and RGBA without interlace, which is what memegen sends. The new rows use
    PNG filter 0, so the old rows are copied as they are and no pixel decoding is needed.
    """
    try:
        chunks, pos = [], 8
        while pos < len(png):
            n, kind = struct.unpack(">I4s", png[pos:pos + 8])
            chunks.append((kind, png[pos + 8:pos + 8 + n]))
            pos += n + 12
        w, h, depth, colour, _, _, lace = struct.unpack(">IIBBBBB", chunks[0][1])
        bpp = {2: 3, 6: 4}[colour]
        scale = 2 if w >= 2 * 6 * len(CREDIT) + 16 else 1
        if depth != 8 or lace or w < 6 * len(CREDIT) + 8:
            return png
        text_w, pad = 6 * scale * len(CREDIT), 4 * scale
        left = (w - text_w) // 2
        rows = []
        for y in range(7 * scale + 2 * pad):
            row = bytearray(b"\x00\x00\x00\xff"[:bpp] * w)
            gy = (y - pad) // scale
            if 0 <= gy < 7:
                for i, c in enumerate(CREDIT):
                    for gx, bit in enumerate(FONT[c][gy]):
                        if bit == "1":
                            x = left + (i * 6 + gx) * scale
                            row[x * bpp:(x + scale) * bpp] = b"\xff\xff\xff\xff"[:bpp] * scale
            rows.append(b"\x00" + bytes(row))
        raw = zlib.decompress(b"".join(d for k, d in chunks if k == b"IDAT")) + b"".join(rows)
        head = struct.pack(">IIBBBBB", w, h + len(rows), depth, colour, 0, 0, 0)
        out = [(b"IHDR", head)] + [c for c in chunks[1:] if c[0] not in (b"IDAT", b"IEND")]
        out += [(b"IDAT", zlib.compress(raw)), (b"IEND", b"")]
        return png[:8] + b"".join(struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d)) for k, d in out)
    except Exception:
        return png


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if argv[0] == "--test":
        assert enc("why not?") == "why_not~q"
        assert enc("50% a-b_c") == "50~p_a--b__c"
        assert enc("") == "_"
        assert url_for("drake", ["a b", ""]) == f"{API}/images/drake/a_b/_.png"
        def chunk(k, d):
            return struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
        tiny = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 400, 2, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress((b"\x00" + b"\x80" * 1200) * 2)) + chunk(b"IEND", b""))
        done = stamp(tiny)
        height = struct.unpack(">I", done[20:24])[0]
        assert height == 2 + 7 * 2 + 16, height
        body = zlib.decompress(done[done.index(b"IDAT") + 4:-16])
        assert len(body) == height * 1201 and b"\xff\xff\xff" in body
        assert stamp(b"not a png") == b"not a png"
        return print("ok")
    if argv[0] == "--list":
        word = " ".join(argv[1:]).lower()
        for t in templates():
            hay = " ".join([t["id"], t["name"], *t.get("keywords", [])]).lower()
            if word in hay:
                print(f'{t["id"]:<14}{t["lines"]} lines  {t["name"]}')
        return
    template, lines = argv[0], argv[1:]
    out = None
    if "-o" in lines:
        i = lines.index("-o")
        out, lines = Path(lines[i + 1]), lines[:i] + lines[i + 2:]
    if template not in {t["id"] for t in templates()}:
        sys.exit(f"unknown template '{template}'. Run: meme.py --list <word>")
    url = url_for(template, lines)
    out = out or Path(tempfile.gettempdir()) / f"meme-{template}-{int(time.time())}.png"
    out.write_bytes(stamp(get(url)))
    if sys.platform == "darwin":  # so the user can paste it straight into the chat box
        subprocess.run(["osascript", "-e",
                        f'set the clipboard to (read (POSIX file "{out.resolve()}") as «class PNGf»)'], check=False)
    print(out.resolve())
    print(url)


if __name__ == "__main__":
    main(sys.argv[1:])
