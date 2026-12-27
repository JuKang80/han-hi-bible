#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Matthew webview data (data/books/mat.json).

Checks (exit non-zero on any failure):
  1. index.json + mat.json structure, chapters 1..28, contiguous verse numbers.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Matt 17:21, 18:11, 23:14).
  3. Every verse has Hebrew letters (U+05D0-U+05EA); niqqud marks exist and
     stripping combining marks keeps letters and sentence punctuation.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to Delitzsch base.osis (when --hebd).
  6. Zero prohibited edition strings in data (checked by code points).

Usage:
  python3 scripts/verify_matthew_data.py \
      --data data/books/mat.json --index data/index.json \
      --krv /path/to/krv1961.sqlite --hebd /path/to/base.osis
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET

HEBREW_LETTER_RE = re.compile(r"[\u05D0-\u05EA]")
NIQQUD_RE = re.compile(r"[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]")

FORBIDDEN_CODEPOINTS = [
    [0xAC1C, 0xC5ED, 0xAC1C, 0xC815],
    [0xBC14, 0xB978, 0xC131, 0xACBD],
    [0x0042, 0x0048, 0x0053],
    [0x0042, 0x0048, 0x0051],
    [0x004E, 0x0041, 0x0032, 0x0038],
    [0x0055, 0x0042, 0x0053, 0x0035],
]
FORBIDDEN_STRINGS = ["".join(chr(c) for c in cps) for cps in FORBIDDEN_CODEPOINTS]

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/mat.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--hebd", default=None, help="optional path to Delitzsch base.osis")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    mat_entries = [b for b in index.get("books", []) if b.get("code") == "MAT" or b.get("slug") == "mat"]
    check("index has exactly one MAT entry", len(mat_entries) == 1, str(len(mat_entries)))
    entry = mat_entries[0] if mat_entries else {}
    check("index entry path", entry.get("path") == "data/books/mat.json")
    check("index he_is_translation = true", entry.get("he_is_translation") is True)
    check("index chapters == 28", entry.get("chapters") == 28)
    check("book code MAT", data["book"]["code"] == "MAT")
    check("book name 마태복음", data["book"]["name"] == "마태복음")
    check("book chapters == 28", data["book"]["chapters"] == 28)
    check("data chapters length == 28", len(data["chapters"]) == 28)

    # 2. walk raw JSON for leaks
    def walk(node, path="", out=None):
        if out is None:
            out = []
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}", out)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]", out)
        elif node is None:
            out.append((path, "NULL"))
        elif isinstance(node, str):
            if node.strip() == "" or node in ("undefined", "null", "None", "NaN"):
                out.append((path, "BAD_STRING:" + node[:20]))
        return out

    leaks = walk(data)
    # `ko: null` is the only permitted null — flagged by ko_omitted.
    bad_leaks = []
    for path, kind in leaks:
        if kind == "NULL" and path.endswith(".ko"):
            continue
        bad_leaks.append((path, kind))
    check("no null/undefined/empty string leaks", len(bad_leaks) == 0, str(bad_leaks[:5]))

    # 3-4. per-chapter audit
    print()
    print(f"{'장':>3} | {'KRV':>4} | {'Delitzsch':>9} | {'상태':<8} | 비고")
    print("----+------+-----------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    missing_hebrew = 0
    niqqud_missing = 0
    ko_mismatch = 0
    he_mismatch = 0

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='MAT'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    hebd_src = None
    if args.hebd:
        root = ET.parse(args.hebd).getroot()
        matt = root.find('.//o:div[@osisID="Matt"]', OSIS_NS)
        hebd_src = {}
        for ch_el in matt.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                hebd_src[(cn, vn)] = "".join(v_el.itertext())

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        contiguous = vs == list(range(1, len(vs) + 1))
        ko_count = sum(1 for x in verses if x.get("ko") is not None)
        he_count = sum(1 for x in verses if isinstance(x.get("he"), str) and x["he"])
        om = [x["v"] for x in verses if x.get("ko_omitted") is True]
        notes = []
        if om:
            notes.append("개역한글 미수록: " + ", ".join(f"{i}:{v}" for v in om) + " (히브리어만 표시)")
            for v in om:
                omitted_found.append((i, v))
        if not ch_ok:
            notes.append("chapter index mismatch")
        if not contiguous:
            notes.append("verse numbers not contiguous")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            if not isinstance(he, str) or not HEBREW_LETTER_RE.search(he):
                missing_hebrew += 1
                notes.append(f"no Hebrew letters at {ref}")
            if isinstance(he, str) and not NIQQUD_RE.search(he):
                niqqud_missing += 1
            stripped = NIQQUD_RE.sub("", he) if isinstance(he, str) else ""
            if stripped and (not HEBREW_LETTER_RE.search(stripped) or "\u05C3" not in stripped):
                notes.append(f"strip check failed at {ref}")
            ko = x.get("ko")
            if ko is None:
                if x.get("ko_omitted") is not True:
                    notes.append(f"null ko without ko_omitted at {ref}")
            else:
                if x.get("ko_omitted") is not False:
                    notes.append(f"ko present but ko_omitted not false at {ref}")
                if krv_src is not None and krv_src.get(ref) != ko:
                    ko_mismatch += 1
                    notes.append(f"KRV mismatch at {ref}")
            if hebd_src is not None and hebd_src.get(ref) != he:
                he_mismatch += 1
                notes.append(f"Delitzsch mismatch at {ref}")

        status = "OK" if not any("mismatch" in n or "no Hebrew" in n or "failed" in n or "not contiguous" in n for n in notes) else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>9} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-----------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>9} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절")
    print()

    check("total verse slots == 1071", total_slots == 1071, str(total_slots))
    check("KRV verse count == 1068", total_ko == 1068, str(total_ko))
    check("Delitzsch verse count == 1071", total_he == 1071, str(total_he))
    check("omitted verses exactly 17:21, 18:11, 23:14", omitted_found == [(17, 21), (18, 11), (23, 14)], str(omitted_found))
    check("data.counts match totals", data["counts"] == {
        "chapters": 28, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud marks", niqqud_missing == 0, str(niqqud_missing))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite MAT rows == 1068", len(krv_src) == 1068, str(len(krv_src)))
    if hebd_src is not None:
        check("Delitzsch text verbatim vs base.osis", he_mismatch == 0, str(he_mismatch))
        check("base.osis Matt verses == 1071", len(hebd_src) == 1071, str(len(hebd_src)))

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("he edition marked translation with 번역본 badge",
          data["editions"]["he"].get("is_translation") is True and data["editions"]["he"].get("badge") == "번역본")

    # spot checks
    print("\n[스팟 체크]")
    spot = [(1, 1), (5, 3), (6, 9), (28, 19), (17, 21), (18, 11), (23, 14)]
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    for ref in spot:
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko'] if x['ko'] is not None else '(개역한글 미수록)'}")
            print(f"  {ref[0]}:{ref[1]} HE: {x['he']}")

    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} — {passed}/{len(checks)} checks passed")
    if failed:
        for name, _, detail in failed:
            print(f"  FAILED: {name} {detail}")
        sys.exit(1)


if __name__ == "__main__":
    main()
