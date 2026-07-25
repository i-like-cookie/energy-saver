#!/usr/bin/env python3
"""Generate the Artifact-ready copy of index.html.

A published Artifact is wrapped in <!doctype html><head>...</head><body> at
publish time, so the file we hand it must contain the page content only — no
doctype, <html>, <head> or <body> tags of its own.

This strips the wrapper and re-emits <title> + <style> + body content, so the
hosted page can never drift from the standalone file. Run it after editing
index.html, then republish.

    python3 tools/build-artifact.py [out_path]
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
DEFAULT_OUT = ROOT / "dist" / "energy-saver.artifact.html"


def extract(pattern, text, what):
    m = re.search(pattern, text, re.S | re.I)
    if not m:
        sys.exit(f"build-artifact: could not find {what} in {SRC}")
    return m.group(1)


def main():
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    src = SRC.read_text(encoding="utf-8")

    title = extract(r"<title>(.*?)</title>", src, "<title>")
    style = extract(r"<style>(.*?)</style>", src, "<style> block")
    body = extract(r"<body[^>]*>(.*)</body>", src, "<body> content")

    # The palette lives on <body> in the standalone file, but the Artifact
    # wrapper owns that tag — keep the record as a comment instead.
    palette = re.search(r'<body[^>]*data-palette="([^"]+)"', src, re.I)
    note = f"\n<!-- validated chart palette: {palette.group(1)} -->\n" if palette else "\n"

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"<title>{title}</title>\n<style>{style}</style>{note}{body.strip()}\n",
        encoding="utf-8",
    )

    banned = re.compile(r"<!doctype|<html[\s>]|<head[\s>]|<body[\s>]", re.I)
    if banned.search(out.read_text(encoding="utf-8")):
        sys.exit("build-artifact: output still contains a document wrapper")

    kb = out.stat().st_size / 1024
    print(f"wrote {out.relative_to(ROOT)} ({kb:.0f} KB)")
    print(f"title: {title}")


if __name__ == "__main__":
    main()
