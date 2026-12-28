#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Genesis sequential data (data/books/gen.json).

Works for any number of chapters present (batch 1 1..10, batch 2 1..20, up to the full 50장; 41..50 完成 the book).

Checks (exit non-zero on any failure):
  1. index.json GEN entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 50, is_partial) + gen.json structure,
     chapters 1..N, contiguous verse numbers; GEN is placed before the New
     Testament entries and the 27 NT entries (MAT .. REV) are present, in order
     and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Genesis 1..50 has none — the pinned 1961
     sqlite source has a row for all 1,533 KRV verse slots).
  3. Every verse has Hebrew letters (U+05D0-U+05EA), niqqud/cantillation marks
     and ends with sof pasuq (U+05C3); stripping marks keeps letters and sof pasuq.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Gen.xml (openscriptures/morphhb, when --wlc is given), using the
     versification mapping KRV 31:55 = WLC 32:1 and KRV 32:1..32 = WLC 32:2..33
     (`he_ref`; 33 verses) — every WLC verse 1..50 is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Genesis 1..50: 1,533 WLC / 1,533 KRV verse
     slots; full book 1,533 verses).
  8. The parentheses printed in 1:15, 1:24, 10:12, 10:14, 23:19, 48:7 and the commas
     printed in 1:21, 1:25, 1:28, 6:15, 6:20, 7:2, 7:13, 7:14, 9:5, 11:3, 11:4,
     11:7, 14:5, 24:3, 24:38, 30:29, 31:10, 31:12, 31:41, 31:42, 31:52, 31:53,
     32:9, 36:15, 36:16, 36:17, 36:18, 36:29, 36:30, 36:40, 36:41, 36:42, 36:43,
     37:20, 44:8, 48:15 are kept verbatim, and there are no square-bracket verses
     or ellipsis in Genesis 1..50 (1961); 31..40 have no parentheses and 41..50
     have one parenthesised verse (48:7).
  9. Ketiv/qere: sixteen verses in chapters 1..50 (49:11 carries two pairs) —
     8:17, 13:3, 14:2, 14:8, 24:33, 25:23, 27:3, 27:29, 30:11, 36:5, 36:14, 39:20,
     43:28, 49:10, 49:11 — `he` carries the qere reading and the verse keeps
     ketiv, qere and he_note fields.
 10. Versification: he_ref/he_note on exactly the 33 verses 31:55 and 32:1..32
     (KRV ref = WLC ref mapping); chapters 33..50 have no ref difference.

Usage:
  python3 scripts/verify_gen_data.py \
      --data data/books/gen.json --index data/index.json \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Gen.xml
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
EXPECTED_WLC_GEN_SHA256 = "0526e5c9a5fb4d907847645f954ed3d1268fa69decbd872056cedd2668d86449"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1533
EXPECTED_KRV_VERSES = 1533
TOTAL_CHAPTERS = 50
EXPECTED_CHAPTER_VERSE_COUNTS = [
    31, 25, 24, 26, 32, 22, 24, 22, 29, 32,
    32, 20, 18, 24, 21, 16, 27, 33, 38, 18,
    34, 24, 20, 67, 34, 35, 46, 22, 35, 43,
    54, 33, 20, 31, 29, 43, 36, 30, 23, 23,
    57, 38, 34, 34, 28, 34, 31, 22, 33, 26,
]
# Verse slots follow 개역한글(1961) numbering: KRV 31 has 55 verses, KRV 32 has 32
# (WLC 31 has 54, WLC 32 has 33). All other chapters are equal in both sources.
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    31, 25, 24, 26, 32, 22, 24, 22, 29, 32,
    32, 20, 18, 24, 21, 16, 27, 33, 38, 18,
    34, 24, 20, 67, 34, 35, 46, 22, 35, 43,
    55, 32, 20, 31, 29, 43, 36, 30, 23, 23,
    57, 38, 34, 34, 28, 34, 31, 22, 33, 26,
]


def wlc_ref_for(ch: int, v: int) -> tuple[int, int]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse carrying it."""
    if ch == 31 and v == 55:
        return (32, 1)
    if ch == 32:
        return (32, v + 1)
    return (ch, v)


EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(31, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _wc, _wv = wlc_ref_for(_ch, _v)
        if (_wc, _wv) != (_ch, _v):
            EXPECTED_HE_REF[(_ch, _v)] = f"{_wc}:{_wv}"

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
EXPECTED_PASEQ_VERSES = 85
EXPECTED_MAQQEF_VERSES = 1262
# Per-chapter verse counts carrying paseq / maqqef (WLC Gen.xml, chapters 1..50).
EXPECTED_PASEQ_BY_CHAPTER = [6, 3, 3, 0, 0, 1, 3, 1, 0, 0, 1, 1, 2, 2, 2, 0, 4, 3, 3, 0,
                             2, 3, 2, 3, 0, 3, 1, 1, 2, 3,
                             3, 1, 0, 0, 1, 2, 3, 2, 3, 3,
                             3, 3, 1, 0, 1, 2, 1, 1, 0, 0]
EXPECTED_MAQQEF_BY_CHAPTER = [28, 20, 20, 24, 31, 18, 23, 18, 26, 21, 29, 15, 15, 22, 17, 15, 19, 24, 35, 16,
                              30, 23, 17, 58, 25, 28, 38, 16, 30, 36,
                              42, 28, 17, 29, 23, 26, 28, 23, 18, 16,
                              45, 35, 28, 28, 24, 24, 28, 20, 20, 23]

# Ketiv/qere in chapters 1..50: (chapter, verse) -> [(ketiv, qere), ...].
# 49:11 carries two ketiv/qere pairs in one verse.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (8, 17): [("הוצא", "הַיְצֵ֣א")],
    (13, 3): [("אהלה", "אָֽהֳלוֹ֙")],
    (14, 2): [("צביים", "צְבוֹיִ֔ים")],
    (14, 8): [("צביים", "צְבוֹיִ֔ם")],
    (24, 33): [("ויישם", "וַיּוּשַׂ֤ם")],
    (25, 23): [("גיים", "גוֹיִם֙")],
    (27, 3): [("צידה", "צָֽיִד")],
    (27, 29): [("וישתחו", "וְיִֽשְׁתַּחֲו֤וּ")],
    (30, 11): [("בגד", "בָּ֣א גָ֑ד")],
    (36, 5): [("יעיש", "יְע֥וּשׁ")],
    (36, 14): [("יעיש", "יְע֥וּשׁ")],
    (39, 20): [("אסורי", "אֲסִירֵ֥י")],
    (43, 28): [("וישתחו", "וַיִּֽשְׁתַּחֲוּֽוּ")],
    (49, 10): [("שילה", "שִׁיל֔וֹ")],
    (49, 11): [("עירה", "עִיר֔וֹ"), ("סותה", "סוּתֽוֹ")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES = [(1, 15), (1, 24), (10, 12), (10, 14), (23, 19), (48, 7)]
EXPECTED_COMMA_VERSES = [(1, 21), (1, 25), (1, 28), (6, 15), (6, 20), (7, 2), (7, 13), (7, 14), (9, 5),
                         (11, 3), (11, 4), (11, 7), (14, 5), (24, 3), (24, 38), (30, 29),
                         (31, 10), (31, 12), (31, 41), (31, 42), (31, 52), (31, 53), (32, 9),
                         (36, 15), (36, 16), (36, 17), (36, 18), (36, 29), (36, 30), (36, 40),
                         (36, 41), (36, 42), (36, 43), (37, 20), (44, 8), (48, 15)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# The 27 New Testament entries, in the order they have had since Revelation (PR #37).
# (code, slug, name, name_en, chapters, verse_slots, ko_verses, he_verses)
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
    ap.add_argument("--data", default="data/books/gen.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Gen.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has at least 28 book entries (GEN + 27 NT)", len(entries) >= 28, str(len(entries)))
    gen_entries = [b for b in entries if b.get("code") == "GEN" or b.get("slug") == "gen"]
    check("index has exactly one GEN entry", len(gen_entries) == 1, str(len(gen_entries)))
    if entries:
        check("GEN is the first entry (Old Testament before New Testament)", entries[0].get("slug") == "gen",
              str(entries[0].get("slug")))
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
    if gen_entries:
        entry = gen_entries[0]
        check("index GEN path", entry.get("path") == "data/books/gen.json")
        check("index GEN slug", entry.get("slug") == "gen")
        check("index GEN name", entry.get("name") == "창세기")
        check("index GEN name_en", entry.get("name_en") == "Genesis")
        check("index GEN testament OT", entry.get("testament") == "OT")
        check("index GEN chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index GEN total_chapters == 50", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index GEN is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index GEN editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index GEN he_is_translation = false", entry.get("he_is_translation") is False)
        check("index GEN verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index GEN ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index GEN he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code GEN", data["book"]["code"] == "GEN")
    check("book slug gen", data["book"]["slug"] == "gen")
    check("book name 창세기", data["book"]["name"] == "창세기")
    check("book name_en Genesis", data["book"].get("name_en") == "Genesis")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 50", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check("data chapters length >= 1 and <= 50", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))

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

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='GEN'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Gen.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_GEN_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Gen"]', OSIS_NS)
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
                    sof_pasuq_missing += 1
                    notes.append(f"no sof pasuq at {ref}")
                if PASEQ in he:
                    paseq_verses += 1
                if MAQQEF in he:
                    maqqef_verses += 1
                stripped = NIQQUD_RE.sub("", he)
                if stripped and (not HEBREW_LETTER_RE.search(stripped) or SOF_PASUQ not in stripped):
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
    check("chapters 33..50 have no verse-number difference",
          not any(c >= 33 for c, _v in he_ref_found), str([r for r in he_ref_found if r[0] >= 33]))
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
    check("every verse ends with sof pasuq", sof_pasuq_missing == 0, str(sof_pasuq_missing))
    if loaded_n <= len(EXPECTED_MAQQEF_BY_CHAPTER):
        exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
        exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
        check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses",
              maqqef_verses == exp_maqqef, str(maqqef_verses))
        check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses",
              paseq_verses == exp_paseq, str(paseq_verses))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite GEN rows == 1533", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Gen.xml (reading text, versification-aware)", he_mismatch == 0, str(he_mismatch))
        check("Gen.xml WLC verses == 1533", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            wlc_ref_for(c, v)
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        ]
        check("every KRV slot maps to a distinct WLC verse (1..loaded)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)}")
        if loaded_n >= 32:
            check(f"mapped WLC refs cover WLC Gen 1..{loaded_n} source exactly once",
                  set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
                  f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = [k for k in krv_src if k[0] <= loaded_n]
            wlc_batch = [k for k in wlc_src if k[0] <= loaded_n]
            check(f"source Genesis 1..{loaded_n}: KRV and WLC verse totals match {expected_slots} slots",
                  len(krv_batch) == expected_slots and len(wlc_batch) == expected_slots,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_slots}")
            check(f"source Genesis 1..{loaded_n}: no unmapped KRV verse (ko_omitted none)",
                  all(wlc_ref_for(*k) in wlc_src for k in krv_batch) and not EXPECTED_KO_OMITTED_ALL,
                  "mapping gap")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_gen = json.dumps(data, ensure_ascii=False)
    check("gen.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_gen and '"badge":"번역본"' not in raw_gen)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_GEN_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("gen.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 5), (1, 15), (1, 27), (3, 15), (8, 17), (9, 21), (10, 14), (10, 32),
            (11, 1), (11, 3), (11, 4), (11, 7), (12, 1), (13, 3), (14, 2), (14, 5), (14, 8),
            (15, 6), (17, 1), (19, 24), (20, 18),
            (21, 1), (22, 2), (23, 19), (24, 1), (24, 33), (25, 23), (27, 3), (27, 29),
            (30, 11), (30, 43),
            (31, 1), (31, 10), (31, 54), (31, 55), (32, 1), (32, 2), (32, 32), (33, 1),
            (34, 31), (36, 5), (36, 14), (36, 15), (37, 20), (39, 20), (40, 23),
            (41, 1), (41, 57), (43, 28), (44, 8), (45, 1), (48, 7), (48, 15),
            (49, 10), (49, 11), (50, 1), (50, 26)]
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
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    check("bracketed verses in Genesis 1..50 (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in Genesis 1..50 (1961): matches expected (1:15, 1:24, 10:12, 10:14, 23:19, 48:7; none in 31..40)",
          paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected for loaded chapters (1..50: adds 44:8, 48:15 to the 1..40 list)",
          comma_found == expected_commas, f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in Genesis 1..50 (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "태초에 하나님이 천지를 창조하시니라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (בְּרֵאשִׁ֖ית ... הָאָֽרֶץ׃)",
              vmap.get((1, 1), {}).get("he") == "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:5 WLC Hebrew keeps paseq (׀) and maqqef (־)",
              "׀" in vmap.get((1, 5), {}).get("he", "") and "־" in vmap.get((1, 5), {}).get("he", ""),
              str(vmap.get((1, 5), {}).get("he")))
        check("1:15 Korean text keeps parentheses from source ((그대로 되니라))",
              vmap.get((1, 15), {}).get("ko") == "또 그 광명이 하늘의 궁창에 있어 땅에 비취라 하시고 (그대로 되니라)",
              str(vmap.get((1, 15), {}).get("ko")))
        check("1:27 Korean text (하나님이 자기 형상 곧 하나님의 형상대로 사람을 창조하시되 ...)",
              vmap.get((1, 27), {}).get("ko") == "하나님이 자기 형상 곧 하나님의 형상대로 사람을 창조하시되 남자와 여자를 창조하시고",
              str(vmap.get((1, 27), {}).get("ko")))
    if loaded_n >= 3:
        check("3:15 Korean text (여자의 후손은 네 머리를 상하게 할 것이요 ...)",
              vmap.get((3, 15), {}).get("ko") == "내가 너로 여자와 원수가 되게하고 너의 후손도 여자의 후손과 원수가 되게 하리니 여자의 후손은 네 머리를 상하게 할 것이요 너는 그의 발꿈치를 상하게 할 것이니라 하시고",
              str(vmap.get((3, 15), {}).get("ko")))
    if loaded_n >= 8:
        x817 = vmap.get((8, 17), {})
        check("8:17 ketiv/qere: ketiv הוצא, qere הַיְצֵ֣א kept",
              x817.get("ketiv") == "הוצא" and x817.get("qere") == "הַיְצֵ֣א", str(x817)[:120])
        check("8:17 he carries qere reading and not the ketiv slot",
              "הַיְצֵ֣א" in x817.get("he", "") and "הוצא" not in x817.get("he", ""),
              x817.get("he", ""))
    if loaded_n >= 9:
        check("9:21 Korean text (포도주를 마시고 취하여 그 장막 안에서 벌거벗은지라)",
              vmap.get((9, 21), {}).get("ko") == "포도주를 마시고 취하여 그 장막 안에서 벌거벗은지라",
              str(vmap.get((9, 21), {}).get("ko")))
    if loaded_n >= 10:
        check("10:14 Korean text keeps parentheses from source ((블레셋이 가슬루힘에게서 나왔더라))",
              vmap.get((10, 14), {}).get("ko") == "바드루심과 가슬루힘과 갑도림을 낳았더라 (블레셋이 가슬루힘에게서 나왔더라)",
              str(vmap.get((10, 14), {}).get("ko")))
    if loaded_n >= 11:
        check("11:1 Korean text (온 땅의 구음이 하나이요 언어가 하나이었더라)",
              vmap.get((11, 1), {}).get("ko") == "온 땅의 구음이 하나이요 언어가 하나이었더라",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:3 Korean text keeps comma after 자",
              vmap.get((11, 3), {}).get("ko") == "서로 말하되 자, 벽돌을 만들어 견고히 굽자 하고 이에 벽돌로 돌을 대신하며 역청으로 진흙을 대신하고",
              str(vmap.get((11, 3), {}).get("ko")))
    if loaded_n >= 12:
        check("12:1 Korean text (여호와께서 아브람에게 이르시되 ...)",
              vmap.get((12, 1), {}).get("ko") == "여호와께서 아브람에게 이르시되 너는 너의 본토 친척 아비 집을 떠나 내가 네게 지시할 땅으로 가라",
              str(vmap.get((12, 1), {}).get("ko")))
    if loaded_n >= 13:
        x133 = vmap.get((13, 3), {})
        check("13:3 ketiv/qere: ketiv אהלה, qere אָֽהֳלוֹ֙ kept",
              x133.get("ketiv") == "אהלה" and x133.get("qere") == "אָֽהֳלוֹ֙", str(x133)[:120])
        check("13:3 he carries qere reading and not the ketiv slot",
              "אָֽהֳלוֹ֙" in x133.get("he", "") and "אהלה" not in x133.get("he", ""),
              x133.get("he", ""))
    if loaded_n >= 14:
        x142 = vmap.get((14, 2), {})
        x148 = vmap.get((14, 8), {})
        check("14:2 ketiv/qere: ketiv צביים, qere צְבוֹיִ֔ים kept",
              x142.get("ketiv") == "צביים" and x142.get("qere") == "צְבוֹיִ֔ים", str(x142)[:120])
        check("14:2 he carries qere reading and not the ketiv slot",
              "צְבוֹיִ֔ים" in x142.get("he", "") and "צביים" not in x142.get("he", ""),
              x142.get("he", ""))
        check("14:8 ketiv/qere: ketiv צביים, qere צְבוֹיִ֔ם kept",
              x148.get("ketiv") == "צביים" and x148.get("qere") == "צְבוֹיִ֔ם", str(x148)[:120])
        check("14:8 he carries qere reading and not the ketiv slot",
              "צְבוֹיִ֔ם" in x148.get("he", "") and "צביים" not in x148.get("he", ""),
              x148.get("he", ""))
        check("14:5 Korean text keeps commas",
              vmap.get((14, 5), {}).get("ko") == "제 십사년에 그돌라오멜과 그와 동맹한 왕들이 나와서 아스드롯 가르나임에서 르바 족속을, 함에서 수스 족속을, 사웨 기랴다임에서 엠 족속을 치고",
              str(vmap.get((14, 5), {}).get("ko")))
    if loaded_n >= 15:
        check("15:6 Korean text (아브람이 여호와를 믿으니 ...)",
              vmap.get((15, 6), {}).get("ko") == "아브람이 여호와를 믿으니 여호와께서 이를 그의 의로 여기시고",
              str(vmap.get((15, 6), {}).get("ko")))
    if loaded_n >= 20:
        check("20:18 Korean text (여호와께서 이왕에 아브라함의 아내 사라의 연고로 ...)",
              vmap.get((20, 18), {}).get("ko") == "여호와께서 이왕에 아브라함의 아내 사라의 연고로 아비멜렉의 집 모든 태를 닫히셨음이더라",
              str(vmap.get((20, 18), {}).get("ko")))
    if loaded_n >= 21:
        check("21:1 Korean text (여호와께서 그 말씀대로 사라를 권고하셨고 ...)",
              vmap.get((21, 1), {}).get("ko") == "여호와께서 그 말씀대로 사라를 권고하셨고 여호와께서 그 말씀대로 사라에게 행하셨으므로",
              str(vmap.get((21, 1), {}).get("ko")))
    if loaded_n >= 22:
        check("22:2 Korean text (여호와께서 가라사대 네 아들 네 사랑하는 독자 이삭을 데리고 ...)",
              vmap.get((22, 2), {}).get("ko") == "여호와께서 가라사대 네 아들 네 사랑하는 독자 이삭을 데리고 모리아 땅으로 가서 내가 네게 지시하는 한 산 거기서 그를 번제로 드리라",
              str(vmap.get((22, 2), {}).get("ko")))
    if loaded_n >= 23:
        check("23:19 Korean text keeps parentheses from source ((마므레는 곧 헤브론이라))",
              vmap.get((23, 19), {}).get("ko") == "그 후에 아브라함이 그 아내 사라를 가나안 땅 마므레 앞 막벨라 밭 굴에 장사하였더라 (마므레는 곧 헤브론이라)",
              str(vmap.get((23, 19), {}).get("ko")))
    if loaded_n >= 24:
        check("24:1 Korean text (아브라함이 나이 많아 늙었고 여호와께서 그의 범사에 복을 주셨더라)",
              vmap.get((24, 1), {}).get("ko") == "아브라함이 나이 많아 늙었고 여호와께서 그의 범사에 복을 주셨더라",
              str(vmap.get((24, 1), {}).get("ko")))
        x2433 = vmap.get((24, 33), {})
        check("24:33 ketiv/qere: ketiv ויישם, qere וַיּוּשַׂ֤ם kept",
              x2433.get("ketiv") == "ויישם" and x2433.get("qere") == "וַיּוּשַׂ֤ם", str(x2433)[:120])
        check("24:33 he carries qere reading and not the ketiv slot",
              "וַיּוּשַׂ֤ם" in x2433.get("he", "") and "ויישם" not in x2433.get("he", ""),
              x2433.get("he", ""))
        check("24:3 Korean text keeps comma",
              vmap.get((24, 3), {}).get("ko") == "내가 너로 하늘의 하나님, 땅의 하나님이신 여호와를 가리켜 맹세하게 하노니 너는 나의 거하는 이 지방 가나안 족속의 딸 중에서 내 아들을 위하여 아내를 택하지 말고",
              str(vmap.get((24, 3), {}).get("ko")))
        check("24:38 Korean text keeps comma",
              vmap.get((24, 38), {}).get("ko") == "내 아비 집, 내 족속에게로 가서 내 아들을 위하여 아내를 택하라 하시기로",
              str(vmap.get((24, 38), {}).get("ko")))
    if loaded_n >= 25:
        x2523 = vmap.get((25, 23), {})
        check("25:23 ketiv/qere: ketiv גיים, qere גוֹיִם֙ kept",
              x2523.get("ketiv") == "גיים" and x2523.get("qere") == "גוֹיִם֙", str(x2523)[:120])
        check("25:23 he carries qere reading and not the ketiv slot",
              "גוֹיִם֙" in x2523.get("he", "") and "גיים" not in x2523.get("he", ""),
              x2523.get("he", ""))
    if loaded_n >= 27:
        x273 = vmap.get((27, 3), {})
        check("27:3 ketiv/qere: ketiv צידה, qere צָֽיִד kept",
              x273.get("ketiv") == "צידה" and x273.get("qere") == "צָֽיִד", str(x273)[:120])
        check("27:3 he carries qere reading and not the ketiv slot",
              "צָֽיִד" in x273.get("he", "") and "צידה" not in x273.get("he", ""),
              x273.get("he", ""))
        x2729 = vmap.get((27, 29), {})
        check("27:29 ketiv/qere: ketiv וישתחו, qere וְיִֽשְׁתַּחֲו֤וּ kept",
              x2729.get("ketiv") == "וישתחו" and x2729.get("qere") == "וְיִֽשְׁתַּחֲו֤וּ", str(x2729)[:120])
        check("27:29 he carries qere reading and not the ketiv slot",
              "וְיִֽשְׁתַּחֲו֤וּ" in x2729.get("he", "") and "וישתחו" not in x2729.get("he", ""),
              x2729.get("he", ""))
    if loaded_n >= 30:
        x3011 = vmap.get((30, 11), {})
        check("30:11 ketiv/qere: ketiv בגד, qere בָּ֣א גָ֑ד kept",
              x3011.get("ketiv") == "בגד" and x3011.get("qere") == "בָּ֣א גָ֑ד", str(x3011)[:120])
        check("30:11 he carries qere reading and not the ketiv slot",
              "בָּ֣א גָ֑ד" in x3011.get("he", "") and "בגד" not in x3011.get("he", ""),
              x3011.get("he", ""))
        check("30:29 Korean text keeps commas",
              vmap.get((30, 29), {}).get("ko") == "야곱이 그에게 이르되 내가 어떻게 외삼촌을 섬겼는지, 어떻게 외삼촌의 짐승을 쳤는지 외삼촌이 아시나이다",
              str(vmap.get((30, 29), {}).get("ko")))
        check("30:43 Korean text (이에 그 사람이 심히 풍부하여 ...)",
              vmap.get((30, 43), {}).get("ko") == "이에 그 사람이 심히 풍부하여 양떼와 노비와 약대와 나귀가 많았더라",
              str(vmap.get((30, 43), {}).get("ko")))
    if loaded_n >= 31:
        x3110 = vmap.get((31, 10), {})
        check("31:10 Korean text keeps commas (얼룩무늬 있는 것, 점 있는 것, 아롱진 것이었더라)",
              x3110.get("ko") == "그 양떼가 새끼 밸 때에 내가 꿈에 눈을 들어 보니 양떼를 탄 수양은 다 얼룩무늬 있는 것, 점 있는 것, 아롱진 것이었더라",
              str(x3110.get("ko")))
        check("31:54 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((31, 54), {}) and not vmap.get((31, 54), {}).get("he_note"), str(vmap.get((31, 54), {}).get("he_ref")))
        x3155 = vmap.get((31, 55), {})
        check("31:55 Korean text (라반이 아침에 일찍이 일어나 ...)",
              x3155.get("ko") == "라반이 아침에 일찌기 일어나 손자들과 딸들에게 입맞추며 그들에게 축복하고 떠나 고향으로 돌아갔더라",
              str(x3155.get("ko")))
        check("31:55 he_ref == 32:1 (KRV 31:55 = WLC 32:1)", x3155.get("he_ref") == "32:1", str(x3155.get("he_ref")))
        check("31:55 he is WLC 32:1 (וַיַּשְׁכֵּם לָבָן ... לִמְקֹמוֹ׃)",
              x3155.get("he", "").startswith("וַיַּשְׁכֵּ֨ם לָבָ֜ן בַּבֹּ֗קֶר") and x3155.get("he", "").endswith("לִמְקֹמֽוֹ׃"),
              x3155.get("he", "")[:60])
        check("31:55 he_note explains KRV 31:55 = WLC 32:1",
              "절 번호 차이" in x3155.get("he_note", "") and "개역한글 31:55" in x3155.get("he_note", "") and "WLC 32:1" in x3155.get("he_note", ""),
              str(x3155.get("he_note")))
    if loaded_n >= 32:
        x321 = vmap.get((32, 1), {})
        check("32:1 Korean text (야곱이 그 길을 진행하더니 ...)",
              x321.get("ko") == "야곱이 그 길을 진행하더니 하나님의 사자들이 그를 만난지라", str(x321.get("ko")))
        check("32:1 he_ref == 32:2 (KRV 32:1 = WLC 32:2)", x321.get("he_ref") == "32:2", str(x321.get("he_ref")))
        check("32:1 he is WLC 32:2 (וְיַעֲקֹב הָלַךְ לְדַרְכּוֹ ... מַלְאֲכֵי אֱלֹהִים׃)",
              x321.get("he", "").startswith("וְיַעֲקֹ֖ב הָלַ֣ךְ לְדַרְכּ֑וֹ") and x321.get("he", "").endswith("מַלְאֲכֵ֥י אֱלֹהִֽים׃"),
              x321.get("he", "")[:60])
        x3232 = vmap.get((32, 32), {})
        check("32:32 Korean text (그 사람이 야곱의 환도뼈 큰 힘줄을 친고로 ...)",
              x3232.get("ko") == "그 사람이 야곱의 환도뼈 큰 힘줄을 친고로 이스라엘 사람들이 지금까지 환도뼈 큰 힘줄을 먹지 아니하더라",
              str(x3232.get("ko")))
        check("32:32 he_ref == 32:33 (KRV 32:32 = WLC 32:33)", x3232.get("he_ref") == "32:33", str(x3232.get("he_ref")))
        check("32:32 he is WLC 32:33 (עַל־כֵּן לֹא־יֹאכְלוּ ... בְּגִיד הַנָּשֶׁה׃)",
              x3232.get("he", "").startswith("עַל־כֵּ֡ן לֹֽא־יֹאכְל֨וּ") and x3232.get("he", "").endswith("בְּגִ֖יד הַנָּשֶֽׁה׃"),
              x3232.get("he", "")[:60])
        # every one of 32:1..32 carries he_ref 32:2..33
        refs32 = [vmap.get((32, v), {}).get("he_ref") for v in range(1, 33)]
        check("32:1..32 he_ref == 32:2..33 (all 32 verses)", refs32 == [f"32:{v + 1}" for v in range(1, 33)], str(refs32[:4]))
        x331 = vmap.get((33, 1), {})
        check("33:1 aligned 1:1 (no he_ref, he starts וַיִּשָּׂא יַעֲקֹב)",
              "he_ref" not in x331 and x331.get("he", "").startswith("וַיִּשָּׂ֨א יַעֲקֹ֜ב עֵינָ֗יו"),
              str(x331.get("he_ref")))
    if loaded_n >= 36:
        for ref, ket, qer in [((36, 5), "יעיש", "יְע֥וּשׁ"), ((36, 14), "יעיש", "יְע֥וּשׁ")]:
            xq = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  xq.get("ketiv") == ket and xq.get("qere") == qer, str(xq)[:120])
            check(f"{ref[0]}:{ref[1]} he carries qere reading and not the ketiv slot",
                  qer in xq.get("he", "") and ket not in xq.get("he", ""), xq.get("he", ""))
        check("36:15 Korean text keeps commas",
              vmap.get((36, 15), {}).get("ko") == "에서 자손중 족장은 이러하니라 에서의 장자 엘리바스의 자손에는 데만 족장, 오말 족장, 스보 족장, 그나스 족장과",
              str(vmap.get((36, 15), {}).get("ko")))
    if loaded_n >= 37:
        check("37:20 Korean text keeps comma (자, 그를 죽여 ...)",
              vmap.get((37, 20), {}).get("ko") == "자, 그를 죽여 한 구덩이에 던지고 우리가 말하기를 악한 짐승이 그를 잡아먹었다 하자 그 꿈이 어떻게 되는 것을 우리가 볼 것이니라 하는지라",
              str(vmap.get((37, 20), {}).get("ko")))
    if loaded_n >= 39:
        x3920 = vmap.get((39, 20), {})
        check("39:20 ketiv/qere: ketiv אסורי, qere אֲסִירֵ֥י kept",
              x3920.get("ketiv") == "אסורי" and x3920.get("qere") == "אֲסִירֵ֥י", str(x3920)[:120])
        check("39:20 he carries qere reading and not the ketiv slot",
              "אֲסִירֵ֥י" in x3920.get("he", "") and "אסורי" not in x3920.get("he", ""),
              x3920.get("he", ""))
    if loaded_n >= 40:
        check("40:23 Korean text (술 맡은 관원장이 요셉을 기억지 않고 잊었더라)",
              vmap.get((40, 23), {}).get("ko") == "술 맡은 관원장이 요셉을 기억지 않고 잊었더라",
              str(vmap.get((40, 23), {}).get("ko")))
        check("40:23 he is WLC 40:23 (וְלֹא־זָכַר ... וַיִּשְׁכָּחֵהוּ׃)",
              vmap.get((40, 23), {}).get("he", "") == "וְלֹֽא־זָכַ֧ר שַֽׂר־הַמַּשְׁקִ֛ים אֶת־יוֹסֵ֖ף וַיִּשְׁכָּחֵֽהוּ׃",
              vmap.get((40, 23), {}).get("he", ""))
    if loaded_n >= 41:
        check("41:1 Korean text (만 이년 후에 바로가 꿈을 꾼즉 자기가 하숫가에 섰는데)",
              vmap.get((41, 1), {}).get("ko") == "만 이년 후에 바로가 꿈을 꾼즉 자기가 하숫가에 섰는데",
              str(vmap.get((41, 1), {}).get("ko")))
        check("41:1 he is WLC 41:1 (וַיְהִי מִקֵּץ שְׁנָתַיִם יָמִים ... עַל־הַיְאֹר׃)",
              vmap.get((41, 1), {}).get("he", "") == "וַיְהִ֕י מִקֵּ֖ץ שְׁנָתַ֣יִם יָמִ֑ים וּפַרְעֹ֣ה חֹלֵ֔ם וְהִנֵּ֖ה עֹמֵ֥ד עַל־הַיְאֹֽר׃",
              vmap.get((41, 1), {}).get("he", ""))
        check("41:57 Korean text (각국 백성도 양식을 사려고 애굽으로 들어와 ...)",
              vmap.get((41, 57), {}).get("ko") == "각국 백성도 양식을 사려고 애굽으로 들어와 요셉에게 이르렀으니 기근이 온 세상에 심함이었더라",
              str(vmap.get((41, 57), {}).get("ko")))
    if loaded_n >= 43:
        x4328 = vmap.get((43, 28), {})
        check("43:28 ketiv/qere: ketiv וישתחו, qere וַיִּֽשְׁתַּחֲוּֽוּ kept",
              x4328.get("ketiv") == "וישתחו" and x4328.get("qere") == "וַיִּֽשְׁתַּחֲוּֽוּ", str(x4328)[:120])
        check("43:28 he carries qere reading and not the ketiv slot",
              "וַיִּֽשְׁתַּחֲוּֽוּ" in x4328.get("he", "") and "וישתחו" not in x4328.get("he", ""),
              x4328.get("he", ""))
    if loaded_n >= 44:
        check("44:8 Korean text keeps comma (은, 금을)",
              vmap.get((44, 8), {}).get("ko") == "우리 자루에 있던 돈도 우리가 가나안 땅에서부터 당신에게로 가져왔거늘 우리가 어찌 당신 주인의 집에서 은, 금을 도적질하리이까",
              str(vmap.get((44, 8), {}).get("ko")))
    if loaded_n >= 48:
        check("48:7 Korean text keeps parentheses ((에브랏은 곧 베들레헴이라))",
              vmap.get((48, 7), {}).get("ko") == "내게 관하여는 내가 이전에 밧단에서 올 때에 라헬이 나를 따르는 노중 가나안 땅에서 죽었는데 그곳은 에브랏까지 길이 오히려 격한 곳이라 내가 거기서 그를 에브랏 길에 장사하였느니라 (에브랏은 곧 베들레헴이라)",
              str(vmap.get((48, 7), {}).get("ko")))
        check("48:15 Korean text keeps comma (하나님, 나의 남으로부터)",
              vmap.get((48, 15), {}).get("ko") == "그가 요셉을 위하여 축복하여 가로되 내 조부 아브라함과 아버지 이삭의 섬기던 하나님, 나의 남으로부터 지금까지 나를 기르신 하나님,",
              str(vmap.get((48, 15), {}).get("ko")))
    if loaded_n >= 49:
        x4910 = vmap.get((49, 10), {})
        check("49:10 ketiv/qere: ketiv שילה, qere שִׁיל֔וֹ kept",
              x4910.get("ketiv") == "שילה" and x4910.get("qere") == "שִׁיל֔וֹ", str(x4910)[:120])
        check("49:10 he carries qere reading and not the ketiv slot",
              "שִׁיל֔וֹ" in x4910.get("he", "") and "שילה" not in x4910.get("he", ""),
              x4910.get("he", ""))
        x4911 = vmap.get((49, 11), {})
        check("49:11 ketiv/qere (two pairs in one verse): ketiv עירה סותה, qere עִיר֔וֹ סוּתֽוֹ kept",
              x4911.get("ketiv") == "עירה סותה" and x4911.get("qere") == "עִיר֔וֹ סוּתֽוֹ", str(x4911)[:120])
        check("49:11 he carries both qere readings and neither ketiv",
              "עִיר֔וֹ" in x4911.get("he", "") and "סוּתֽוֹ" in x4911.get("he", "")
              and "עירה" not in x4911.get("he", "") and "סותה" not in x4911.get("he", ""),
              x4911.get("he", ""))
        check("49:11 he_note lists both ketiv/qere pairs",
              "עירה סותה" in x4911.get("he_note", "") and "עִיר֔וֹ סוּתֽוֹ" in x4911.get("he_note", ""),
              str(x4911.get("he_note")))
    if loaded_n >= 50:
        check("50:26 Korean text (요셉이 일백 십세에 죽으매 ... 애굽에서 입관하였더라)",
              vmap.get((50, 26), {}).get("ko") == "요셉이 일백 십세에 죽으매 그들이 그의 몸에 향 재료를 넣고 애굽에서 입관하였더라",
              str(vmap.get((50, 26), {}).get("ko")))
        check("50:26 he is WLC 50:26 (וַיָּמָת יוֹסֵף ... בְּמִצְרָיִם׃)",
              vmap.get((50, 26), {}).get("he", "") == "וַיָּ֣מָת יוֹסֵ֔ף בֶּן־מֵאָ֥ה וָעֶ֖שֶׂר שָׁנִ֑ים וַיַּחַנְט֣וּ אֹת֔וֹ וַיִּ֥ישֶׂם בָּאָר֖וֹן בְּמִצְרָֽיִם׃",
              vmap.get((50, 26), {}).get("he", ""))
    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("no ko_omitted verses in Genesis (loaded chapters)",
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
