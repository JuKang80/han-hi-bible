#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Leviticus sequential data (data/books/lev.json).

Works for any number of chapters present (first batch 1..10; later 11..20, 21..27).

Checks (exit non-zero on any failure):
  1. index.json LEV entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 27, is_partial) + lev.json structure,
     chapters 1..N, contiguous verse numbers; GEN stays first, EXO second, LEV
     third (after EXO, before the New Testament) and the 27 NT entries
     (MAT .. REV) are present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Leviticus 1..27 has none — the pinned 1961
     sqlite source has a row for all 859 KRV verse slots through chapter 27;
     whole book 859).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — in chapters 1..10 all 252 verses
     do; in chapters 11..20 WLC 4.20 has no sof pasuq at 18:17 and 19:1; in
     chapters 21..27 at 26:7 — those three verses are kept verbatim without it
     (whole-book exceptions: 18:17, 19:1, 26:7; 856/859 end with sof pasuq).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Lev.xml (openscriptures/morphhb, when --wlc is given), using the
     versification mapping KRV 6:1..7 = WLC 5:20..26 and KRV 6:8..30 = WLC 6:1..23
     (`he_ref`; 30 verses) — every WLC verse 1..N is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Leviticus 1..10: 252 WLC / 252 KRV verse
     slots; 11..20: 348 / 348; 21..27: 259 / 259; loaded 1..27: 859 / 859 —
     whole book 859 / 859).
  8. The commas printed in 4:17, 6:20, 9:7 (chapters 1..10), 12:8, 14:22,
     14:31, 15:15, 15:30 (chapters 11..20) and 23:38, 24:20 (chapters 21..27)
     are kept verbatim; Leviticus 1..27 has no parentheses, square brackets,
     낫표 or ellipsis (1961).
     A WLC word with an inline large-letter <seg> (11:42 גָּח֜וֹן) is parsed in
     full (seg text + tail included in the word), not truncated.
  9. Ketiv/qere: 9:22 (chapters 1..10, ketiv ידו, qere יָדָ֛יו), 11:21
     (ketiv לא, qere ל֤וֹ), 16:21 (ketiv ידו, qere יָדָ֗יו) in chapters 11..20,
     and 21:5 (ketiv יקרחה, qere יִקְרְח֤וּ), 25:30 (ketiv לא, qere ל֣וֹ) in
     chapters 21..27 — `he` carries the qere reading and each verse keeps
     ketiv, qere and he_note fields (whole book: five ketiv/qere verses).
 10. Versification: he_ref/he_note on exactly the 30 verses 6:1..30
     (6:1..7 = WLC 5:20..26, 6:8..30 = WLC 6:1..23); chapters 1..5 and 7..10
     have no ref difference (whole book: only chapter 6).

Usage:
  python3 scripts/verify_lev_data.py \
      --data data/books/lev.json --index data/index.json \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Lev.xml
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
EXPECTED_WLC_LEV_SHA256 = "e21e70265c9ef500182f8ccb4f4e1186e5a79e1169d24cef23cc479baf07b191"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 859
EXPECTED_KRV_VERSES = 859
TOTAL_CHAPTERS = 27
EXPECTED_CHAPTER_VERSE_COUNTS = [
    17, 16, 17, 35, 26, 23, 38, 36, 24, 20,
    47, 8, 59, 57, 33, 34, 16, 30, 37, 27,
    24, 33, 44, 23, 55, 46, 34,
]
# Verse slots follow 개역한글(1961) numbering: KRV 5 has 19 verses (WLC 26) and
# KRV 6 has 30 verses (WLC 23).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    17, 16, 17, 35, 19, 30, 38, 36, 24, 20,
    47, 8, 59, 57, 33, 34, 16, 30, 37, 27,
    24, 33, 44, 23, 55, 46, 34,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(18, 17), (19, 1), (26, 7)]


def wlc_ref_for(ch: int, v: int) -> tuple[int, int]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse carrying it."""
    if ch == 6:
        if v <= 7:
            return (5, v + 19)   # 개역한글 6:1..7 = WLC 5:20..26
        return (6, v - 7)        # 개역한글 6:8..30 = WLC 6:1..23
    return (ch, v)


EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):  # all 27 chapters (only chapter 6 differs)
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _wc, _wv = wlc_ref_for(_ch, _v)
        if (_wc, _wv) != (_ch, _v):
            EXPECTED_HE_REF[(_ch, _v)] = f"{_wc}:{_wv}"

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
# Per-chapter verse counts carrying paseq / maqqef (WLC Lev.xml, chapters 1..27).
EXPECTED_PASEQ_BY_CHAPTER = [0, 0, 0, 2, 2, 0, 4, 3, 0, 7, 7, 1, 8, 3, 1, 3, 0, 0, 1, 2, 1, 1, 3, 0, 2, 0, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [16, 13, 15, 34, 24, 21, 30, 33, 21, 17, 42, 6, 54, 50, 32, 33, 15, 28, 31, 26, 22, 28, 38, 18, 46, 38, 31]
EXPECTED_PASEQ_VERSES = sum(EXPECTED_PASEQ_BY_CHAPTER)
EXPECTED_MAQQEF_VERSES = sum(EXPECTED_MAQQEF_BY_CHAPTER)

# Ketiv/qere in chapters 1..27: (chapter, verse) -> [(ketiv, qere), ...].
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (9, 22): [("ידו", "יָדָ֛יו")],
    (11, 21): [("לא", "ל֤וֹ")],
    (16, 21): [("ידו", "יָדָ֗יו")],
    (21, 5): [("יקרחה", "יִקְרְח֤וּ")],
    (25, 30): [("לא", "ל֣וֹ")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES = [
    (4, 17), (6, 20), (9, 7),
    (12, 8), (14, 22), (14, 31), (15, 15), (15, 30),
    (23, 38), (24, 20),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_GEN_ENTRY = {
    "code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT",
    "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533,
    "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_EXO_ENTRY = {
    "code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT",
    "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213,
    "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json",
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
    """Reading text only (qere at the ketiv slot), same rules as build_lev_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            # include inline <seg> text/tail inside a word (e.g. Lev 11:42 גָּח֜<seg type="x-large">וֹ</seg>ן)
            wtxt = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
            )
            append_word(out, wtxt.strip().replace("/", ""), after_maqqef)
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
    ap.add_argument("--data", default="data/books/lev.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Lev.xml")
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
    check("index has at least 30 book entries (GEN + EXO + LEV + 27 NT)", len(entries) >= 30, str(len(entries)))
    lev_entries = [b for b in entries if b.get("code") == "LEV" or b.get("slug") == "lev"]
    check("index has exactly one LEV entry", len(lev_entries) == 1, str(len(lev_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    if entries:
        check("GEN stays the first entry", entries[0] == EXPECTED_GEN_ENTRY,
              str(entries[0]))
        check("EXO stays the second entry (after GEN, before NT)", entries[1] == EXPECTED_EXO_ENTRY if len(entries) > 1 else False,
              str(entries[1] if len(entries) > 1 else None))
        check("LEV is the third entry (after EXO, before NT)", entries[2].get("slug") == "lev" if len(entries) > 2 else False,
              str(entries[2].get("slug") if len(entries) > 2 else None))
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
    if lev_entries:
        entry = lev_entries[0]
        check("index LEV path", entry.get("path") == "data/books/lev.json")
        check("index LEV slug", entry.get("slug") == "lev")
        check("index LEV name", entry.get("name") == "레위기")
        check("index LEV name_en", entry.get("name_en") == "Leviticus")
        check("index LEV testament OT", entry.get("testament") == "OT")
        check("index LEV chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index LEV total_chapters == 27", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index LEV is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index LEV editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index LEV he_is_translation = false", entry.get("he_is_translation") is False)
        check("index LEV verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index LEV ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index LEV he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code LEV", data["book"]["code"] == "LEV")
    check("book slug lev", data["book"]["slug"] == "lev")
    check("book name 레위기", data["book"]["name"] == "레위기")
    check("book name_en Leviticus", data["book"].get("name_en") == "Leviticus")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 27", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check("data chapters length >= 1 and <= 27", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))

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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='LEV'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Lev.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_LEV_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Lev"]', OSIS_NS)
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
            # ketiv/qere fields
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
    check("verse-number difference verses (he_ref + he_note) match expected", sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("chapters 1..27 have no verse-number difference except chapter 6",
          not any(c != 6 for c, _v in he_ref_found), str([r for r in he_ref_found if r[0] != 6]))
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
    check("every verse ends with sof pasuq except WLC 4.20 Lev 18:17, 19:1, 26:7 (source has none)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present (18:17, 19:1, 26:7 for loaded chapters)",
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
        check("sqlite LEV rows == 859", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Lev.xml (reading text, versification-aware)", he_mismatch == 0, str(he_mismatch))
        check("Lev.xml WLC verses == 859", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            wlc_ref_for(c, v)
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        ]
        check("every KRV slot maps to a distinct WLC verse (1..loaded)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)}")
        if loaded_n >= 6:
            check(f"mapped WLC refs cover WLC Lev 1..{loaded_n} source exactly once",
                  set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
                  f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = [k for k in krv_src if k[0] <= loaded_n]
            wlc_batch = [k for k in wlc_src if k[0] <= loaded_n]
            check(f"source Leviticus 1..{loaded_n}: KRV and WLC verse totals match {expected_slots} slots",
                  len(krv_batch) == expected_slots and len(wlc_batch) == expected_slots,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_slots}")
            check(f"source Leviticus 1..{loaded_n}: no unmapped KRV verse (ko_omitted none)",
                  all(wlc_ref_for(*k) in wlc_src for k in krv_batch) and not EXPECTED_KO_OMITTED_ALL,
                  "mapping gap")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_lev = json.dumps(data, ensure_ascii=False)
    check("lev.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_lev and '\"badge\":\"번역본\"' not in raw_lev)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_LEV_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("lev.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 2), (1, 17), (2, 1), (3, 1), (4, 17), (5, 1), (5, 19),
            (6, 1), (6, 7), (6, 8), (6, 13), (6, 20), (6, 30), (7, 1), (9, 7),
            (9, 22), (10, 20), (11, 1), (11, 21), (12, 8), (14, 22), (14, 31),
            (15, 15), (15, 30), (16, 1), (16, 21), (18, 17), (19, 1), (20, 1), (20, 27),
            (21, 5), (21, 24), (22, 33), (23, 38), (23, 44), (24, 20), (24, 23),
            (25, 30), (25, 55), (26, 7), (26, 46), (27, 34)]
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
    check("bracketed verses in loaded Leviticus chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Leviticus chapters (1961): none, matches expected",
          paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (4:17, 6:20, 9:7, 12:8, 14:22, 14:31, 15:15, 15:30, 23:38, 24:20)",
          comma_found == expected_commas, f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Leviticus chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Leviticus chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "여호와께서 회막에서 모세를 부르시고 그에게 일러 가라사대",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיִּקְרָ֖א אֶל־מֹשֶׁ֑ה ... לֵאמֹֽר׃)",
              vmap.get((1, 1), {}).get("he") == "וַיִּקְרָ֖א אֶל־מֹשֶׁ֑ה וַיְדַבֵּ֤ר יְהוָה֙ אֵלָ֔יו מֵאֹ֥הֶל מוֹעֵ֖ד לֵאמֹֽר׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (이스라엘 자손에게 고하여 이르라 ...)",
              vmap.get((1, 2), {}).get("ko") == "이스라엘 자손에게 고하여 이르라 너희 중에 누구든지 여호와께 예물을 드리려거든 생축 중에서 소나 양으로 예물을 드릴찌니라",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:17 Korean text (last verse of ch1, 번제를 삼을찌니라)",
              vmap.get((1, 17), {}).get("ko") == "또 그 날개 자리에서 그 몸을 찢되 아주 찢지 말고 제사장이 그것을 단 윗 불 위의 나무 위에 살라 번제를 삼을찌니 이는 화제라 여호와께 향기로운 냄새니라",
              str(vmap.get((1, 17), {}).get("ko")))
    if loaded_n >= 4:
        check("4:17 Korean text keeps comma (여호와 앞, 장 앞에)",
              vmap.get((4, 17), {}).get("ko") == "그 제사장이 손가락으로 그 피를 찍어 여호와 앞, 장 앞에 일곱 번 뿌릴 것이며",
              str(vmap.get((4, 17), {}).get("ko")))
    if loaded_n >= 5:
        x519 = vmap.get((5, 19), {})
        check("5:19 Korean text (last verse of KRV ch5)",
              x519.get("ko") == "이는 속건제니 그가 실로 여호와 앞에 범과함이니라",
              str(x519.get("ko")))
        check("5:19 aligned 1:1 (no he_ref)", "he_ref" not in x519 and not x519.get("he_note"),
              str(x519.get("he_ref")))
    if loaded_n >= 6:
        x61 = vmap.get((6, 1), {})
        check("6:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              x61.get("ko") == "여호와께서 모세에게 일러 가라사대",
              str(x61.get("ko")))
        check("6:1 he_ref == 5:20 (KRV 6:1 = WLC 5:20)", x61.get("he_ref") == "5:20", str(x61.get("he_ref")))
        check("6:1 he is WLC 5:20 (וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃)",
              x61.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃",
              str(x61.get("he")))
        check("6:1 he_note explains KRV 6:1 = WLC 5:20",
              "절 번호 차이" in x61.get("he_note", "") and "개역한글 6:1" in x61.get("he_note", "") and "WLC 5:20" in x61.get("he_note", ""),
              str(x61.get("he_note")))
        x67 = vmap.get((6, 7), {})
        check("6:7 Korean text (제사장은 여호와 앞에서 그를 위하여 속죄한즉 ...)",
              x67.get("ko") == "제사장은 여호와 앞에서 그를 위하여 속죄한즉 그는 무슨 허물이든지 사함을 얻으리라",
              str(x67.get("ko")))
        check("6:7 he_ref == 5:26 (KRV 6:7 = WLC 5:26, last verse of WLC ch5)",
              x67.get("he_ref") == "5:26" and x67.get("he", "").endswith("לְאַשְׁמָ֥ה בָֽהּ׃"),
              f"{x67.get('he_ref')} / {x67.get('he')[-25:]}")
        x68 = vmap.get((6, 8), {})
        check("6:8 Korean text (여호와께서 모세에게 일러 가라사대 — WLC 6:1)",
              x68.get("ko") == "여호와께서 모세에게 일러 가라사대",
              str(x68.get("ko")))
        check("6:8 he_ref == 6:1 (KRV 6:8 = WLC 6:1)", x68.get("he_ref") == "6:1", str(x68.get("he_ref")))
        check("6:8 he is WLC 6:1 (וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃)",
              x68.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃",
              str(x68.get("he")))
        check("6:8 he_note explains KRV 6:8 = WLC 6:1",
              "절 번호 차이" in x68.get("he_note", "") and "개역한글 6:8" in x68.get("he_note", "") and "WLC 6:1" in x68.get("he_note", ""),
              str(x68.get("he_note")))
        x620 = vmap.get((6, 20), {})
        check("6:20 Korean text keeps comma (그 절반은 아침에, 절반은 저녁에)",
              x620.get("ko") == "아론과 그 자손이 기름 부음을 받는 날에 여호와께 드릴 예물은 이러하니라 고운 가루 에바 십분 일을 항상 드리는 소제물로 삼아 그 절반은 아침에, 절반은 저녁에 드리되",
              str(x620.get("ko")))
        check("6:20 he_ref == 6:13 (KRV 6:20 = WLC 6:13)", x620.get("he_ref") == "6:13", str(x620.get("he_ref")))
        check("6:20 he is WLC 6:13 (זֶ֡ה קָרְבַּן֩ אַהֲרֹ֨ן ... וּמַחֲצִיתָ֖הּ בָּעָֽרֶב׃)",
              x620.get("he", "").startswith("זֶ֡ה קָרְבַּן֩ אַהֲרֹ֨ן") and x620.get("he", "").endswith("וּמַחֲצִיתָ֖הּ בָּעָֽרֶב׃"),
              x620.get("he", "")[:70])
        x630 = vmap.get((6, 30), {})
        check("6:30 he_ref == 6:23 (KRV 6:30 = WLC 6:23, last verse of WLC ch6)", x630.get("he_ref") == "6:23", str(x630.get("he_ref")))
        check("6:30 Korean text (그러나 피를 가지고 회막에 들어가 ...)",
              x630.get("ko") == "그러나 피를 가지고 회막에 들어가 성소에서 속하게 한 속죄제 희생의 고기는 먹지 못할찌니 불사를찌니라",
              str(x630.get("ko")))
        refs6 = [vmap.get((6, v), {}).get("he_ref") for v in range(1, 31)]
        expected_refs6 = [f"5:{19 + v}" for v in range(1, 8)] + [f"6:{v - 7}" for v in range(8, 31)]
        check("6:1..30 he_ref == 5:20..26 + 6:1..23 (all 30 verses)", refs6 == expected_refs6, str(refs6[:8]))
        check("chapters 1..5 carry no he_ref (aligned 1:1 with WLC)",
              not any((c, v) in EXPECTED_HE_REF for (c, v) in vmap if c <= 5))
    if loaded_n >= 7:
        x71 = vmap.get((7, 1), {})
        check("7:1 Korean text (속건제의 규례는 이러하니라 이는 지극히 거룩하니)",
              x71.get("ko") == "속건제의 규례는 이러하니라 이는 지극히 거룩하니",
              str(x71.get("ko")))
        check("7:1 WLC Hebrew text (וְזֹ֥את תּוֹרַ֖ת הָאָשָׁ֑ם קֹ֥דֶשׁ קָֽדָשִׁ֖ים הֽוּא׃)",
              x71.get("he") == "וְזֹ֥את תּוֹרַ֖ת הָאָשָׁ֑ם קֹ֥דֶשׁ קָֽדָשִׁ֖ים הֽוּא׃",
              str(x71.get("he")))
        check("7:1 aligned 1:1 (no he_ref)", "he_ref" not in x71 and not x71.get("he_note"),
              str(x71.get("he_ref")))
    if loaded_n >= 9:
        check("9:7 Korean text keeps comma (너를 위하여, 백성을 위하여)",
              vmap.get((9, 7), {}).get("ko") == "그가 또 아론에게 이르되 너는 단에 나아가 네 속죄제와 네 번제를 드려서 너를 위하여, 백성을 위하여 속하고 또 백성의 예물을 드려서 그들을 위하여 속하되 무릇 여호와의 명대로 하라",
              str(vmap.get((9, 7), {}).get("ko")))
        x922 = vmap.get((9, 22), {})
        check("9:22 Korean text (아론이 백성을 향하여 손을 들어 축복함으로 ...)",
              x922.get("ko") == "아론이 백성을 향하여 손을 들어 축복함으로 속죄제와 번제와 화목제를 필하고 내려오니라",
              str(x922.get("ko")))
        check("9:22 ketiv/qere: ketiv ידו, qere יָדָ֛יו kept",
              x922.get("ketiv") == "ידו" and x922.get("qere") == "יָדָ֛יו", str(x922)[:160])
        check("9:22 he carries qere reading and not the ketiv slot",
              "יָדָ֛יו" in x922.get("he", "") and "ידו" not in x922.get("he", ""), x922.get("he", ""))
        check("9:22 he_note lists ketiv and qere",
              "ידו" in x922.get("he_note", "") and "יָדָ֛יו" in x922.get("he_note", ""),
              str(x922.get("he_note")))
        check("9:22 is WLC 9:22 (aligned 1:1, no he_ref)",
              "he_ref" not in x922 and x922.get("he", "").startswith("וַיִּשָּׂ֨א אַהֲרֹ֧ן אֶת־יָדָ֛יו"),
              str(x922.get("he_ref")))
    if loaded_n >= 10:
        check("10:20 Korean text (last verse of Leviticus 1..10)",
              vmap.get((10, 20), {}).get("ko") == "모세가 그 말을 듣고 좋게 여겼더라",
              str(vmap.get((10, 20), {}).get("ko")))
        check("chapters 7..10 carry no he_ref (aligned 1:1 with WLC)",
              not any((c, v) in EXPECTED_HE_REF for (c, v) in vmap if 7 <= c <= 10),
              str([r for r in he_ref_found if 7 <= r[0] <= 10][:5]))
        check("chapters 1..10: he_ref only at 6:1..30 (30 verses)",
              sorted(r for r in he_ref_found if r[0] <= 10) == [(6, v) for v in range(1, 31)],
              str([r for r in he_ref_found if r[0] <= 10][:5]))

    if loaded_n >= 11:
        x111 = vmap.get((11, 1), {})
        check("11:1 Korean text (여호와께서 모세와 아론에게 고하여 그들에게 이르시되)",
              x111.get("ko") == "여호와께서 모세와 아론에게 고하여 그들에게 이르시되",
              str(x111.get("ko")))
        check("11:1 WLC Hebrew text (וַיְדַבֵּ֧ר יְהוָ֛ה אֶל־מֹשֶׁ֥ה וְאֶֽל־אַהֲרֹ֖ן ...)",
              x111.get("he", "").startswith("וַיְדַבֵּ֧ר יְהוָ֛ה אֶל־מֹשֶׁ֥ה וְאֶֽל־אַהֲרֹ֖ן") and x111.get("he", "").endswith("אֲלֵהֶֽם׃"),
              str(x111.get("he")))
        check("11:1 aligned 1:1 (no he_ref)", "he_ref" not in x111 and not x111.get("he_note"),
              str(x111.get("he_ref")))
        x1121 = vmap.get((11, 21), {})
        check("11:21 ketiv/qere: ketiv לא, qere ל֤וֹ kept",
              x1121.get("ketiv") == "לא" and x1121.get("qere") == "ל֤וֹ", str(x1121)[:200])
        check("11:21 he carries qere reading (ל֤וֹ) and no bare ketiv לא",
              "ל֤וֹ" in x1121.get("he", "") and "לא" not in x1121.get("he", "").replace("ל֤וֹ", ""),
              x1121.get("he", ""))
        check("11:21 he_note lists ketiv and qere",
              "לא" in x1121.get("he_note", "") and "ל֤וֹ" in x1121.get("he_note", ""),
              str(x1121.get("he_note")))
        check("11:21 is WLC 11:21 (aligned 1:1, no he_ref)",
              "he_ref" not in x1121 and "אֲשֶׁר־ל֤וֹ כְרָעַ֨יִם֙" in x1121.get("he", ""),
              str(x1121.get("he_ref")))
        x1142 = vmap.get((11, 42), {})
        check("11:42 WLC large-letter word preserved in full (גָּח֜וֹן — nested <seg type=\"x-large\">וֹ</seg> + final ן, not truncated גָּח֜)",
              "גָּח֜וֹן" in x1142.get("he", "") and "גָּח֜ וְכֹ֣ל" not in x1142.get("he", ""),
              x1142.get("he", "")[:60])
        check("11:47 Korean text (last verse of chapter 11)",
              vmap.get((11, 47), {}).get("ko") == "부정하고 정한 것과 먹을 생물과 먹지 못할 생물을 분별한 것이니라",
              str(vmap.get((11, 47), {}).get("ko")))
        check("12:8 Korean text keeps comma (하나는 번제물로, 하나는 속죄 제물로)",
              vmap.get((12, 8), {}).get("ko") == "그 여인의 힘이 어린 양에 미치지 못하거든 산비둘기 둘이나 집비둘기 새끼 둘을 가져다가 하나는 번제물로, 하나는 속죄 제물로 삼을 것이요 제사장은 그를 위하여 속할찌니 그가 정결하리라",
              str(vmap.get((12, 8), {}).get("ko")))
        check("12:8 Korean text has 8 verses in chapter 12",
              vmap.get((12, 8), {}).get("v") == 8 and vmap.get((12, 9)) is None)
    if loaded_n >= 14:
        check("14:22 Korean text keeps comma (하나는 속죄 제물로, 하나는 번제물로)",
              vmap.get((14, 22), {}).get("ko") == "그 힘이 미치는대로 산비둘기 둘이나 집비둘기 새끼 둘을 취하되 하나는 속죄 제물로, 하나는 번제물로 삼아",
              str(vmap.get((14, 22), {}).get("ko")))
        check("14:31 Korean text keeps comma (하나는 속죄제로, 하나는 소제와 함께 번제로)",
              vmap.get((14, 31), {}).get("ko") == "곧 그 힘이 미치는 것의 하나는 속죄제로, 하나는 소제와 함께 번제로 드릴 것이요 제사장은 정결함을 받을 자를 위하여 여호와 앞에 속죄할찌니",
              str(vmap.get((14, 31), {}).get("ko")))
    if loaded_n >= 15:
        check("15:15 Korean text keeps comma (하나는 속죄제로, 하나는 번제로)",
              vmap.get((15, 15), {}).get("ko") == "제사장은 그 하나는 속죄제로, 하나는 번제로 드려 그의 유출병을 인하여 여호와 앞에 속죄할찌니라",
              str(vmap.get((15, 15), {}).get("ko")))
        check("15:30 Korean text keeps comma (하나는 속죄제로, 하나는 번제로)",
              vmap.get((15, 30), {}).get("ko") == "제사장은 그 하나는 속죄제로, 하나는 번제로 드려 유출로 부정한 여인을 위하여 여호와 앞에 속할찌니라",
              str(vmap.get((15, 30), {}).get("ko")))
    if loaded_n >= 16:
        x1621 = vmap.get((16, 21), {})
        check("16:21 ketiv/qere: ketiv ידו, qere יָדָ֗יו kept",
              x1621.get("ketiv") == "ידו" and x1621.get("qere") == "יָדָ֗יו", str(x1621)[:200])
        check("16:21 he carries qere reading (יָדָ֗יו) and not the ketiv",
              "יָדָ֗יו" in x1621.get("he", "") and "ידו" not in x1621.get("he", ""),
              x1621.get("he", ""))
        check("16:21 he_note lists ketiv and qere",
              "ידו" in x1621.get("he_note", "") and "יָדָ֗יו" in x1621.get("he_note", ""),
              str(x1621.get("he_note")))
        check("16:21 is WLC 16:21 (aligned 1:1, no he_ref)",
              "he_ref" not in x1621 and x1621.get("he", "").startswith("וְסָמַ֨ךְ אַהֲרֹ֜ן אֶת־שְׁתֵּ֣י יָדָ֗יו"),
              str(x1621.get("he_ref")))
        x1634 = vmap.get((16, 34), {})
        check("16:34 Korean text (last verse of chapter 16)",
              x1634.get("ko") == "이는 너희의 영원히 지킬 규례라 이스라엘 자손의 모든 죄를 위하여 일년 일차 속죄할 것이니라 아론이 여호와께서 모세에게 명하신대로 행하니라",
              str(x1634.get("ko")))
    if loaded_n >= 18:
        x1817 = vmap.get((18, 17), {})
        check("18:17 WLC has no sof pasuq (kept verbatim, ends ... זִמָּ֥ה הִֽוא)",
              isinstance(x1817.get("he"), str) and not x1817.get("he", "").endswith("׃")
              and x1817.get("he", "").endswith("זִמָּ֥ה הִֽוא"),
              x1817.get("he", "")[-20:])
        check("18:17 Korean text (너는 여인과 그 여인의 딸의 하체를 아울러 범치 말며 ...)",
              str(x1817.get("ko", "")).startswith("너는 여인과 그 여인의 딸의 하체를 아울러 범치 말며") and str(x1817.get("ko", "")).endswith("이는 악행이니라"),
              str(x1817.get("ko"))[:60])
    if loaded_n >= 19:
        x191 = vmap.get((19, 1), {})
        check("19:1 WLC has no sof pasuq (kept verbatim, וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר)",
              x191.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר" and not x191.get("he", "").endswith("׃"),
              str(x191.get("he")))
        check("19:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              x191.get("ko") == "여호와께서 모세에게 일러 가라사대", str(x191.get("ko")))
        check("19:1 aligned 1:1 (no he_ref)", "he_ref" not in x191 and not x191.get("he_note"), str(x191.get("he_ref")))
    if loaded_n >= 20:
        x2027 = vmap.get((20, 27), {})
        check("20:27 Korean text (last verse of Leviticus 1..20 batch)",
              x2027.get("ko") == "남자나 여자가 신접하거나 박수가 되거든 반드시 죽일지니 곧 돌로 그를 치라 그 피가 자기에게로 돌아가리라",
              str(x2027.get("ko")))
        check("20:27 WLC ends with sof pasuq (male/female medium verse, בָּֽם׃)",
              x2027.get("he", "").endswith("דְּמֵיהֶ֥ם בָּֽם׃"), x2027.get("he", "")[-25:])
        check("chapters 11..20 carry no he_ref (aligned 1:1 with WLC)",
              not any(11 <= c <= 20 for c, _v in he_ref_found),
              str([r for r in he_ref_found if 11 <= r[0] <= 20][:5]))
        check("chapters 1..20: he_ref only at 6:1..30 (30 verses)",
              sorted(r for r in he_ref_found if r[0] <= 20) == [(6, v) for v in range(1, 31)],
              str([r for r in he_ref_found if r[0] <= 20][:5]))
    if loaded_n >= 21:
        x215 = vmap.get((21, 5), {})
        check("21:5 ketiv/qere: ketiv יקרחה, qere יִקְרְח֤וּ kept",
              x215.get("ketiv") == "יקרחה" and x215.get("qere") == "יִקְרְח֤וּ", str(x215)[:200])
        check("21:5 he carries qere reading (יִקְרְח֤וּ) and not the ketiv",
              "יִקְרְח֤וּ" in x215.get("he", "") and "יקרחה" not in x215.get("he", ""),
              x215.get("he", ""))
        check("21:5 he_note lists ketiv and qere",
              "יקרחה" in x215.get("he_note", "") and "יִקְרְח֤וּ" in x215.get("he_note", ""),
              str(x215.get("he_note")))
        check("21:5 is WLC 21:5 (aligned 1:1, no he_ref)",
              "he_ref" not in x215 and x215.get("he", "").startswith("לֹֽא־יִקְרְח֤וּ קָרְחָה֙"),
              str(x215.get("he_ref")))
        check("21:5 Korean text (제사장들은 머리털을 깎아 대머리 같게 하지 말며 ...)",
              x215.get("ko") == "제사장들은 머리털을 깎아 대머리 같게 하지 말며 그 수염 양편을 깎지 말며 살을 베지 말고",
              str(x215.get("ko")))
        check("21:24 Korean text (last verse of chapter 21)",
              vmap.get((21, 24), {}).get("ko") == "모세가 이대로 아론과 그 아들들과 온 이스라엘 자손에게 고하였더라",
              str(vmap.get((21, 24), {}).get("ko")))
        check("22:33 Korean text (last verse of chapter 22)",
              vmap.get((22, 33), {}).get("ko") == "너희 하나님이 되려고 너희를 애굽 땅에서 인도하여 낸 자니 나는 여호와니라",
              str(vmap.get((22, 33), {}).get("ko")))
        check("23:38 Korean text keeps commas (안식일 외에, 헌물 외에, 서원 예물 외에, 낙헌 예물 외에)",
              vmap.get((23, 38), {}).get("ko") == "이는 여호와의 안식일 외에, 너희의 헌물 외에, 너희의 모든 서원 예물 외에, 너희의 모든 낙헌 예물 외에 너희가 여호와께 드리는 것이니라",
              str(vmap.get((23, 38), {}).get("ko")))
        check("23:44 Korean text (last verse of chapter 23)",
              vmap.get((23, 44), {}).get("ko") == "모세가 여호와의 절기를 이스라엘 자손에게 공포하였더라",
              str(vmap.get((23, 44), {}).get("ko")))
        check("24:20 Korean text keeps commas (파상은 파상으로, 눈은 눈으로, 이는 이로 갚을찌라)",
              vmap.get((24, 20), {}).get("ko") == "파상은 파상으로, 눈은 눈으로, 이는 이로 갚을찌라 남에게 손상을 입힌 대로 그에게 그렇게 할것이며",
              str(vmap.get((24, 20), {}).get("ko")))
        check("24:23 Korean text (last verse of chapter 24)",
              vmap.get((24, 23), {}).get("ko", "").startswith("모세가 이스라엘 자손에게 고하니 그들이 저주한 자를 진 밖에 끌어 내어") and
              vmap.get((24, 23), {}).get("ko", "").endswith("이스라엘 자손이 여호와께서 모세에게 명하신대로 행하였더라"),
              str(vmap.get((24, 23), {}).get("ko")))
        x2530 = vmap.get((25, 30), {})
        check("25:30 ketiv/qere: ketiv לא, qere ל֣וֹ kept",
              x2530.get("ketiv") == "לא" and x2530.get("qere") == "ל֣וֹ", str(x2530)[:200])
        check("25:30 he carries qere reading (ל֣וֹ) and not the bare ketiv",
              "ל֣וֹ" in x2530.get("he", "") and x2530.get("he", "").startswith("וְאִ֣ם לֹֽא־יִגָּאֵ֗ל עַד־מְלֹ֣את לוֹ֮"),
              x2530.get("he", "")[:80])
        check("25:30 he_note lists ketiv and qere",
              "לא" in x2530.get("he_note", "") and "ל֣וֹ" in x2530.get("he_note", ""),
              str(x2530.get("he_note")))
        check("25:30 is WLC 25:30 (aligned 1:1, no he_ref)", "he_ref" not in x2530, str(x2530.get("he_ref")))
        check("25:30 Korean text (주년 내에 무르지 못하면 ...)",
              x2530.get("ko", "").startswith("주년 내에 무르지 못하면 그 성내 가옥은 산 자의 소유로 확정되어") and
              x2530.get("ko", "").endswith("희년에라도 돌려 보내지 아니할 것이니라"),
              str(x2530.get("ko")))
        check("25:55 Korean text (last verse of chapter 25)",
              vmap.get((25, 55), {}).get("ko") == "이스라엘 자손은 나의 품군이 됨이라 그들은 내가 애굽 땅에서 인도하여 낸 나의 품군이요 나는 너희 하나님 여호와니라",
              str(vmap.get((25, 55), {}).get("ko")))
        x267 = vmap.get((26, 7), {})
        check("26:7 WLC has no sof pasuq (kept verbatim, ends ... לֶחָֽרֶב)",
              isinstance(x267.get("he"), str) and not x267.get("he", "").endswith("׃")
              and x267.get("he", "").endswith("וְנָפְל֥וּ לִפְנֵיכֶ֖ם לֶחָֽרֶב"),
              x267.get("he", "")[-30:])
        check("26:7 Korean text (너희가 대적을 쫓으리니 그들이 너희 앞에서 칼에 엎드러질 것이라)",
              x267.get("ko") == "너희가 대적을 쫓으리니 그들이 너희 앞에서 칼에 엎드러질 것이라",
              str(x267.get("ko")))
        check("26:46 Korean text (last verse of chapter 26)",
              vmap.get((26, 46), {}).get("ko") == "이상은 여호와께서 시내산에서 자기와 이스라엘 자손 사이에 모세로 세우신 규례와 법도와 율법이니라",
              str(vmap.get((26, 46), {}).get("ko")))
        check("27:34 Korean text (final verse of Leviticus — 27장 완결)",
              vmap.get((27, 34), {}).get("ko") == "이상은 여호와께서 시내산에서 이스라엘 자손을 위하여 모세에게 명하신 계명이니라",
              str(vmap.get((27, 34), {}).get("ko")))
        check("27:34 WLC ends with sof pasuq (בְּהַ֖ר סִינָֽי׃)",
              vmap.get((27, 34), {}).get("he", "").endswith("בְּהַ֖ר סִינָֽי׃"),
              vmap.get((27, 34), {}).get("he", "")[-25:])
        check("chapters 21..27 have 24, 33, 44, 23, 55, 46, 34 verses (259; cumulative 859)",
              [c["verse_count"] for c in data["chapters"][20:27]] == [24, 33, 44, 23, 55, 46, 34],
              str([c["verse_count"] for c in data["chapters"][20:27]]))
        check("chapters 21..27 carry no he_ref (aligned 1:1 with WLC)",
              not any(21 <= c <= 27 for c, _v in he_ref_found),
              str([r for r in he_ref_found if 21 <= r[0] <= 27][:5]))
        check("chapters 1..27: he_ref only at 6:1..30 (30 verses)",
              sorted(r for r in he_ref_found if r[0] <= 27) == [(6, v) for v in range(1, 31)],
              str([r for r in he_ref_found if r[0] <= 27][:5]))
        check("whole book complete: 27 chapters, 859 slots, is_partial false",
              loaded_n == 27 and total_slots == 859 and data["book"]["is_partial"] is False,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("no ko_omitted verses in Leviticus (loaded chapters)",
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
