#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Exodus sequential data (data/books/exo.json).

Works for any number of chapters present (first batch 1..10; later 11..20, 21..30, 31..40).

Checks (exit non-zero on any failure):
  1. index.json EXO entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 40, is_partial) + exo.json structure,
     chapters 1..N, contiguous verse numbers; GEN stays first, EXO is second
     (after GEN, before the New Testament) and the 27 NT entries (MAT .. REV) are
     present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Exodus 1..10 has none — the pinned 1961
     sqlite source has a row for all 274 KRV verse slots).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) except WLC 4.20 Exod 2:5, 14:25,
     14:29 and 34:6, which have no sof pasuq in the source (2:5/14:25/14:29 same
     in UXLC 2.6 and the scrollmapper mirror).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Exod.xml (openscriptures/morphhb, when --wlc is given), using the
     versification mapping KRV 8:1..4 = WLC 7:26..29, KRV 8:5..32 = WLC 8:1..28,
     KRV 22:1 = WLC 21:37 and KRV 22:2..31 = WLC 22:1..30 (`he_ref`; 63 verses)
     — every WLC verse 1..N is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Exodus 1..40: 1,213 WLC / 1,213 KRV verse
     slots — full book complete).
  8. The commas printed in 1:10, 3:6, 3:8, 3:15, 3:17, 4:5, 7:4, 8:13, 11:2,
     13:22, 14:9, 14:23, 15:9, 17:12, 20:2, 21:23, 21:24, 21:25, 23:31, 25:10,
     25:17, 25:19, 25:23, 26:2, 26:8, 26:13, 26:16, 26:21, 27:1, 28:10, 28:34,
     30:2, 32:27, 35:21, 36:9, 36:15, 36:21, 37:1, 37:6, 37:8, 37:10, 38:15, 39:9
     are kept verbatim, and the 낫표 「여호와께 성결」 in 28:36 and 39:30 is kept;
     Exodus 1..40 has no parentheses, square brackets or ellipsis (1961).
  9. Ketiv/qere: three verses in chapters 1..20 — 4:2 (ketiv מזה, qere מַה־זֶּ֣ה),
     16:2 (ketiv וילינו, qere וַיִּלּ֜וֹנוּ), 16:7 (ketiv תלונו, qere תַלִּ֖ינוּ) —
     five in chapters 21..30 — 21:8, 22:5, 22:27, 27:11, 28:28 in KRV slots
     (WLC 22:4 and 22:26 for KRV 22:5 and 22:27) — and four in chapters 31..40 —
     32:19, 37:8, 39:4, 39:33 — `he` carries the qere reading and the verse keeps
     ketiv, qere and he_note fields.
 10. Versification: he_ref/he_note on exactly the 32 verses 8:1..32
     (8:1..4 = WLC 7:26..29, 8:5..32 = WLC 8:1..28) and the 31 verses 22:1..31
     (22:1 = WLC 21:37, 22:2..31 = WLC 22:1..30); chapters 1..7, 9..21, 23..40
     have no ref difference.

Usage:
  python3 scripts/verify_exo_data.py \
      --data data/books/exo.json --index data/index.json \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Exod.xml
"""
from __future__ import annotations

import argparse
import hashlib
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
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

EXPECTED_WLC_COMMIT = "2408955b1f3a1ea8acfdf5f51155674917e491b0"
EXPECTED_WLC_EXOD_SHA256 = "04868367cdacb6ccdc61488e923e20f918172042e6437842a0621f63ac5b847f"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1213
EXPECTED_KRV_VERSES = 1213
TOTAL_CHAPTERS = 40
EXPECTED_CHAPTER_VERSE_COUNTS = [
    22, 25, 22, 31, 23, 30, 29, 28, 35, 29,
    10, 51, 22, 31, 27, 36, 16, 27, 25, 26,
    37, 30, 33, 18, 40, 37, 21, 43, 46, 38,
    18, 35, 23, 35, 35, 38, 29, 31, 43, 38,
]
# Verse slots follow 개역한글(1961) numbering: KRV 7 has 25 verses (WLC 29) and
# KRV 8 has 32 verses (WLC 28); KRV 21 has 36 (WLC 37) and KRV 22 has 31 (WLC 30).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    22, 25, 22, 31, 23, 30, 25, 32, 35, 29,
    10, 51, 22, 31, 27, 36, 16, 27, 25, 26,
    36, 31, 33, 18, 40, 37, 21, 43, 46, 38,
    18, 35, 23, 35, 35, 38, 29, 31, 43, 38,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(2, 5), (14, 25), (14, 29), (34, 6)]


def wlc_ref_for(ch: int, v: int) -> tuple[int, int]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse carrying it."""
    if ch == 8:
        if v <= 4:
            return (7, v + 25)   # 개역한글 8:1..4 = WLC 7:26..29
        return (8, v - 4)        # 개역한글 8:5..32 = WLC 8:1..28
    if ch == 22:
        if v == 1:
            return (21, 37)      # 개역한글 22:1 = WLC 21:37
        return (22, v - 1)       # 개역한글 22:2..31 = WLC 22:1..30
    return (ch, v)


EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):  # all 40 chapters (31..40 aligned 1:1)
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _wc, _wv = wlc_ref_for(_ch, _v)
        if (_wc, _wv) != (_ch, _v):
            EXPECTED_HE_REF[(_ch, _v)] = f"{_wc}:{_wv}"

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
EXPECTED_PASEQ_VERSES = 71
EXPECTED_MAQQEF_VERSES = 987
# Per-chapter verse counts carrying paseq / maqqef (WLC Exod.xml, chapters 1..40).
EXPECTED_PASEQ_BY_CHAPTER = [0, 1, 1, 1, 0, 1, 3, 1, 1, 1, 3, 3, 3, 3, 2, 4, 3, 1, 1, 1, 1, 1, 2, 0, 1, 2, 3, 1, 2, 3, 1, 3, 2, 5, 3, 1, 3, 2, 1, 0]
EXPECTED_MAQQEF_BY_CHAPTER = [14, 25, 21, 28, 20, 22, 27, 22, 29, 28, 9, 45, 17, 26, 17, 32, 14, 25, 24, 20, 27, 27, 28, 15, 21, 23, 10, 32, 38, 32, 17, 29, 22, 30, 29, 28, 21, 19, 39, 35]

# Ketiv/qere in chapters 1..40: (chapter, verse) -> [(ketiv, qere), ...].
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (4, 2): [("מזה", "מַה־זֶּ֣ה")],
    (16, 2): [("וילינו", "וַיִּלּ֜וֹנוּ")],
    (16, 7): [("תלונו", "תַלִּ֖ינוּ")],
    (21, 8): [("לא", "ל֥וֹ")],
    (22, 5): [("בעירה", "בְּעִיר֔וֹ")],
    (22, 27): [("כסותה", "כְסוּתוֹ֙")],
    (27, 11): [("ועמדו", "וְעַמּוּדָ֣יו")],
    (28, 28): [("מטבעתו", "מִֽטַּבְּעֹתָ֞יו")],
    (32, 19): [('מידו', 'מִיָּדָיו֙')],
    (37, 8): [('קצוותו', 'קְצוֹתָֽיו')],
    (39, 4): [('קצוותו', 'קְצוֹתָ֖יו')],
    (39, 33): [('בריחו', 'בְּרִיחָ֖יו')],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = [(28, 36), (39, 30)]
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES = [
    (1, 10), (3, 6), (3, 8), (3, 15), (3, 17), (4, 5), (7, 4), (8, 13),
    (11, 2), (13, 22), (14, 9), (14, 23), (15, 9), (17, 12), (20, 2),
    (21, 23), (21, 24), (21, 25), (23, 31), (25, 10), (25, 17), (25, 19),
    (25, 23), (26, 2), (26, 8), (26, 13), (26, 16), (26, 21), (27, 1),
    (28, 10), (28, 34), (30, 2),
    (32, 27), (35, 21), (36, 9), (36, 15), (36, 21), (37, 1), (37, 6),
    (37, 8), (37, 10), (38, 15), (39, 9),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_GEN_ENTRY = {
    "code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT",
    "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533,
    "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}

EXPECTED_NT_ENTRIES = [
    ("MAT", "mat", "마태복음", "Gospel of Matthew", 28, 1071, 1068, 1071),
    ("MRK", "mrk", "마가복음", "Gospel of Mark", 16, 678, 674, 678),
    ("LUK", "luk", "누가복음", "Gospel of Luke", 24, 1151, 1149, 1151),
    ("JHN", "jhn", "요한복음", "Gospel of John", 21, 879, 879, 879),
    ("ACT", "act", "사도행전", "Acts of the Apostles", 28, 1007, 1003, 1007),
    ("ROM", "rom", "로마서", "Epistle to the Romans", 16, 433, 431, 433),
    ("1CO", "1co", "고린도전서", "First Epistle to the Corinthians", 16, 437, 437, 437),
    ("2CO", "2co", "고린도후서", "Second Epistle to the Corinthians", 13, 256, 256, 256),
    ("GAL", "gal", "갈라디아서", "Epistle to the Galatians", 6, 149, 149, 149),
    ("EPH", "eph", "에베소서", "Epistle to the Ephesians", 6, 155, 155, 155),
    ("PHP", "php", "빌립보서", "Epistle to the Philippians", 4, 104, 104, 104),
    ("COL", "col", "골로새서", "Epistle to the Colossians", 4, 95, 95, 95),
    ("1TH", "1th", "데살로니가전서", "First Epistle to the Thessalonians", 5, 89, 89, 89),
    ("2TH", "2th", "데살로니가후서", "Second Epistle to the Thessalonians", 3, 47, 47, 47),
    ("1TI", "1ti", "디모데전서", "First Epistle to Timothy", 6, 113, 113, 113),
    ("2TI", "2ti", "디모데후서", "Second Epistle to Timothy", 4, 83, 83, 83),
    ("TIT", "tit", "디도서", "Epistle to Titus", 3, 46, 46, 46),
    ("PHM", "phm", "빌레몬서", "Epistle to Philemon", 1, 25, 25, 25),
    ("HEB", "heb", "히브리서", "Epistle to the Hebrews", 13, 303, 303, 303),
    ("JAS", "jas", "야고보서", "Epistle of James", 5, 108, 108, 108),
    ("1PE", "1pe", "베드로전서", "First Epistle of Peter", 5, 105, 105, 105),
    ("2PE", "2pe", "베드로후서", "Second Epistle of Peter", 3, 61, 61, 61),
    ("1JN", "1jn", "요한일서", "First Epistle of John", 5, 105, 105, 105),
    ("2JN", "2jn", "요한이서", "Second Epistle of John", 1, 13, 13, 13),
    ("3JN", "3jn", "요한삼서", "Third Epistle of John", 1, 15, 15, 15),
    ("JUD", "jud", "유다서", "Epistle of Jude", 1, 25, 25, 25),
    ("REV", "rev", "요한계시록", "Book of Revelation", 22, 404, 404, 404),
]

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def append_word(out: list[str], word: str, after_maqqef: bool) -> None:
    if out and not after_maqqef and out[-1] != " " and not out[-1].endswith(" "):
        out.append(" ")
    out.append(word)


def parse_wlc_verse(v_el) -> str:
    """Reading text only (qere at the ketiv slot), same rules as build_gen_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            append_word(out, (el.text or "").strip().replace("/", ""), after_maqqef)
            after_maqqef = False
        elif tag == "seg":
            typ = el.attrib.get("type")
            if typ == "x-maqqef":
                out.append(MAQQEF)
                after_maqqef = True
            elif typ == "x-sof-pasuq":
                out.append(SOF_PASUQ)
                after_maqqef = False
            elif typ == "x-paseq":
                if out and not out[-1].endswith(" "):
                    out.append(" ")
                out.append(PASEQ)
                after_maqqef = False
            elif typ in ("x-pe", "x-samekh"):
                pass
        elif tag == "note" and el.attrib.get("type") == "variant":
            rdg = el.find(f"{WLC_NS}rdg")
            if rdg is not None:
                append_word(out, "".join(rdg.itertext()).strip().replace("/", ""), after_maqqef)
                after_maqqef = False
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/exo.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Exod.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has at least 29 book entries (GEN + EXO + 27 NT)", len(entries) >= 29, str(len(entries)))
    exo_entries = [b for b in entries if b.get("code") == "EXO" or b.get("slug") == "exo"]
    check("index has exactly one EXO entry", len(exo_entries) == 1, str(len(exo_entries)))
    if entries:
        check("GEN stays the first entry", entries[0] == EXPECTED_GEN_ENTRY,
              str(entries[0]))
        check("EXO is the second entry (after GEN, before NT)", entries[1].get("slug") == "exo" if len(entries) > 1 else False,
              str(entries[1].get("slug") if len(entries) > 1 else None))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("the 27 NT entries follow the Old Testament entries in the same order", len(nt_entries) == len(EXPECTED_NT_ENTRIES) and all(
        nt_entries[i].get("code") == exp[0] and nt_entries[i].get("slug") == exp[1]
        for i, exp in enumerate(EXPECTED_NT_ENTRIES)
    ), str([b.get("code") for b in nt_entries]))
    for i, (code, slug, name, name_en, chapters, slots, ko, he) in enumerate(EXPECTED_NT_ENTRIES):
        if i >= len(nt_entries):
            break
        e = nt_entries[i]
        check(f"index {code} entry untouched (chapters {chapters}, verse_slots {slots})",
              e.get("code") == code and e.get("slug") == slug and e.get("name") == name
              and e.get("name_en") == name_en and e.get("testament") == "NT"
              and e.get("chapters") == chapters and e.get("verse_slots") == slots
              and e.get("ko_verses") == ko and e.get("he_verses") == he
              and e.get("path") == f"data/books/{slug}.json"
              and e.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and e.get("he_is_translation") is True,
              str(e))
    if exo_entries:
        entry = exo_entries[0]
        check("index EXO path", entry.get("path") == "data/books/exo.json")
        check("index EXO slug", entry.get("slug") == "exo")
        check("index EXO name", entry.get("name") == "출애굽기")
        check("index EXO name_en", entry.get("name_en") == "Exodus")
        check("index EXO testament OT", entry.get("testament") == "OT")
        check("index EXO chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index EXO total_chapters == 40", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index EXO is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index EXO editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index EXO he_is_translation = false", entry.get("he_is_translation") is False)
        check("index EXO verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index EXO ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index EXO he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code EXO", data["book"]["code"] == "EXO")
    check("book slug exo", data["book"]["slug"] == "exo")
    check("book name 출애굽기", data["book"]["name"] == "출애굽기")
    check("book name_en Exodus", data["book"].get("name_en") == "Exodus")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 40", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check("data chapters length >= 1 and <= 40", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))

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
    bad_leaks = []
    for path, kind in leaks:
        if kind == "NULL" and path.endswith(".ko"):
            continue
        bad_leaks.append((path, kind))
    check("no null/undefined/empty string leaks", len(bad_leaks) == 0, str(bad_leaks[:5]))

    # 3-5. per-chapter audit
    print()
    print(f"{'장':>3} | {'KRV':>4} | {'WLC':>5} | {'상태':<8} | 비고")
    print("----+------+-------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    missing_hebrew = 0
    niqqud_missing = 0
    sof_pasuq_missing = 0
    ko_mismatch = 0
    he_mismatch = 0
    paseq_verses = 0
    maqqef_verses = 0
    he_ref_found: list[tuple[int, int]] = []
    wlc_used: list[tuple[int, int]] = []
    no_sof_expected_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='EXO'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Exod.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_EXOD_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Exod"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                wlc_src[(cn, vn)] = parse_wlc_verse(v_el)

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
        if i <= TOTAL_CHAPTERS and len(verses) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} verses (KRV 슬롯)")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            if not isinstance(he, str) or not HEBREW_LETTER_RE.search(he):
                missing_hebrew += 1
                notes.append(f"no Hebrew letters at {ref}")
            if isinstance(he, str):
                if not NIQQUD_RE.search(he):
                    niqqud_missing += 1
                if not he.endswith(SOF_PASUQ):
                    if ref in expected_no_sof:
                        no_sof_expected_found.append(ref)
                    else:
                        sof_pasuq_missing += 1
                        notes.append(f"no sof pasuq at {ref}")
                elif ref in expected_no_sof:
                    notes.append(f"unexpected sof pasuq at {ref} (exception list)")
                if PASEQ in he:
                    paseq_verses += 1
                if MAQQEF in he:
                    maqqef_verses += 1
                stripped = NIQQUD_RE.sub("", he)
                if stripped and not HEBREW_LETTER_RE.search(stripped):
                    notes.append(f"strip check failed at {ref}")
            ko = x.get("ko")
            if ko is None:
                if x.get("ko_omitted") is not True:
                    notes.append(f"null ko without ko_omitted at {ref}")
                if x.get("ko_note") != KO_OMITTED_NOTE:
                    notes.append(f"ko_note mismatch at {ref}")
                if ref not in EXPECTED_KO_OMITTED_ALL:
                    notes.append(f"unexpected ko omission at {ref}")
            else:
                if x.get("ko_omitted") is not False:
                    notes.append(f"ko present but ko_omitted not false at {ref}")
                if krv_src is not None and krv_src.get(ref) != ko:
                    ko_mismatch += 1
                    notes.append(f"KRV mismatch at {ref}")
                if krv_src is None and ref in EXPECTED_KO_OMITTED_ALL:
                    notes.append(f"expected ko omission at {ref}")
            # versification: KRV slot (i, v) maps to a WLC verse (wkey)
            wc, wv = wlc_ref_for(i, x.get("v"))
            wkey = (wc, wv)
            expected_ref_str = f"{wc}:{wv}" if wkey != ref else None
            he_ref = x.get("he_ref")
            wlc_used.append(wkey)
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None and wlc_src.get(wkey) != he:
                he_mismatch += 1
                notes.append(f"WLC mismatch at {ref} (WLC {wc}:{wv})")
            # ketiv/qere fields (a verse may carry several pairs, e.g. 49:11)
            expected_q = EXPECTED_QERE.get(ref)
            if expected_q is not None:
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                for k_i, q_i in expected_q:
                    if q_i not in he or k_i in he.replace(q_i, ""):
                        notes.append(f"he does not carry qere reading at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            # verse-number difference note (KRV ref vs WLC ref)
            if expected_ref_str is not None:
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
            elif "he_note" in x and expected_q is None:
                notes.append(f"unexpected he_note at {ref}")

        status = "OK" if not notes else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>5} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>5} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절")
    print()

    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_slots = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned chapter counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check("verse-number difference verses (he_ref + he_note) match expected",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)} vs {expected_refs}")
    check("chapters 1..40 have no verse-number difference except chapters 8 and 22",
          not any(c not in (8, 22) for c, _v in he_ref_found), str([r for r in he_ref_found if r[0] not in (8, 22)]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq except WLC 4.20 Exod 2:5, 14:25, 14:29, 34:6 (source has none)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present (2:5, 14:25, 14:29, 34:6 for loaded chapters)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    if loaded_n <= len(EXPECTED_MAQQEF_BY_CHAPTER):
        exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
        exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
        check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses",
              maqqef_verses == exp_maqqef, str(maqqef_verses))
        check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses",
              paseq_verses == exp_paseq, str(paseq_verses))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite EXO rows == 1213", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Exod.xml (reading text, versification-aware)", he_mismatch == 0, str(he_mismatch))
        check("Exod.xml WLC verses == 1213", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            wlc_ref_for(c, v)
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        ]
        check("every KRV slot maps to a distinct WLC verse (1..loaded)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)}")
        if loaded_n >= 8:
            check(f"mapped WLC refs cover WLC Exod 1..{loaded_n} source exactly once",
                  set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
                  f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = [k for k in krv_src if k[0] <= loaded_n]
            wlc_batch = [k for k in wlc_src if k[0] <= loaded_n]
            check(f"source Exodus 1..{loaded_n}: KRV and WLC verse totals match {expected_slots} slots",
                  len(krv_batch) == expected_slots and len(wlc_batch) == expected_slots,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_slots}")
            check(f"source Exodus 1..{loaded_n}: no unmapped KRV verse (ko_omitted none)",
                  all(wlc_ref_for(*k) in wlc_src for k in krv_batch) and not EXPECTED_KO_OMITTED_ALL,
                  "mapping gap")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_exo = json.dumps(data, ensure_ascii=False)
    check("exo.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_exo and '"badge":"번역본"' not in raw_exo)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_EXOD_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("exo.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 5), (1, 22), (2, 1), (2, 5), (3, 6), (3, 14), (4, 2), (5, 1),
            (6, 1), (7, 1), (7, 25), (8, 1), (8, 4), (8, 5), (8, 32), (9, 1), (9, 35),
            (10, 1), (10, 29), (21, 1), (21, 8), (21, 36), (22, 1), (22, 5), (22, 31),
            (25, 10), (27, 11), (30, 38), (31, 1), (31, 18), (32, 19), (32, 35),
            (34, 6), (37, 8), (39, 4), (39, 30), (39, 33), (40, 38)]
    for ref in spot:
        if ref[0] > loaded_n:
            continue
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko'] if x['ko'] is not None else '(개역한글 미수록)'}")
            print(f"  {ref[0]}:{ref[1]} HE: {x['he']}")

    # brackets, parentheses, commas and ellipsis printed in the 1961 text are kept verbatim
    bracket_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("[" in x["ko"] or "]" in x["ko"])
    )
    paren_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("(" in x["ko"] or ")" in x["ko"])
    )
    comma_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("," in x["ko"] or "，" in x["ko"])
    )
    ellipsis_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("......" in x["ko"] or "…" in x["ko"] or "‥" in x["ko"])
    )
    quote_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("「" in x["ko"] or "」" in x["ko"])
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Exodus chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Exodus chapters (1961): none, matches expected",
          paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:10, 3:6, 3:8, 3:15, 3:17, 4:5, 7:4, 8:13, 11:2, 13:22, 14:9, 14:23, 15:9, 17:12, 20:2)",
          comma_found == expected_commas, f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Exodus chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses match expected (28:36, 39:30)", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "야곱과 함께 각기 권속을 데리고 애굽에 이른 이스라엘 아들들의 이름은 이러하니",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וְאֵ֗לֶּה שְׁמוֹת֙ ... בָּֽאוּ׃)",
              vmap.get((1, 1), {}).get("he") == "וְאֵ֗לֶּה שְׁמוֹת֙ בְּנֵ֣י יִשְׂרָאֵ֔ל הַבָּאִ֖ים מִצְרָ֑יְמָה אֵ֣ת יַעֲקֹ֔ב אִ֥ישׁ וּבֵית֖וֹ בָּֽאוּ׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:5 WLC Hebrew text (וַיְהִי כָל־נֶפֶשׁ ... וְיוֹסֵף הָיָה בְמִצְרַיִם׃)",
              vmap.get((1, 5), {}).get("he") == "וַֽיְהִ֗י כָּל־נֶ֛פֶשׁ יֹצְאֵ֥י יֶֽרֶךְ־יַעֲקֹ֖ב שִׁבְעִ֣ים נָ֑פֶשׁ וְיוֹסֵ֖ף הָיָ֥ה בְמִצְרָֽיִם׃",
              str(vmap.get((1, 5), {}).get("he")))
        check("1:10 Korean text keeps comma (자, 우리가 ...)",
              vmap.get((1, 10), {}).get("ko") == "자, 우리가 그들에게 대하여 지혜롭게 하자 두렵건대 그들이 더 많게 되면 전쟁이 일어날 때에 우리 대적과 합하여 우리와 싸우고 이 땅에서 갈까 하노라 하고",
              str(vmap.get((1, 10), {}).get("ko")))
    if loaded_n >= 2:
        check("2:5 WLC Hebrew has no sof pasuq in source (kept verbatim without adding one)",
              not vmap.get((2, 5), {}).get("he", "").endswith("\u05C3")
              and vmap.get((2, 5), {}).get("he", "").endswith("וַתִּקָּחֶֽהָ"),
              str(vmap.get((2, 5), {}).get("he"))[-30:])
    if loaded_n >= 3:
        check("3:6 Korean text keeps comma (아브라함의 하나님, 이삭의 하나님, 야곱의 하나님)",
              vmap.get((3, 6), {}).get("ko") == "또 이르시되 나는 네 조상의 하나님이니 아브라함의 하나님, 이삭의 하나님, 야곱의 하나님이니라 모세가 하나님 뵈옵기를 두려워하여 얼굴을 가리우매",
              str(vmap.get((3, 6), {}).get("ko")))
        check("3:14 Korean text (하나님이 모세에게 이르시되 나는 스스로 있는 자니라 ...)",
              vmap.get((3, 14), {}).get("ko") == "하나님이 모세에게 이르시되 나는 스스로 있는 자니라 또 이르시되 너는 이스라엘 자손에게 이같이 이르기를 스스로 있는 자가 나를 너희에게 보내셨다 하라",
              str(vmap.get((3, 14), {}).get("ko")))
    if loaded_n >= 4:
        x42 = vmap.get((4, 2), {})
        check("4:2 ketiv/qere: ketiv מזה, qere מַה־זֶּ֣ה kept",
              x42.get("ketiv") == "מזה" and x42.get("qere") == "מַה־זֶּ֣ה", str(x42)[:120])
        check("4:2 he carries qere reading and not the ketiv slot",
              "מַה־זֶּ֣ה" in x42.get("he", "") and "מזה" not in x42.get("he", ""), x42.get("he", ""))
        check("4:2 he_note lists ketiv and qere",
              "מזה" in x42.get("he_note", "") and "מַה־זֶּ֣ה" in x42.get("he_note", ""),
              str(x42.get("he_note")))
        check("4:5 Korean text keeps commas (아브라함의 하나님, 이삭의 하나님, 야곱의 하나님)",
              vmap.get((4, 5), {}).get("ko") == "또 가라사대 이는 그들로 그 조상의 하나님 곧 아브라함의 하나님, 이삭의 하나님, 야곱의 하나님 여호와가 네게 나타난 줄을 믿게 함이니라 하시고",
              str(vmap.get((4, 5), {}).get("ko")))
    if loaded_n >= 7:
        check("7:4 Korean text keeps comma (내 군대, 내 백성 이스라엘 자손을 ...)",
              vmap.get((7, 4), {}).get("ko") == "바로가 너희를 듣지 아니할 터인즉 내가 내 손을 애굽에 더하여 여러 큰 재앙을 내리고 내 군대, 내 백성 이스라엘 자손을 그 땅에서 인도하여 낼찌라",
              str(vmap.get((7, 4), {}).get("ko")))
        check("7:25 Korean text (여호와께서 하수를 치신 후 칠일이 지나니라)",
              vmap.get((7, 25), {}).get("ko") == "여호와께서 하수를 치신 후 칠일이 지나니라",
              str(vmap.get((7, 25), {}).get("ko")))
        check("7:25 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((7, 25), {}) and not vmap.get((7, 25), {}).get("he_note"),
              str(vmap.get((7, 25), {}).get("he_ref")))
    if loaded_n >= 8:
        x81 = vmap.get((8, 1), {})
        check("8:1 Korean text (여호와께서 모세에게 이르시되 너는 바로에게 가서 ...)",
              x81.get("ko") == "여호와께서 모세에게 이르시되 너는 바로에게 가서 그에게 이르기를 여호와의 말씀에 내 백성을 보내라 그들이 나를 섬길 것이니라",
              str(x81.get("ko")))
        check("8:1 he_ref == 7:26 (KRV 8:1 = WLC 7:26)", x81.get("he_ref") == "7:26", str(x81.get("he_ref")))
        check("8:1 he is WLC 7:26 (וַיֹּאמֶר יְהוָה אֶל־מֹשֶׁה ... וְיַעַבְדֻנִי׃)",
              x81.get("he", "").startswith("וַיֹּ֤אמֶר יְהוָה֙ אֶל־מֹשֶׁ֔ה") and x81.get("he", "").endswith("וְיַֽעַבְדֻֽנִי׃"),
              x81.get("he", "")[:70])
        check("8:1 he_note explains KRV 8:1 = WLC 7:26",
              "절 번호 차이" in x81.get("he_note", "") and "개역한글 8:1" in x81.get("he_note", "") and "WLC 7:26" in x81.get("he_note", ""),
              str(x81.get("he_note")))
        x84 = vmap.get((8, 4), {})
        check("8:4 he_ref == 7:29 (KRV 8:4 = WLC 7:29)", x84.get("he_ref") == "7:29", str(x84.get("he_ref")))
        check("8:4 Korean text (개구리가 네게와 네 백성에게와 네 모든 신하에게 오르리라 하셨다 하라)",
              x84.get("ko") == "개구리가 네게와 네 백성에게와 네 모든 신하에게 오르리라 하셨다 하라",
              str(x84.get("ko")))
        x85 = vmap.get((8, 5), {})
        check("8:5 Korean text (여호와께서 모세에게 이르시되 아론에게 명하기를 ...)",
              x85.get("ko") == "여호와께서 모세에게 이르시되 아론에게 명하기를 네 지팡이를 잡고 네 팔을 강들과 운하들과 못 위에 펴서 개구리로 애굽 땅에 올라오게 하라 할찌니라",
              str(x85.get("ko")))
        check("8:5 he_ref == 8:1 (KRV 8:5 = WLC 8:1)", x85.get("he_ref") == "8:1", str(x85.get("he_ref")))
        check("8:5 he is WLC 8:1 (וַיֹּאמֶר יְהוָה אֶל־מֹשֶׁה אֱמֹר אֶל־אַהֲרֹן ...)",
              x85.get("he", "").startswith("וַיֹּ֣אמֶר יְהוָה֮ אֶל־מֹשֶׁה֒ אֱמֹ֣ר אֶֽל־אַהֲרֹ֗ן") or x85.get("he", "").startswith("וַיֹּ֣אמֶר יְהוָה֮"),
              x85.get("he", "")[:70])
        x832 = vmap.get((8, 32), {})
        check("8:32 he_ref == 8:28 (KRV 8:32 = WLC 8:28)", x832.get("he_ref") == "8:28", str(x832.get("he_ref")))
        check("8:32 Korean text (그러나 바로가 이 때에도 마음을 완강케 하여 백성을 보내지 아니하였더라)",
              x832.get("ko") == "그러나 바로가 이 때에도 마음을 완강케 하여 백성을 보내지 아니하였더라",
              str(x832.get("ko")))
        check("8:32 he is WLC 8:28 (וַיַּכְבֵּד פַּרְעֹה ... אֶת־הָעָם׃)",
              x832.get("he") == "וַיַּכְבֵּ֤ד פַּרְעֹה֙ אֶת־לִבּ֔וֹ גַּ֖ם בַּפַּ֣עַם הַזֹּ֑את וְלֹ֥א שִׁלַּ֖ח אֶת־הָעָֽם׃",
              x832.get("he", "")[:70])
        refs8 = [vmap.get((8, v), {}).get("he_ref") for v in range(1, 33)]
        expected_refs8 = [f"7:{25 + v}" for v in range(1, 5)] + [f"8:{v - 4}" for v in range(5, 33)]
        check("8:1..32 he_ref == 7:26..29 + 8:1..28 (all 32 verses)", refs8 == expected_refs8, str(refs8[:6]))
        check("8:13 Korean text keeps commas (집에서, 마당에서, 밭에서)",
              vmap.get((8, 13), {}).get("ko") == "여호와께서 모세의 말대로 하시니 개구리가 집에서, 마당에서, 밭에서 나와서 죽은지라",
              str(vmap.get((8, 13), {}).get("ko")))
        x91 = vmap.get((9, 1), {})
        check("9:1 aligned 1:1 (no he_ref)", "he_ref" not in x91 and not x91.get("he_note"),
              str(x91.get("he_ref")))
    if loaded_n >= 10:
        check("10:1 Korean text (여호와께서 모세에게 이르시되 바로에게로 들어가라 ...)",
              vmap.get((10, 1), {}).get("ko") == "여호와께서 모세에게 이르시되 바로에게로 들어가라 내가 그의 마음과 그 신하들의 마음을 완강케 함은 나의 표징을 그들 중에 보이기 위함이며",
              str(vmap.get((10, 1), {}).get("ko")))
    if loaded_n >= 20:
        # batch 2 (chapters 11..20): 1:1 aligned, no he_ref, two ketiv/qere verses, two no-sof verses
        check("11:1 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((11, 1), {}) and not vmap.get((11, 1), {}).get("he_note"),
              str(vmap.get((11, 1), {}).get("he_ref")))
        check("11:1 Korean text (여호와께서 모세에게 이르시기를 내가 이제 한가지 재앙을 ...)",
              vmap.get((11, 1), {}).get("ko") == "여호와께서 모세에게 이르시기를 내가 이제 한가지 재앙을 바로와 애굽에 내린 후에야 그가 너희를 여기서 보낼찌라 그가 너희를 보낼 때에는 여기서 정녕 다 쫓아 내리니",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:1 WLC Hebrew text (וַיֹּאמֶר יְהוָה אֶל־מֹשֶׁה ... מִזֶּה׃)",
              vmap.get((11, 1), {}).get("he") == "וַיֹּ֨אמֶר יְהוָ֜ה אֶל־מֹשֶׁ֗ה ע֣וֹד נֶ֤גַע אֶחָד֙ אָבִ֤יא עַל־פַּרְעֹה֙ וְעַל־מִצְרַ֔יִם אַֽחֲרֵי־כֵ֕ן יְשַׁלַּ֥ח אֶתְכֶ֖ם מִזֶּ֑ה כְּשַׁ֨לְּח֔וֹ כָּלָ֕ה גָּרֵ֛שׁ יְגָרֵ֥שׁ אֶתְכֶ֖ם מִזֶּֽה׃",
              str(vmap.get((11, 1), {}).get("he")))
        check("11:2 Korean text keeps comma (은, 금패물)",
              vmap.get((11, 2), {}).get("ko") == "백성에게 말하여 남녀로 각기 이웃들에게 은, 금패물을 구하게 하라 하시더니",
              str(vmap.get((11, 2), {}).get("ko")))
        check("12:1 Korean text (여호와께서 애굽 땅에서 모세와 아론에게 일러 가라사대)",
              vmap.get((12, 1), {}).get("ko") == "여호와께서 애굽 땅에서 모세와 아론에게 일러 가라사대",
              str(vmap.get((12, 1), {}).get("ko")))
        check("12:51 Korean text (그 같은 날에 여호와께서 이스라엘 자손을 그 군대대로 ...)",
              vmap.get((12, 51), {}).get("ko") == "그 같은 날에 여호와께서 이스라엘 자손을 그 군대대로 애굽 땅에서 인도하여 내셨더라",
              str(vmap.get((12, 51), {}).get("ko")))
        check("13:22 Korean text keeps comma (낮에는 구름 기둥, 밤에는 불 기둥)",
              vmap.get((13, 22), {}).get("ko") == "낮에는 구름 기둥, 밤에는 불 기둥이 백성 앞에서 떠나지 아니하니라",
              str(vmap.get((13, 22), {}).get("ko")))
        check("14:25 WLC Hebrew has no sof pasuq in source (kept verbatim without adding one)",
              not vmap.get((14, 25), {}).get("he", "").endswith("\u05C3")
              and vmap.get((14, 25), {}).get("he", "").endswith("בְּמִצְרָֽיִם"),
              str(vmap.get((14, 25), {}).get("he"))[-30:])
        check("14:29 WLC Hebrew has no sof pasuq in source (kept verbatim without adding one)",
              not vmap.get((14, 29), {}).get("he", "").endswith("\u05C3")
              and vmap.get((14, 29), {}).get("he", "").endswith("וּמִשְּׂמֹאלָֽם"),
              str(vmap.get((14, 29), {}).get("he"))[-30:])
        check("15:1 Korean text (이 때에 모세와 이스라엘 자손이 이 노래로 여호와께 노래하니 ...)",
              vmap.get((15, 1), {}).get("ko") == "이 때에 모세와 이스라엘 자손이 이 노래로 여호와께 노래하니 일렀으되 내가 여호와를 찬송하리니 그는 높고 영화로우심이요 말과 그 탄 자를 바다에 던지셨음이로다",
              str(vmap.get((15, 1), {}).get("ko")))
        check("15:9 Korean text keeps commas (탈취물을 나누리라, ... 채우리라, ...)",
              vmap.get((15, 9), {}).get("ko") == "대적의 말이 내가 쫓아 미쳐 탈취물을 나누리라, 내가 그들로 인하여 내 마음을 채우리라, 내가 내 칼을 빼리니 내 손이 그들을 멸하리라 하였으나",
              str(vmap.get((15, 9), {}).get("ko")))
        x162 = vmap.get((16, 2), {})
        check("16:2 ketiv/qere: ketiv וילינו, qere וַיִּלּ֜וֹנוּ kept",
              x162.get("ketiv") == "וילינו" and x162.get("qere") == "וַיִּלּ֜וֹנוּ", str(x162)[:160])
        check("16:2 he carries qere reading and not the ketiv slot",
              "וַיִּלּ֜וֹנוּ" in x162.get("he", "") and "וילינו" not in x162.get("he", ""), x162.get("he", ""))
        check("16:2 he_note lists ketiv and qere",
              "וילינו" in x162.get("he_note", "") and "וַיִּלּ֜וֹנוּ" in x162.get("he_note", ""),
              str(x162.get("he_note")))
        x167 = vmap.get((16, 7), {})
        check("16:7 ketiv/qere: ketiv תלונו, qere תַלִּ֖ינוּ kept",
              x167.get("ketiv") == "תלונו" and x167.get("qere") == "תַלִּ֖ינוּ", str(x167)[:160])
        check("16:7 he carries qere reading and not the ketiv slot",
              "תַלִּ֖ינוּ" in x167.get("he", "") and "תלונו" not in x167.get("he", ""), x167.get("he", ""))
        check("16:7 he_note lists ketiv and qere",
              "תלונו" in x167.get("he_note", "") and "תַלִּ֖ינוּ" in x167.get("he_note", ""),
              str(x167.get("he_note")))
        check("16:36 Korean text (오멜은 에바 십분의 일이더라)",
              vmap.get((16, 36), {}).get("ko") == "오멜은 에바 십분의 일이더라",
              str(vmap.get((16, 36), {}).get("ko")))
        check("17:12 Korean text keeps comma (하나는 이편에서, 하나는 저편에서)",
              vmap.get((17, 12), {}).get("ko") == "모세의 팔이 피곤하매 그들이 돌을 가져다가 모세의 아래에 놓아 그로 그 위에 앉게 하고 아론과 훌이 하나는 이편에서, 하나는 저편에서 모세의 손을 붙들어 올렸더니 그 손이 해가 지도록 내려오지 아니한지라",
              str(vmap.get((17, 12), {}).get("ko")))
        check("18:27 Korean text (모세가 그 장인을 보내니 그가 자기 고향으로 돌아가니라)",
              vmap.get((18, 27), {}).get("ko") == "모세가 그 장인을 보내니 그가 자기 고향으로 돌아가니라",
              str(vmap.get((18, 27), {}).get("ko")))
        check("19:1 Korean text (이스라엘 자손이 애굽 땅에서 나올때부터 제 삼월 ...)",
              vmap.get((19, 1), {}).get("ko") == "이스라엘 자손이 애굽 땅에서 나올때부터 제 삼월 곧 그 때에 그들이 시내 광야에 이르니라",
              str(vmap.get((19, 1), {}).get("ko")))
        check("19:25 Korean text (모세가 백성에게 내려가서 그들에게 고하니라)",
              vmap.get((19, 25), {}).get("ko") == "모세가 백성에게 내려가서 그들에게 고하니라",
              str(vmap.get((19, 25), {}).get("ko")))
        check("20:1 Korean text (하나님이 이 모든 말씀으로 일러 가라사대)",
              vmap.get((20, 1), {}).get("ko") == "하나님이 이 모든 말씀으로 일러 가라사대",
              str(vmap.get((20, 1), {}).get("ko")))
        check("20:2 Korean text keeps comma (애굽 땅, 종 되었던 집)",
              vmap.get((20, 2), {}).get("ko") == "나는 너를 애굽 땅, 종 되었던 집에서 인도하여 낸 너의 하나님 여호와로라",
              str(vmap.get((20, 2), {}).get("ko")))
        check("20:26 Korean text (너는 층계로 내 단에 오르지 말라 ...)",
              vmap.get((20, 26), {}).get("ko") == "너는 층계로 내 단에 오르지 말라 네 하체가 그 위에서 드러날까 함이니라",
              str(vmap.get((20, 26), {}).get("ko")))
        check("chapters 11..20 carry no he_ref (aligned 1:1 with WLC)",
              not any((c, v) in EXPECTED_HE_REF for (c, v) in vmap if 11 <= c <= 20),
              str([r for r in he_ref_found if 11 <= r[0] <= 20][:5]))
    if loaded_n >= 30:
        # batch 3 (chapters 21..30): 21..22 versification mapped, 5 ketiv/qere verses, 17 comma verses
        check("21:1 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((21, 1), {}) and not vmap.get((21, 1), {}).get("he_note"),
              str(vmap.get((21, 1), {}).get("he_ref")))
        check("21:1 Korean text (네가 백성 앞에 세울 율례는 이러하니라)",
              vmap.get((21, 1), {}).get("ko") == "네가 백성 앞에 세울 율례는 이러하니라",
              str(vmap.get((21, 1), {}).get("ko")))
        x218 = vmap.get((21, 8), {})
        check("21:8 ketiv/qere: ketiv לא, qere ל֥וֹ kept",
              x218.get("ketiv") == "לא" and x218.get("qere") == "ל֥וֹ", str(x218)[:160])
        check("21:8 he carries qere reading and not the ketiv slot",
              "ל֥וֹ" in x218.get("he", "") and "לא" not in x218.get("he", "").replace("ל֥וֹ", ""),
              x218.get("he", ""))
        check("21:8 he_note lists ketiv and qere",
              "לא" in x218.get("he_note", "") and "ל֥וֹ" in x218.get("he_note", ""),
              str(x218.get("he_note")))
        check("21:23 Korean text keeps comma (생명은 생명으로,)",
              vmap.get((21, 23), {}).get("ko") == "그러나 다른 해가 있으면 갚되 생명은 생명으로,",
              str(vmap.get((21, 23), {}).get("ko")))
        check("21:36 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((21, 36), {}) and not vmap.get((21, 36), {}).get("he_note"),
              str(vmap.get((21, 36), {}).get("he_ref")))
        check("21:36 Korean text (그 소가 본래 받는 버릇이 있는 줄을 알고도 ...)",
              vmap.get((21, 36), {}).get("ko") == "그 소가 본래 받는 버릇이 있는 줄을 알고도 그 임자가 단속하지 아니하였으면 그는 소로 소를 갚을 것이요 죽은 것은 그의 차지가 될찌니라",
              str(vmap.get((21, 36), {}).get("ko")))
        x221 = vmap.get((22, 1), {})
        check("22:1 Korean text (사람이 소나 양을 도적질하여 잡거나 팔면 ...)",
              x221.get("ko") == "사람이 소나 양을 도적질하여 잡거나 팔면 그는 소 하나에 소 다섯으로 갚고 양 하나에 양 넷으로 갚을찌니라",
              str(x221.get("ko")))
        check("22:1 he_ref == 21:37 (KRV 22:1 = WLC 21:37)", x221.get("he_ref") == "21:37", str(x221.get("he_ref")))
        check("22:1 he is WLC 21:37 (כִּ֤י יִגְנֹֽב־אִישׁ֙ ... תַּ֥חַת הַשֶּֽׂה׃)",
              x221.get("he", "").startswith("כִּ֤י יִגְנֹֽב־אִישׁ֙") and x221.get("he", "").endswith("תַּ֥חַת הַשֶּֽׂה׃"),
              x221.get("he", "")[:70])
        check("22:1 he_note explains KRV 22:1 = WLC 21:37",
              "절 번호 차이" in x221.get("he_note", "") and "개역한글 22:1" in x221.get("he_note", "") and "WLC 21:37" in x221.get("he_note", ""),
              str(x221.get("he_note")))
        x222 = vmap.get((22, 2), {})
        check("22:2 Korean text (도적이 뚫고 들어옴을 보고 그를 쳐 죽이면 피 흘린 죄가 없으나)",
              x222.get("ko") == "도적이 뚫고 들어옴을 보고 그를 쳐 죽이면 피 흘린 죄가 없으나",
              str(x222.get("ko")))
        check("22:2 he_ref == 22:1 (KRV 22:2 = WLC 22:1)", x222.get("he_ref") == "22:1", str(x222.get("he_ref")))
        check("22:2 he is WLC 22:1 (אִם־בַּמַּחְתֶּ֛רֶת ... אֵ֥ין ל֖וֹ דָּמִֽים׃)",
              x222.get("he", "").startswith("אִם־בַּמַּחְתֶּ֛רֶת") and x222.get("he", "").endswith("אֵ֥ין ל֖וֹ דָּמִֽים׃"),
              x222.get("he", "")[:70])
        x225 = vmap.get((22, 5), {})
        check("22:5 ketiv/qere (WLC 22:4): ketiv בעירה, qere בְּעִיר֔וֹ kept",
              x225.get("ketiv") == "בעירה" and x225.get("qere") == "בְּעִיר֔וֹ", str(x225)[:160])
        check("22:5 he carries qere reading and not the ketiv slot",
              "בְּעִיר֔וֹ" in x225.get("he", "") and "בעירה" not in x225.get("he", ""), x225.get("he", ""))
        x2227 = vmap.get((22, 27), {})
        check("22:27 ketiv/qere (WLC 22:26): ketiv כסותה, qere כְסוּתוֹ֙ kept",
              x2227.get("ketiv") == "כסותה" and x2227.get("qere") == "כְסוּתוֹ֙", str(x2227)[:160])
        check("22:27 he carries qere reading and not the ketiv slot",
              "כְסוּתוֹ֙" in x2227.get("he", "") and "כסותה" not in x2227.get("he", ""), x2227.get("he", ""))
        x2231 = vmap.get((22, 31), {})
        check("22:31 Korean text (너희는 내게 거룩한 사람이 될찌니 ...)",
              x2231.get("ko") == "너희는 내게 거룩한 사람이 될찌니 들에서 짐승에게 찢긴 것의 고기를 먹지 말고 개에게 던질찌니라",
              str(x2231.get("ko")))
        check("22:31 he_ref == 22:30 (KRV 22:31 = WLC 22:30)", x2231.get("he_ref") == "22:30", str(x2231.get("he_ref")))
        refs22 = [vmap.get((22, v), {}).get("he_ref") for v in range(1, 32)]
        expected_refs22 = ["21:37"] + [f"22:{v - 1}" for v in range(2, 32)]
        check("22:1..31 he_ref == 21:37 + 22:1..30 (all 31 verses)", refs22 == expected_refs22, str(refs22[:4]))
        check("23:1 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((23, 1), {}) and not vmap.get((23, 1), {}).get("he_note"),
              str(vmap.get((23, 1), {}).get("he_ref")))
        check("23:1 Korean text (너는 허망한 풍설을 전파하지 말며 ...)",
              vmap.get((23, 1), {}).get("ko") == "너는 허망한 풍설을 전파하지 말며 악인과 연합하여 무함하는 증인이 되지 말며",
              str(vmap.get((23, 1), {}).get("ko")))
        check("23:31 Korean text keeps comma (블레셋 바다까지, 광야에서부터 ...)",
              vmap.get((23, 31), {}).get("ko") == "내가 너의 지경을 홍해에서부터 블레셋 바다까지, 광야에서부터 하수까지 정하고 그 땅의 거민을 네 손에 붙이리니 네가 그들을 네 앞에서 쫓아낼찌라",
              str(vmap.get((23, 31), {}).get("ko")))
        check("25:10 Korean text keeps commas (이 규빗 반, 광이 일 규빗 반, 고가 일 규빗 반이 ...)",
              vmap.get((25, 10), {}).get("ko") == "그들은 조각목으로 궤를 짓되 장이 이 규빗 반, 광이 일 규빗 반, 고가 일 규빗 반이 되게 하고",
              str(vmap.get((25, 10), {}).get("ko")))
        check("27:1 Korean text keeps commas (오 규빗, 광이 오 규빗의 단을 ...)",
              vmap.get((27, 1), {}).get("ko") == "너는 조각목으로 장이 오 규빗, 광이 오 규빗의 단을 만들되 네모 반듯하게 하며 고는 삼 규빗으로 하고",
              str(vmap.get((27, 1), {}).get("ko")))
        x2711 = vmap.get((27, 11), {})
        check("27:11 ketiv/qere: ketiv ועמדו, qere וְעַמּוּדָ֣יו kept",
              x2711.get("ketiv") == "ועמדו" and x2711.get("qere") == "וְעַמּוּדָ֣יו", str(x2711)[:160])
        check("27:11 he carries qere reading and not the ketiv slot",
              "וְעַמּוּדָ֣יו" in x2711.get("he", "") and "ועמדו" not in x2711.get("he", ""), x2711.get("he", ""))
        check("28:10 Korean text keeps comma (한 보석에, 나머지 여섯 이름은 ...)",
              vmap.get((28, 10), {}).get("ko") == "그들의 연치대로 여섯 이름을 한 보석에, 나머지 여섯 이름은 다른 보석에",
              str(vmap.get((28, 10), {}).get("ko")))
        x2828 = vmap.get((28, 28), {})
        check("28:28 ketiv/qere: ketiv מטבעתו, qere מִֽטַּבְּעֹתָ֞יו kept",
              x2828.get("ketiv") == "מטבעתו" and x2828.get("qere") == "מִֽטַּבְּעֹתָ֞יו", str(x2828)[:160])
        check("28:28 he carries qere reading and not the ketiv slot",
              "מִֽטַּבְּעֹתָ֞יו" in x2828.get("he", "") and "מטבעתו" not in x2828.get("he", ""), x2828.get("he", ""))
        check("28:34 Korean text keeps commas (한 금방울, 한 석류, ...)",
              vmap.get((28, 34), {}).get("ko") == "그 옷 가장자리로 돌아가며 한 금방울, 한 석류, 한 금방울, 한 석류가 있게 하라",
              str(vmap.get((28, 34), {}).get("ko")))
        check("30:2 Korean text keeps commas (일 규빗, 광이 일 규빗으로 ...)",
              vmap.get((30, 2), {}).get("ko") == "장이 일 규빗, 광이 일 규빗으로 네모 반듯하게 하고 고는 이 규빗으로 하며 그 뿔을 그것과 연하게 하고",
              str(vmap.get((30, 2), {}).get("ko")))
        check("30:38 Korean text (무릇 맡으려고 이같은 것을 만드는 자는 그 백성 중에서 끊쳐지리라)",
              vmap.get((30, 38), {}).get("ko") == "무릇 맡으려고 이같은 것을 만드는 자는 그 백성 중에서 끊쳐지리라",
              str(vmap.get((30, 38), {}).get("ko")))
        check("chapters 23..30 carry no he_ref (aligned 1:1 with WLC)",
              not any((c, v) in EXPECTED_HE_REF for (c, v) in vmap if 23 <= c <= 30),
              str([r for r in he_ref_found if 23 <= r[0] <= 30][:5]))
        check("chapters 21..30: he_ref only at 22:1..31 (31 verses)",
              sorted(r for r in he_ref_found if 21 <= r[0] <= 30) == [(22, v) for v in range(1, 32)],
              str([r for r in he_ref_found if 21 <= r[0] <= 30][:5]))
    if loaded_n >= 40:
        # batch 4 (chapters 31..40): aligned 1:1 with WLC, 4 ketiv/qere verses, 11 comma verses, 39:30 「」, 34:6 no sof pasuq
        check("31:1 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((31, 1), {}) and not vmap.get((31, 1), {}).get("he_note"),
              str(vmap.get((31, 1), {}).get("he_ref")))
        check("31:1 Korean text (opening verse of batch 4)",
              vmap.get((31, 1), {}).get("ko") == '여호와께서 모세에게 일러 가라사대',
              str(vmap.get((31, 1), {}).get("ko")))
        check("31:18 Korean text (last verse of ch31)",
              vmap.get((31, 18), {}).get("ko") == '여호와께서 시내산 위에서 모세에게 이르시기를 마치신 때에 증거판 둘을 모세에게 주시니 이는 돌판이요 하나님이 친히 쓰신 것이더라',
              str(vmap.get((31, 18), {}).get("ko")))
        x3219 = vmap.get((32, 19), {})
        check("32:19 ketiv/qere: ketiv מידו, qere מִיָּדָיו֙ kept",
              x3219.get("ketiv") == 'מידו' and x3219.get("qere") == 'מִיָּדָיו֙', str(x3219)[:160])
        check("32:19 he carries qere reading and not the ketiv slot",
              'מִיָּדָיו֙' in x3219.get("he", "") and 'מידו' not in x3219.get("he", ""), x3219.get("he", ""))
        check("32:19 he_note lists ketiv and qere",
              'מידו' in x3219.get("he_note", "") and 'מִיָּדָיו֙' in x3219.get("he_note", ""),
              str(x3219.get("he_note")))
        check("32:27 Korean text keeps commas (각 사람이 그 형제를, ...)",
              vmap.get((32, 27), {}).get("ko") == '모세가 그들에게 이르되 이스라엘의 하나님 여호와께서 이같이 말씀하시기를 너희는 각각 허리에 칼을 차고 진 이 문에서 저 문까지 왕래하며 각 사람이 그 형제를, 각 사람이 그 친구를, 각 사람이 그 이웃을 도륙하라 하셨느니라',
              str(vmap.get((32, 27), {}).get("ko")))
        x346 = vmap.get((34, 6), {})
        check("34:6 WLC Hebrew has no sof pasuq in source (kept verbatim without adding one)",
              not x346.get("he", "").endswith("\u05C3") and x346.get("he", "") == 'וַיַּעֲבֹ֨ר יְהוָ֥ה ׀ עַל־פָּנָיו֮ וַיִּקְרָא֒ יְהוָ֣ה ׀ יְהוָ֔ה אֵ֥ל רַח֖וּם וְחַנּ֑וּן אֶ֥רֶךְ אַפַּ֖יִם וְרַב־חֶ֥סֶד וֶאֱמֶֽת ׀',
              str(x346.get("he", ""))[-40:])
        check("35:21 Korean text keeps comma (모든 것을 위하여, 거룩한 옷을 위하여 ...)",
              vmap.get((35, 21), {}).get("ko") == '무릇 마음이 감동된 자와 무릇 자원하는 자가 와서 성막을 짓기 위하여 그 속에서 쓸 모든 것을 위하여, 거룩한 옷을 위하여 예물을 가져 여호와께 드렸으니',
              str(vmap.get((35, 21), {}).get("ko")))
        x378 = vmap.get((37, 8), {})
        check("37:8 ketiv/qere: ketiv קצוותו, qere קְצוֹתָֽיו kept",
              x378.get("ketiv") == 'קצוותו' and x378.get("qere") == 'קְצוֹתָֽיו', str(x378)[:160])
        check("37:8 he carries qere reading and not the ketiv slot",
              'קְצוֹתָֽיו' in x378.get("he", "") and 'קצוותו' not in x378.get("he", ""), x378.get("he", ""))
        check("37:8 Korean text keeps commas (한 그룹은 이편 끝에, 한 그룹은 저편 끝에 ...)",
              vmap.get((37, 8), {}).get("ko") == '한 그룹은 이편 끝에, 한 그룹은 저편 끝에 곧 속죄소와 한 덩이로 그 양편에 만들었으니',
              str(vmap.get((37, 8), {}).get("ko")))
        x394 = vmap.get((39, 4), {})
        check("39:4 ketiv/qere: ketiv קצוותו, qere קְצוֹתָ֖יו kept",
              x394.get("ketiv") == 'קצוותו' and x394.get("qere") == 'קְצוֹתָ֖יו', str(x394)[:160])
        check("39:4 he carries qere reading and not the ketiv slot",
              'קְצוֹתָ֖יו' in x394.get("he", "") and 'קצוותו' not in x394.get("he", ""), x394.get("he", ""))
        check("39:9 Korean text keeps comma (한 뼘, 광이 한 뼘으로 ...)",
              vmap.get((39, 9), {}).get("ko") == '그것의 장이 한 뼘, 광이 한 뼘으로 네모 반듯하고 두 겹이며',
              str(vmap.get((39, 9), {}).get("ko")))
        check("39:30 Korean text keeps 낫표 「여호와께 성결」",
              vmap.get((39, 30), {}).get("ko") == '그들이 또 정금으로 거룩한 패를 만들고 인을 새김 같이 그 위에 「여호와께 성결」이라 새기고',
              str(vmap.get((39, 30), {}).get("ko")))
        x3933 = vmap.get((39, 33), {})
        check("39:33 ketiv/qere: ketiv בריחו, qere בְּרִיחָ֖יו kept",
              x3933.get("ketiv") == 'בריחו' and x3933.get("qere") == 'בְּרִיחָ֖יו', str(x3933)[:160])
        check("39:33 he carries qere reading and not the ketiv slot",
              'בְּרִיחָ֖יו' in x3933.get("he", "") and 'בריחו' not in x3933.get("he", ""), x3933.get("he", ""))
        check("40:38 Korean text (last verse of Exodus)",
              vmap.get((40, 38), {}).get("ko") == '낮에는 여호와의 구름이 성막 위에 있고 밤에는 불이 그 구름 가운데 있음을 이스라엘의 온 족속이 그 모든 행하는 길에서 친히 보았더라',
              str(vmap.get((40, 38), {}).get("ko")))
        check("chapters 31..40 carry no he_ref (aligned 1:1 with WLC)",
              not any((c, v) in EXPECTED_HE_REF for (c, v) in vmap if 31 <= c <= 40),
              str([r for r in he_ref_found if 31 <= r[0] <= 40][:5]))
        check("chapters 31..40: he_ref count 0", not any(31 <= r[0] <= 40 for r in he_ref_found))
    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("no ko_omitted verses in Exodus (loaded chapters)",
          omitted_found == [], str(omitted_found))

    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} — {passed}/{len(checks)} checks passed")
    print(f"CHAPTERS: {loaded_n}/{TOTAL_CHAPTERS}" + (f" — next: {loaded_n + 1}" if loaded_n < TOTAL_CHAPTERS else " — complete"))
    if failed:
        for name, _, detail in failed:
            print(f"  FAILED: {name} {detail}")
        sys.exit(1)


if __name__ == "__main__":
    main()
