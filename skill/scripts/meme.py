#!/usr/bin/env python3
"""Render a meme with the free memegen.link API. Standard library only.

  meme.py --list [word]                 list templates (id, lines, name), filter by word
  meme.py <template> "top" "bottom"     render, save PNG, copy it to the macOS clipboard
  meme.py --test                        self-check of the text encoding
"""
import json, os, subprocess, sys, tempfile, time, urllib.request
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


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if argv[0] == "--test":
        assert enc("why not?") == "why_not~q"
        assert enc("50% a-b_c") == "50~p_a--b__c"
        assert enc("") == "_"
        assert url_for("drake", ["a b", ""]) == f"{API}/images/drake/a_b/_.png"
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
    out.write_bytes(get(url))
    if sys.platform == "darwin":  # so the user can paste it straight into the chat box
        subprocess.run(["osascript", "-e",
                        f'set the clipboard to (read (POSIX file "{out.resolve()}") as «class PNGf»)'], check=False)
    print(out.resolve())
    print(url)


if __name__ == "__main__":
    main(sys.argv[1:])
