#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/<slug>.json (+ data/index.json entry) from the pinned sources.

Every book is described by scripts/books.json; the shared logic lives in
scripts/bible_engine.py. All 66 books are complete books, so a build always
writes the whole book.

Usage (one book):
  python3 scripts/build_book.py --book gen \\
      --krv  /path/to/krv1961.sqlite \\
      --wlc  /path/to/wlc/Gen.xml \\
      --out  data/books/gen.json --index data/index.json

Usage (New Testament book, Delitzsch source):
  python3 scripts/build_book.py --book mat \\
      --krv  /path/to/krv1961.sqlite \\
      --hebd /path/to/HebDelitzsch/base.osis

Usage (all 66 books; WLC files are matched in --wlc-dir by pinned SHA-256):
  python3 scripts/build_book.py --all \\
      --krv  /path/to/krv1961.sqlite \\
      --wlc-dir /path/to/morphhb/wlc \\
      --hebd /path/to/HebDelitzsch/base.osis \\
      --out-dir data/books --index data/index.json

An existing output file is never rewritten with different content unless
--force is given.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bible_engine as eng  # noqa: E402


def index_wlc_dir(wlc_dir: str) -> dict[str, str]:
    """Map SHA-256 -> file path for every file in a WLC directory."""
    if not os.path.isdir(wlc_dir):
        eng.fail(f"--wlc-dir is not a directory: {wlc_dir}")
    by_sha: dict[str, str] = {}
    for name in sorted(os.listdir(wlc_dir)):
        path = os.path.join(wlc_dir, name)
        if os.path.isfile(path):
            try:
                by_sha.setdefault(eng.sha256_file(path), path)
            except OSError:
                continue
    return by_sha


def resolve_wlc_file(wlc_index: dict[str, str], book: dict, wlc_dir: str) -> str:
    path = wlc_index.get(book["wlc_sha256"])
    if not path:
        eng.fail(
            f"no WLC file with pinned SHA-256 {book['wlc_sha256']} for {book['slug']} "
            f"in {wlc_dir}"
        )
    return path


def check_existing_output(out_path: str, data: dict, force: bool) -> None:
    if force or not os.path.isfile(out_path):
        return
    with open(out_path, encoding="utf-8") as f:
        old = json.load(f)
    if old != data:
        eng.fail(
            f"{out_path} already exists with different content — refusing to overwrite "
            "(delete it or pass --force)"
        )


def emit_book(args, cfg, book, out_path, index_path, force, wlc_index, wlc_dir,
              hebd_path, pending_entries, print_lines=True) -> None:
    if book["testament"] == "OT":
        if args.wlc and not args.all:
            wlc_path = args.wlc
        elif wlc_index is not None:
            wlc_path = resolve_wlc_file(wlc_index, book, wlc_dir)
        elif args.wlc:
            wlc_path = args.wlc
        else:
            eng.fail(f"--wlc or --wlc-dir is required to build Old Testament book {book['slug']}")
        data = eng.build_book(book, cfg, args.krv, he_path=wlc_path)
    else:
        if not hebd_path:
            eng.fail("--hebd is required to build New Testament books")
        data = eng.build_book(book, cfg, args.krv, he_path=hebd_path)

    check_existing_output(out_path, data, force)
    eng.write_json(out_path, data)
    entry = eng.build_index_entry(book, data["counts"])
    pending_entries.append((book, entry))
    if print_lines:
        c = data["counts"]
        extra = ""
        if "he_omitted" in c and c["he_omitted"]:
            extra = f" he_omitted={c['he_omitted']}"
        print(
            f"OK: {out_path} — chapters={c['chapters']} verse_slots={c['verse_slots']} "
            f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']}{extra}"
        )


def main() -> None:
    ap = argparse.ArgumentParser(description="한·히 대조 성경 데이터 빌드 (books.json 설정 기반)")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--book", action="append", metavar="SLUG",
                   help="book slug/code to build (repeatable, e.g. --book gen --book rut)")
    g.add_argument("--all", action="store_true", help="build all 66 books")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None,
                    help="path to the WLC morphhb XML of the book (Old Testament, single book)")
    ap.add_argument("--wlc-dir", default=None,
                    help="directory of WLC morphhb book XML files (matched by pinned SHA-256)")
    ap.add_argument("--hebd", default=None,
                    help="path to Delitzsch Hebrew New Testament base.osis (New Testament)")
    ap.add_argument("--out", default=None,
                    help="output book JSON path (single book only; default data/books/<slug>.json)")
    ap.add_argument("--out-dir", default="data/books",
                    help="output directory for --all (default data/books)")
    ap.add_argument("--index", default="data/index.json", help="path to data/index.json")
    ap.add_argument("--force", action="store_true",
                    help="allow overwriting an existing book file with different content")
    ap.add_argument("--config", default=eng.CONFIG_PATH, help="path to books.json")
    args = ap.parse_args()

    cfg = eng.load_config(args.config)
    if args.all:
        if args.out:
            eng.fail("--out cannot be used with --all (use --out-dir)")
        if not args.wlc_dir:
            eng.fail("--wlc-dir is required with --all (Old Testament WLC files)")
        books = cfg["books"]
    else:
        if args.out and len(args.book) > 1:
            eng.fail("--out can only be used with a single --book")
        books = [eng.get_book(cfg, name) for name in args.book]

    pending: list[tuple[dict, dict]] = []
    wlc_index = index_wlc_dir(args.wlc_dir) if (args.wlc_dir and (args.all or not args.wlc)) else None
    for book in books:
        out_path = args.out or os.path.join(
            args.out_dir if args.all else "data/books", f"{book['slug']}.json"
        )
        emit_book(args, cfg, book, out_path, args.index, args.force,
                  wlc_index, args.wlc_dir, args.hebd, pending, print_lines=not args.all)
        if args.all:
            print(f"OK: {book['slug']}")
    eng.update_index(args.index, cfg, pending)
    print(f"OK: {args.index} ({len(pending)} entries updated)")
    print(f"DONE: {len(pending)} book(s) built")


if __name__ == "__main__":
    try:
        main()
    except eng.EngineError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
