#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Numbers sequential data (data/books/num.json).

Works for any number of chapters present (batch 1 = chapters 1..10).

Checks (exit non-zero on any failure):
  1. index.json NUM entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 36, is_partial) + num.json structure,
     chapters 1..N, contiguous verse numbers; GEN first, EXO second, LEV third,
     NUM fourth (after LEV, before the New Testament) and the 27 NT entries
     (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Numbers 1..10 has none — the pinned 1961
     sqlite source has a row for all 420 KRV verse slots through chapter 10).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — except WLC 4.20 Numbers 7:32,
     7:40, 7:55, 7:68 (no sof pasuq in the source, kept verbatim) and the two
     verses that end with sof pasuq + reversed nun U+05C6 (10:34, 10:36).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Num.xml (openscriptures/morphhb, when --wlc is given) — chapters 1..10
     are aligned 1:1 by chapter:verse number (no he_ref; 420/420 slots) and every
     WLC verse 1..N is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Numbers 1..10: 420 WLC / 420 KRV verse slots;
     whole book: WLC 1289 / KRV 1288).
  8. The parentheses in 5:21 and the commas printed in 5:21, 6:11, 8:8, 8:12
     are kept verbatim; Numbers 1..10 has no square brackets, 낫표 or ellipsis.
  9. Ketiv/qere: 1:16 (ketiv קריאי, qere קְרוּאֵ֣י) — `he` carries the qere
     reading and the verse keeps ketiv, qere and he_note fields.
 10. Versification: chapters 1..10 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the 1:16 ketiv/qere).
 11. Special marks (WLC 4.20 Numbers 1..10):
     - reversed nun (U+05C6 ׆) at the end of 10:34 and 10:36 (after sof pasuq:
       "׃׆"); 10:35~36 themselves carry no reversed nun inside the verse text.
     - puncta extraordinaria (U+05C4) in 3:39 and 9:10, kept inside the words.
     - paseq / maqqef presence by chapter as pinned from the source.

Usage:
  python3 scripts/verify_num_data.py \\
      --data data/books/num.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Num.xml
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
EXPECTED_WLC_NUM_SHA256 = "02e4febfcc027d10b3e35e4f091eae67a40d26f37b6254faac6b4af053fe4896"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1289
EXPECTED_KRV_VERSES = 1288
TOTAL_CHAPTERS = 36
EXPECTED_CHAPTER_VERSE_COUNTS = [
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36,
    35, 16, 33, 45, 41, 35, 28, 32, 22, 29,
    35, 41, 30, 25, 19, 65, 23, 31, 39, 17,
    54, 42, 56, 29, 34, 13,
]
# KRV 1961 verse slots: chapters 1..10 match WLC 1:1; later batches differ.
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36,
    35, 16, 33, 45, 41, 50, 13, 32, 22, 29,
    35, 41, 30, 25, 18, 65, 23, 31, 40, 16,
    54, 42, 56, 29, 34, 13,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(7, 32), (7, 40), (7, 55), (7, 68), (25, 19)]

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Chapters 1..10 are aligned 1:1 — no verse-number differences.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Reversed nun: WLC 4.20 attaches it at the end of 10:34 and 10:36 (after sof pasuq).
EXPECTED_REVERSED_NUN_VERSES: list[tuple[int, int]] = [(10, 34), (10, 36)]
# Puncta extraordinaria (U+05C4) inside words: 3:39 and 9:10.
EXPECTED_PUNCTA_VERSES: list[tuple[int, int]] = [(3, 39), (9, 10)]

# Per-chapter verse counts carrying paseq / maqqef (WLC Num.xml, chapters 1..36).
EXPECTED_PASEQ_BY_CHAPTER = [0, 0, 2, 6, 1, 3, 16, 1, 2, 4, 7, 0, 0, 2, 2, 2, 4, 2, 2, 2, 1, 1, 0, 0, 0, 4, 0, 0, 0, 1, 3, 3, 0, 0, 3, 0]
EXPECTED_MAQQEF_BY_CHAPTER = [28, 22, 40, 42, 28, 21, 76, 23, 23, 29, 29, 13, 32, 43, 31, 30, 25, 32, 22, 27, 27, 37, 23, 17, 16, 32, 23, 16, 19, 17, 40, 36, 25, 24, 29, 12]

# Ketiv/qere in Numbers 1..36: (chapter, verse) -> [(ketiv, qere), ...].
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 16): [("קריאי", "קְרוּאֵ֣י")],
    (12, 3): [("ענו", "עָנָ֣יו")],
    (14, 36): [("וילונו", "וַיַּלִּ֤ינוּ")],
    (16, 11): [("תלונו", "תַלִּ֖ינוּ")],
    (21, 32): [("ויירש", "וַיּ֖וֹרֶשׁ")],
    (23, 13): [("לך", "לְכָה")],
    (26, 9): [("קרואי", "קְרִיאֵ֣י")],
    (32, 7): [("תנואון", "תְנִיא֔וּן")],
    (34, 4): [("והיה", "וְהָיוּ֙")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(5, 21)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(5, 21), (6, 11), (8, 8), (8, 12)]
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
EXPECTED_LEV_ENTRY = {
    "code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT",
    "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859,
    "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json",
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


def ends_with_sof_pasuq(text: str) -> bool:
    if text.endswith(REVERSED_NUN):
        text = text[:-1]
    return text.endswith(SOF_PASUQ)


def parse_wlc_verse(v_el) -> str:
    """Reading text only (qere at the ketiv slot), same rules as build_num_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            # include inline <seg> text/tail inside a word (e.g. Num 27:1 large letter)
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
            elif typ == "x-reversednun":
                out.append(REVERSED_NUN)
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
    ap.add_argument("--data", default="data/books/num.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Num.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_reversed = [(c, v) for (c, v) in EXPECTED_REVERSED_NUN_VERSES if c <= loaded_n]
    expected_puncta = [(c, v) for (c, v) in EXPECTED_PUNCTA_VERSES if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 31 book entries (GEN + EXO + LEV + NUM + 27 NT)", len(entries) == 31, str(len(entries)))
    num_entries = [b for b in entries if b.get("code") == "NUM" or b.get("slug") == "num"]
    check("index has exactly one NUM entry", len(num_entries) == 1, str(len(num_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    if entries:
        check("GEN stays the first entry", entries[0] == EXPECTED_GEN_ENTRY, str(entries[0]))
        check("EXO stays the second entry (after GEN, before NT)", len(entries) > 1 and entries[1] == EXPECTED_EXO_ENTRY,
              str(entries[1] if len(entries) > 1 else None))
        check("LEV stays the third entry (after EXO, before NT)", len(entries) > 2 and entries[2] == EXPECTED_LEV_ENTRY,
              str(entries[2] if len(entries) > 2 else None))
        check("NUM is the fourth entry (after LEV, before NT)", len(entries) > 3 and entries[3].get("slug") == "num",
              str(entries[3].get("slug") if len(entries) > 3 else None))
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
    if num_entries:
        entry = num_entries[0]
        check("index NUM path", entry.get("path") == "data/books/num.json")
        check("index NUM slug", entry.get("slug") == "num")
        check("index NUM name", entry.get("name") == "민수기")
        check("index NUM name_en", entry.get("name_en") == "Numbers")
        check("index NUM testament OT", entry.get("testament") == "OT")
        check("index NUM chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index NUM total_chapters == 36", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index NUM is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index NUM editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index NUM he_is_translation = false", entry.get("he_is_translation") is False)
        check("index NUM verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index NUM ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index NUM he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code NUM", data["book"]["code"] == "NUM")
    check("book slug num", data["book"]["slug"] == "num")
    check("book name 민수기", data["book"]["name"] == "민수기")
    check("book name_en Numbers", data["book"].get("name_en") == "Numbers")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 36", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check("data chapters length >= 1 and <= 36", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))
    check("batch 1 is partial: 10 chapters loaded, is_partial true", loaded_n == 10 and data["book"]["is_partial"] is True,
          f"{loaded_n} / is_partial={data['book']['is_partial']}")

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
    reversed_found: list[tuple[int, int]] = []
    puncta_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='NUM'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Num.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_NUM_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Num"]', OSIS_NS)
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
                if not ends_with_sof_pasuq(he):
                    if ref in expected_no_sof:
                        no_sof_expected_found.append(ref)
                    else:
                        sof_pasuq_missing += 1
                        notes.append(f"no sof pasuq at {ref}")
                elif ref in expected_no_sof:
                    notes.append(f"unexpected sof pasuq at {ref} (exception list)")
                if REVERSED_NUN in he:
                    reversed_found.append(ref)
                    if ref not in expected_reversed:
                        notes.append(f"unexpected reversed nun at {ref}")
                if PUNCTUM in he or "\u05C5" in he:
                    puncta_found.append(ref)
                    if ref not in expected_puncta:
                        notes.append(f"unexpected punctum at {ref}")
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
            # versification: chapters 1..10 are aligned 1:1 (KRV slot = WLC verse)
            wkey = (i, x.get("v"))
            he_ref = x.get("he_ref")
            wlc_used.append(wkey)
            if "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref} (1:1 alignment, no verse-number difference)")
            if wlc_src is not None and wlc_src.get(wkey) != he:
                he_mismatch += 1
                notes.append(f"WLC mismatch at {ref} (WLC {wkey[0]}:{wkey[1]})")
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
            else:
                if "ketiv" in x or "qere" in x:
                    notes.append(f"unexpected ketiv/qere fields at {ref}")
                if "he_note" in x:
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
    check("verse-number difference verses (he_ref + he_note) match expected (none in 1..10)", sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("chapters 1..10 are aligned 1:1 with WLC (no he_ref anywhere)", sorted(he_ref_found) == [] and not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]),
          str(he_ref_found[:5]))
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
    check("every verse ends with sof pasuq except WLC 4.20 Num 7:32, 7:40, 7:55, 7:68 (source has none)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present (7:32, 7:40, 7:55, 7:68 for loaded chapters)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("reversed nun (U+05C6) at exactly 10:34 and 10:36", reversed_found == expected_reversed,
          f"{reversed_found} vs {expected_reversed}")
    check("puncta extraordinaria (U+05C4) at exactly 3:39 and 9:10", puncta_found == expected_puncta,
          f"{puncta_found} vs {expected_puncta}")
    if loaded_n <= len(EXPECTED_MAQQEF_BY_CHAPTER):
        exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
        exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
        check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses",
              maqqef_verses == exp_maqqef, str(maqqef_verses))
        check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses",
              paseq_verses == exp_paseq, str(paseq_verses))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite NUM rows == 1288", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Num.xml (reading text, 1:1 alignment)", he_mismatch == 0, str(he_mismatch))
        check("Num.xml WLC verses == 1289", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            (c, v)
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        ]
        check("every KRV slot maps to a distinct WLC verse (1..loaded)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)}")
        check(f"mapped WLC refs cover WLC Num 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = [k for k in krv_src if k[0] <= loaded_n]
            wlc_batch = [k for k in wlc_src if k[0] <= loaded_n]
            check(f"source Numbers 1..{loaded_n}: KRV and WLC verse totals match {expected_slots} slots",
                  len(krv_batch) == expected_slots and len(wlc_batch) == expected_slots,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_slots}")
            check(f"source Numbers 1..{loaded_n}: no unmapped KRV verse (ko_omitted none)",
                  all(k in wlc_src for k in krv_batch) and not EXPECTED_KO_OMITTED_ALL,
                  "mapping gap")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_num = json.dumps(data, ensure_ascii=False)
    check("num.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_num and '\"badge\":\"번역본\"' not in raw_num)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_NUM_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("num.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 2), (1, 16), (1, 54), (2, 1), (2, 34), (3, 1), (3, 39), (4, 1), (5, 21),
            (6, 1), (6, 11), (6, 27), (7, 1), (7, 32), (7, 40), (7, 55), (7, 68), (7, 89),
            (8, 1), (8, 8), (8, 12), (8, 26), (9, 1), (9, 10), (9, 23), (10, 1), (10, 34), (10, 35), (10, 36)]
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
    check("bracketed verses in loaded Numbers chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (5:21)", paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (5:21, 6:11, 8:8, 8:12)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Numbers chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Numbers chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "이스라엘 자손이 애굽 땅에서 나온 후 제 이년 이월 일일에 여호와께서 시내 광야 회막에서 모세에게 일러 가라사대",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיְדַבֵּ֨ר יְהוָ֧ה אֶל־מֹשֶׁ֛ה ... לֵאמֹֽר׃)",
              vmap.get((1, 1), {}).get("he") == "וַיְדַבֵּ֨ר יְהוָ֧ה אֶל־מֹשֶׁ֛ה בְּמִדְבַּ֥ר סִינַ֖י בְּאֹ֣הֶל מוֹעֵ֑ד בְּאֶחָד֩ לַחֹ֨דֶשׁ הַשֵּׁנִ֜י בַּשָּׁנָ֣ה הַשֵּׁנִ֗ית לְצֵאתָ֛ם מֵאֶ֥רֶץ מִצְרַ֖יִם לֵאמֹֽר׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (너희는 이스라엘 자손의 모든 회중 각 남자의 수를 ...)",
              vmap.get((1, 2), {}).get("ko") == "너희는 이스라엘 자손의 모든 회중 각 남자의 수를 그들의 가족과 종족을 따라 그 명수대로 계수할찌니",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:2 WLC Hebrew text (שְׂא֗וּ אֶת־רֹאשׁ֙ ... לְגֻלְגְּלֹתָֽם׃)",
              vmap.get((1, 2), {}).get("he") == "שְׂא֗וּ אֶת־רֹאשׁ֙ כָּל־עֲדַ֣ת בְּנֵֽי־יִשְׂרָאֵ֔ל לְמִשְׁפְּחֹתָ֖ם לְבֵ֣ית אֲבֹתָ֑ם בְּמִסְפַּ֣ר שֵׁמ֔וֹת כָּל־זָכָ֖ר לְגֻלְגְּלֹתָֽם׃",
              str(vmap.get((1, 2), {}).get("he")))
        x116 = vmap.get((1, 16), {})
        check("1:16 Korean text (그들은 회중에서 부름을 받은 자요 ...)",
              x116.get("ko") == "그들은 회중에서 부름을 받은 자요 그 조상 지파의 족장으로서 이스라엘 천만인의 두령이라",
              str(x116.get("ko")))
        check("1:16 ketiv/qere: ketiv קריאי, qere קְרוּאֵ֣י kept",
              x116.get("ketiv") == "קריאי" and x116.get("qere") == "קְרוּאֵ֣י", str(x116)[:200])
        check("1:16 he carries qere reading (קְרוּאֵ֣י) and not the ketiv",
              "קְרוּאֵ֣י" in x116.get("he", "") and "קריאי" not in x116.get("he", ""),
              x116.get("he", ""))
        check("1:16 he_note lists ketiv and qere",
              "קריאי" in x116.get("he_note", "") and "קְרוּאֵ֣י" in x116.get("he_note", ""),
              str(x116.get("he_note")))
        check("1:16 is WLC 1:16 (aligned 1:1, no he_ref)",
              "he_ref" not in x116 and x116.get("he", "").startswith("אֵ֚לֶּה קְרוּאֵ֣י הָעֵדָ֔ה"),
              str(x116.get("he_ref")))
        check("1:54 Korean text (last verse of chapter 1)",
              vmap.get((1, 54), {}).get("ko") == "이스라엘 자손이 그대로 행하되 여호와께서 모세에게 명하신대로 행하였더라",
              str(vmap.get((1, 54), {}).get("ko")))
        check("chapters 1..10: he_note only at 1:16 (ketiv/qere), no verse-number notes",
              sorted(ref for ref, x in vmap.items() if "he_note" in x) == [(1, 16)],
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x)[:5]))
    if loaded_n >= 2:
        check("2:1 Korean text (여호와께서 모세와 아론에게 일러 가라사대)",
              vmap.get((2, 1), {}).get("ko") == "여호와께서 모세와 아론에게 일러 가라사대",
              str(vmap.get((2, 1), {}).get("ko")))
        check("2:34 Korean text (last verse of chapter 2)",
              vmap.get((2, 34), {}).get("ko") == "이스라엘 자손이 여호와께서 모세에게 명하신대로 다 준행하여 각기 가족과 종족을 따르며 그 기를 따라 진 치기도 하며 진행하기도 하였더라",
              str(vmap.get((2, 34), {}).get("ko")))
    if loaded_n >= 3:
        check("3:1 Korean text (여호와께서 시내산에서 모세와 말씀하실 때에 ...)",
              vmap.get((3, 1), {}).get("ko") == "여호와께서 시내산에서 모세와 말씀하실 때에 아론과 모세의 낳은 자가 이러하니라",
              str(vmap.get((3, 1), {}).get("ko")))
        x339 = vmap.get((3, 39), {})
        check("3:39 puncta extraordinaria kept (וְׄאַׄהֲׄרֹ֛ׄןׄ with U+05C4)",
              "וְׄאַׄהֲׄרֹ֛ׄןׄ" in x339.get("he", ""),
              x339.get("he", ""))
        check("3:39 Korean text (모세와 아론이 여호와의 명을 좇아 레위인을 각 가족대로 계수한즉 ...)",
              x339.get("ko") == "모세와 아론이 여호와의 명을 좇아 레위인을 각 가족대로 계수한즉 일개월 이상 남자의 수효가 이만 이천명이었더라",
              str(x339.get("ko")))
        check("3:39 aligned 1:1 (no he_ref)", "he_ref" not in x339, str(x339.get("he_ref")))
    if loaded_n >= 4:
        check("4:1 Korean text (여호와께서 또 모세와 아론에게 일러 가라사대)",
              vmap.get((4, 1), {}).get("ko") == "여호와께서 또 모세와 아론에게 일러 가라사대",
              str(vmap.get((4, 1), {}).get("ko")))
    if loaded_n >= 5:
        x521 = vmap.get((5, 21), {})
        check("5:21 Korean text keeps parentheses and comma ((제사장이 ... 말할찌니라) ... 저줏거리, 맹셋거리가 ...)",
              x521.get("ko") == "(제사장이 그 여인으로 저주의 맹세를 하게 하고 그 여인에게 말할찌니라) 여호와께서 네 넓적다리로 떨어지고 네 배로 부어서 너로 네 백성 중에 저줏거리, 맹셋거리가 되게 하실찌라",
              str(x521.get("ko")))
        check("5:21 aligned 1:1 (no he_ref, no he_note)", "he_ref" not in x521 and "he_note" not in x521,
              str(x521.get("he_ref")))
    if loaded_n >= 6:
        check("6:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              vmap.get((6, 1), {}).get("ko") == "여호와께서 모세에게 일러 가라사대",
              str(vmap.get((6, 1), {}).get("ko")))
        check("6:1 WLC Hebrew text (וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃)",
              vmap.get((6, 1), {}).get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃",
              str(vmap.get((6, 1), {}).get("he")))
        check("6:11 Korean text keeps comma (제사장은 그 하나를 속죄 제물로, 하나를 번제물로 드려서 ...)",
              vmap.get((6, 11), {}).get("ko") == "제사장은 그 하나를 속죄 제물로, 하나를 번제물로 드려서 그의 시체로 인하여 얻은 죄를 속하고 또 그는 당일에 그의 머리를 성결케 할 것이며",
              str(vmap.get((6, 11), {}).get("ko")))
        check("6:27 Korean text (last verse of chapter 6)",
              vmap.get((6, 27), {}).get("ko") == "그들은 이같이 내 이름으로 이스라엘 자손에게 축복할찌니 내가 그들에게 복을 주리라",
              str(vmap.get((6, 27), {}).get("ko")))
    if loaded_n >= 7:
        check("7:1 Korean text (모세가 장막 세우기를 필하고 ...)",
              vmap.get((7, 1), {}).get("ko") == "모세가 장막 세우기를 필하고 그것에 기름을 발라 거룩히 구별하고 또 그 모든 기구와 단과 그 모든 기구에 기름을 발라 거룩히 구별한 날에",
              str(vmap.get((7, 1), {}).get("ko")))
        x732 = vmap.get((7, 32), {})
        x740 = vmap.get((7, 40), {})
        x755 = vmap.get((7, 55), {})
        x768 = vmap.get((7, 68), {})
        check("7:32 WLC has no sof pasuq (kept verbatim, ends ... מְלֵאָ֥ה קְטֹֽרֶת)",
              x732.get("he") == "כַּ֥ף אַחַ֛ת עֲשָׂרָ֥ה זָהָ֖ב מְלֵאָ֥ה קְטֹֽרֶת" and not x732.get("he", "").endswith("׃"),
              x732.get("he", ""))
        check("7:40 WLC has no sof pasuq (kept verbatim, ends ... אֶחָ֖ד לְחַטָּֽאת)",
              x740.get("he") == "שְׂעִיר־עִזִּ֥ים אֶחָ֖ד לְחַטָּֽאת" and not x740.get("he", "").endswith("׃"),
              x740.get("he", ""))
        check("7:55 WLC has no sof pasuq (kept verbatim, ends ... בַשֶּׁ֖מֶן לְמִנְחָֽה)",
              x755.get("he", "").endswith("בַשֶּׁ֖מֶן לְמִנְחָֽה") and not x755.get("he", "").endswith("׃"),
              x755.get("he", "")[-30:])
        check("7:68 WLC has no sof pasuq (kept verbatim, same as 7:32)",
              x768.get("he") == x732.get("he") and not x768.get("he", "").endswith("׃"),
              x768.get("he", ""))
        check("7:89 Korean text (last verse of chapter 7)",
              vmap.get((7, 89), {}).get("ko") == "모세가 회막에 들어가서 여호와께 말씀하려 할 때에 증거궤 위 속죄소 위의 두 그룹 사이에서 자기에게 말씀하시는 목소리를 들었으니 여호와께서 그에게 말씀하심이었더라",
              str(vmap.get((7, 89), {}).get("ko")))
    if loaded_n >= 8:
        check("8:1 Korean text (여호와께서 또 모세에게 일러 가라사대)",
              vmap.get((8, 1), {}).get("ko") == "여호와께서 또 모세에게 일러 가라사대",
              str(vmap.get((8, 1), {}).get("ko")))
        check("8:8 Korean text keeps comma (번제물로, 기름 섞은 고운 가루를 그 소제물로 ...)",
              vmap.get((8, 8), {}).get("ko") == "또 그들로 수송아지 하나를 번제물로, 기름 섞은 고운 가루를 그 소제물로 취하게 하고 그 외에 너는 또 수송아지 하나를 속죄제물로 취하고",
              str(vmap.get((8, 8), {}).get("ko")))
        check("8:12 Korean text keeps comma (속죄제물로, 하나는 번제물로)",
              vmap.get((8, 12), {}).get("ko") == "레위인으로 수송아지들의 머리에 안수케 하고 네가 그 하나는 속죄제물로, 하나는 번제물로 여호와께 드려 레위인을 속죄하고",
              str(vmap.get((8, 12), {}).get("ko")))
        check("8:26 Korean text (last verse of chapter 8)",
              vmap.get((8, 26), {}).get("ko") == "그 형제와 함께 회막에서 모시는 직무를 지킬 것이요 일하지 아니할 것이라 너는 레위인의 직무에 대하여 이같이 할찌니라",
              str(vmap.get((8, 26), {}).get("ko")))
    if loaded_n >= 9:
        check("9:1 Korean text (애굽 땅에서 나온 다음 해 정월에 ...)",
              vmap.get((9, 1), {}).get("ko") == "애굽 땅에서 나온 다음 해 정월에 여호와께서 시내 광야에서 모세에게 일러 가라사대",
              str(vmap.get((9, 1), {}).get("ko")))
        x910 = vmap.get((9, 10), {})
        check("9:10 puncta extraordinaria kept (רְחֹקָ֜הׄ with U+05C4)",
              "רְחֹקָ֜הׄ" in x910.get("he", ""),
              x910.get("he", ""))
        check("9:10 Korean text (이스라엘 자손에게 고하여 이르라 ...)",
              x910.get("ko") == "이스라엘 자손에게 고하여 이르라 너희나 너희 후손 중에 시체로 인하여 부정케 되든지 먼 여행 중에 있든지 할찌라도 다 여호와 앞에 마땅히 유월절을 지키되",
              str(x910.get("ko")))
        check("9:23 Korean text (last verse of chapter 9)",
              vmap.get((9, 23), {}).get("ko") == "곧 그들이 여호와의 명을 좇아 진을 치며 여호와의 명을 좇아 진행하고 또 모세로 전하신 여호와의 명을 따라 여호와의 직임을 지켰더라",
              str(vmap.get((9, 23), {}).get("ko")))
    if loaded_n >= 10:
        check("10:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              vmap.get((10, 1), {}).get("ko") == "여호와께서 모세에게 일러 가라사대",
              str(vmap.get((10, 1), {}).get("ko")))
        x1034 = vmap.get((10, 34), {})
        x1035 = vmap.get((10, 35), {})
        x1036 = vmap.get((10, 36), {})
        check("10:34 Korean text (그들이 행진할 때에 낮에는 여호와의 구름이 그 위에 덮였었더라)",
              x1034.get("ko") == "그들이 행진할 때에 낮에는 여호와의 구름이 그 위에 덮였었더라",
              str(x1034.get("ko")))
        check("10:34 WLC ends with sof pasuq + reversed nun (…הַֽמַּחֲנֶֽה׃׆)",
              x1034.get("he", "").endswith("הַֽמַּחֲנֶֽה׃" + REVERSED_NUN),
              x1034.get("he", "")[-20:])
        check("10:35 Korean text (궤가 떠날 때에는 모세가 가로되 ...)",
              x1035.get("ko") == "궤가 떠날 때에는 모세가 가로되 여호와여 일어나사 주의 대적들을 흩으시고 주를 미워하는 자로 주의 앞에서 도망하게 하소서 하였고",
              str(x1035.get("ko")))
        check("10:35 WLC Hebrew text (וַיְהִ֛י בִּנְסֹ֥עַ הָאָרֹ֖ן ... מִפָּנֶֽיךָ׃) — no reversed nun inside",
              x1035.get("he") == "וַיְהִ֛י בִּנְסֹ֥עַ הָאָרֹ֖ן וַיֹּ֣אמֶר מֹשֶׁ֑ה קוּמָ֣ה ׀ יְהוָ֗ה וְיָפֻ֨צוּ֙ אֹֽיְבֶ֔יךָ וְיָנֻ֥סוּ מְשַׂנְאֶ֖יךָ מִפָּנֶֽיךָ׃"
              and REVERSED_NUN not in x1035.get("he", ""),
              str(x1035.get("he")))
        check("10:36 Korean text (궤가 쉴 때에는 가로되 여호와여 이스라엘 천만인에게로 돌아오소서 하였더라)",
              x1036.get("ko") == "궤가 쉴 때에는 가로되 여호와여 이스라엘 천만인에게로 돌아오소서 하였더라",
              str(x1036.get("ko")))
        check("10:36 WLC ends with sof pasuq + reversed nun (…יִשְׂרָאֵֽל׃׆)",
              x1036.get("he", "").endswith("יִשְׂרָאֵֽל׃" + REVERSED_NUN),
              x1036.get("he", "")[-20:])
        check("chapters 1..10: 10:34 and 10:36 are the only verses with reversed nun (2)",
              sorted(ref for ref, x in vmap.items() if REVERSED_NUN in (x.get("he") or "")) == [(10, 34), (10, 36)],
              str(sorted(ref for ref, x in vmap.items() if REVERSED_NUN in (x.get("he") or ""))))
        check("chapters 1..10: 3:39 and 9:10 are the only verses with puncta extraordinaria (U+05C4)",
              sorted(ref for ref, x in vmap.items() if PUNCTUM in (x.get("he") or "") or "\u05C5" in (x.get("he") or "")) == [(3, 39), (9, 10)],
              str(sorted(ref for ref, x in vmap.items() if PUNCTUM in (x.get("he") or ""))))
        check("chapters 1..10 have 54, 34, 51, 49, 31, 27, 89, 26, 23, 36 verses (420; cumulative 420)",
              [c["verse_count"] for c in data["chapters"][:10]] == [54, 34, 51, 49, 31, 27, 89, 26, 23, 36],
              str([c["verse_count"] for c in data["chapters"][:10]]))
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref, 0 verse-number differences)",
              not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]),
              str(he_ref_found[:5]))
        check("batch 1 partial state: 10 chapters, 420 slots, is_partial true, total_chapters 36",
              loaded_n == 10 and total_slots == 420 and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 36,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1:16 only)", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("no ko_omitted verses in Numbers (loaded chapters)",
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
