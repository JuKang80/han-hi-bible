#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Numbers sequential data (data/books/num.json).

Works for batch 1 (chapters 1..10), batch 2 (chapters 1..20), batch 3
(chapters 1..30) or batch 4 (chapters 1..36 — complete Numbers).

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
     WLC Num.xml (openscriptures/morphhb, when --wlc is given) — versification-aware:
     chapters 1..10 are aligned 1:1 (no he_ref; 420/420 slots), chapters 11..20
     carry the chapter 16/17 boundary shift (개역한글 16:36..50 = WLC 17:1..15,
     개역한글 17:1..13 = WLC 17:16..28; 28 he_ref verses), and chapters 21..30
     carry three differences: 개역한글 26:1 = WLC 25:19+26:1 (joined),
     개역한글 29:40 = WLC 30:1, 개역한글 30:1..16 = WLC 30:2..17 (18 more
     he_ref verses; 46 he_ref verses through chapter 30, 1060 KRV slots and
     1061 distinct WLC verses covered). Chapters 31..36 are aligned 1:1 (both
     sources have 54, 42, 56, 29, 34, 13 verses; 228 more slots, no he_ref), so
     the whole book covers 1288 KRV slots with all 1289 WLC verses used exactly
     once (WLC 25:19 joined into 26:1). Every WLC verse 1..N is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Numbers 1..10: 420 WLC / 420 KRV verse slots;
     11..20: 316 / 316; 21..30: 325 WLC / 324 KRV slots; 31..36: 228 / 228; whole
     book: WLC 1289 / KRV 1288).
  8. The parentheses in 5:21 and the commas printed in 5:21, 6:11, 8:8, 8:12,
     14:14, 15:16, 16:5 (1..20), 22:18, 23:7, 24:4, 24:5, 24:16, 27:16, 28:2,
     29:39, 30:16 (21..30) and 31:11, 31:22, 31:50, 35:5 (31..36 — 20 comma
     verses whole book) are kept verbatim; Numbers 21..36 has no square
     brackets, 낫표, parentheses or ellipsis.
  9. Ketiv/qere: 1:16 (ketiv קריאי, qere קְרוּאֵ֣י), 12:3 (ענו / עָנָ֣יו),
     14:36 (וילונו / וַיַּלִּ֤ינוּ), 16:11 (תלונו / תַלִּ֖ינוּ), 21:32 (ויירש /
     וַיּ֖וֹרֶשׁ), 23:13 (לך / לְכָה), 26:9 (קרואי / קְרִיאֵ֣י), 32:7 (תנואון /
     תְנִיא֔וּן), 34:4 (והיה / וְהָיוּ֙) — nine in the whole book; `he` carries
     the qere reading and the verse keeps ketiv, qere and he_note fields.
 10. Versification: chapters 1..10 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the 1:16 ketiv/qere). Chapters
     11..20: 16:36..50 -> 17:1..15 and 17:1..13 -> 17:16..28 (28 he_ref verses with
     he_note). Chapters 21..30: 26:1 -> 25:19+26:1 (joined), 29:40 -> 30:1,
     30:1..16 -> 30:2..17 (17 he_ref verses with he_note). Chapters 31..36 are
     aligned 1:1 (no he_ref); all other verses 1:1.
 11. Special marks (WLC 4.20 Numbers 1..36):
     - reversed nun (U+05C6 ׆) at the end of 10:34 and 10:36 (after sof pasuq:
       "׃׆"); 10:35~36 themselves carry no reversed nun inside the verse text.
       Chapters 11..36 carry no reversed nun.
     - puncta extraordinaria (U+05C4) in 3:39, 9:10, 21:30 and 29:15, kept inside
       the words; chapters 31..36 carry none.
     - large letter: 27:5 large nun kept inside the word (מִשְׁפָּטָ֖ן).
     - paseq / maqqef presence by chapter as pinned from the source.
     - no-sof-pasuq exceptions: 7:32, 7:40, 7:55, 7:68 standalone; WLC 25:19
       (no sof pasuq in the source) is joined into KRV 26:1 before WLC 26:1's
       text, so the 26:1 `he` ends with WLC 26:1's sof pasuq.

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
# KRV 1961 verse slots: chapters 1..15, 18..24, 27..28 and 31..36 match WLC
# 1:1; chapters 16/17 (batch 2), 25 and 29/30 (batch 3: 26:1 absorbs WLC 25:19,
# 29:40 = WLC 30:1, 30:1..16 = WLC 30:2..17) differ.
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36,
    35, 16, 33, 45, 41, 50, 13, 32, 22, 29,
    35, 41, 30, 25, 18, 65, 23, 31, 40, 16,
    54, 42, 56, 29, 34, 13,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(7, 32), (7, 40), (7, 55), (7, 68), (25, 19)]
# WLC verses joined into another KRV slot: KRV 26:1 = WLC 25:19 + WLC 26:1.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (26, 1): ((25, 19), (26, 1)),
}
MERGED_WLC_ONLY: set[tuple[int, int]] = {r for refs in MERGED_WLC_REFS.values() for r in refs}

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it."""
    if ch == 16:
        if v <= 35:
            return ((16, v),)
        return ((17, v - 35),)      # 개역한글 16:36..50 = WLC 17:1..15
    if ch == 17:
        return ((17, v + 15),)      # 개역한글 17:1..13 = WLC 17:16..28
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]  # 개역한글 26:1 = WLC 25:19 + WLC 26:1
    if ch == 29 and v == 40:
        return ((30, 1),)           # 개역한글 29:40 = WLC 30:1
    if ch == 30:
        return ((30, v + 1),)       # 개역한글 30:1..16 = WLC 30:2..17
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: chapters 1..20 differ at 16:36..50 and 17:1..13 (28
# verses); chapters 21..30 add 26:1, 29:40 and 30:1..16 (18 verses).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Reversed nun: WLC 4.20 attaches it at the end of 10:34 and 10:36 (after sof pasuq).
EXPECTED_REVERSED_NUN_VERSES: list[tuple[int, int]] = [(10, 34), (10, 36)]
# Puncta extraordinaria (U+05C4) inside words: 3:39, 9:10, 21:30, 29:15.
EXPECTED_PUNCTA_VERSES: list[tuple[int, int]] = [(3, 39), (9, 10), (21, 30), (29, 15)]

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
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(5, 21), (6, 11), (8, 8), (8, 12), (14, 14), (15, 16), (16, 5), (22, 18), (23, 7), (24, 4), (24, 5), (24, 16), (27, 16), (28, 2), (29, 39), (30, 16), (31, 11), (31, 22), (31, 50), (35, 5)]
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
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n and (c, v) not in MERGED_WLC_ONLY]
    expected_reversed = [(c, v) for (c, v) in EXPECTED_REVERSED_NUN_VERSES if c <= loaded_n]
    expected_puncta = [(c, v) for (c, v) in EXPECTED_PUNCTA_VERSES if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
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
        check("NUM is the fourth entry (after LEV, before DEU/NT)", len(entries) > 3 and entries[3].get("slug") == "num",
              str(entries[3].get("slug") if len(entries) > 3 else None))
        check("DEU follows NUM as the fifth entry (before JOS/NT)", len(entries) > 4 and entries[4].get("slug") == "deu" and entries[4].get("testament") == "OT",
              str(entries[4].get("slug") if len(entries) > 4 else None))
        check("JOS follows DEU as the sixth entry (before NT)", len(entries) > 5 and entries[5].get("slug") == "jos" and entries[5].get("testament") == "OT",
              str(entries[5].get("slug") if len(entries) > 5 else None))
        check("JDG follows JOS as the seventh entry (before NT)", len(entries) > 6 and entries[6].get("slug") == "jdg" and entries[6].get("testament") == "OT",
              str(entries[6].get("slug") if len(entries) > 6 else None))
        check("RUT follows JDG as the eighth entry (before NT)", len(entries) > 7 and entries[7].get("slug") == "rut" and entries[7].get("testament") == "OT",
              str(entries[7].get("slug") if len(entries) > 7 else None))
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
    check("loaded at a defined batch boundary (10, 20, 30 or 36 chapters), is_partial matches",
          loaded_n in (10, 20, 30, 36) and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
            # versification: KRV slot (i, v) maps to one or more WLC verses (refs)
            refs = wlc_refs_for(i, x.get("v"))
            expected_ref_str = wlc_ref_label(refs) if refs != ((i, x.get("v")),) else None
            he_ref = x.get("he_ref")
            wlc_used.extend(refs)
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                expected_he = " ".join(wlc_src.get(r, "") for r in refs)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(refs)})")
            # ketiv/qere fields (a verse may carry several pairs)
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
    check("chapters 1..10 are aligned 1:1 with WLC (no he_ref in 1..10)",
          not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] <= 10][:5]))
    check("verse-number differences only in chapters 16, 17, 26, 29, 30",
          not any(c not in (16, 17, 26, 29, 30) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (16, 17, 26, 29, 30)][:5]))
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
    check("WLC 4.20 no-sof-pasuq exceptions present (7:32, 7:40, 7:55, 7:68 standalone; 25:19 joined into KRV 26:1)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("reversed nun (U+05C6) at exactly 10:34 and 10:36", reversed_found == expected_reversed,
          f"{reversed_found} vs {expected_reversed}")
    check("puncta extraordinaria (U+05C4) at exactly 3:39, 9:10, 21:30, 29:15 (loaded subset)", puncta_found == expected_puncta,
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
        check("WLC text verbatim vs Num.xml (reading text, versification-aware)", he_mismatch == 0, str(he_mismatch))
        check("Num.xml WLC verses == 1289", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check("every KRV slot maps to distinct WLC verse(s) (1..loaded, 25:19+26:1 joined)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        if loaded_n != 16:  # a batch ending mid 16/17 shift leaves WLC 17 partly unused
            check(f"mapped WLC refs cover WLC Num 1..{loaded_n} source exactly once",
                  set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
                  f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = [k for k in krv_src if k[0] <= loaded_n]
            wlc_batch = [k for k in wlc_src if k[0] <= loaded_n]
            exp_wlc_total = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
            check(f"source Numbers 1..{loaded_n}: KRV {expected_slots} slots and WLC {exp_wlc_total} verses",
                  len(krv_batch) == expected_slots and len(wlc_batch) == exp_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_slots} / {exp_wlc_total}")
            check(f"source Numbers 1..{loaded_n}: no unmapped KRV verse (ko_omitted none)",
                  all(r in wlc_src for k in krv_batch for r in wlc_refs_for(*k)) and not EXPECTED_KO_OMITTED_ALL,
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
            (8, 1), (8, 8), (8, 12), (8, 26), (9, 1), (9, 10), (9, 23), (10, 1), (10, 34), (10, 35), (10, 36),
            (11, 1), (11, 35), (12, 3), (12, 16), (13, 1), (13, 33), (14, 14), (14, 36), (14, 45),
            (15, 16), (15, 41), (16, 1), (16, 5), (16, 11), (16, 35), (16, 36), (16, 40), (16, 49), (16, 50),
            (17, 1), (17, 13), (18, 1), (18, 32), (19, 1), (19, 22), (20, 1), (20, 29),
            (21, 1), (21, 30), (21, 32), (21, 35), (22, 1), (22, 18), (23, 7), (23, 13),
            (24, 4), (24, 5), (24, 16), (25, 1), (25, 18), (26, 1), (26, 9), (26, 65),
            (27, 5), (27, 16), (27, 23), (28, 2), (28, 31), (29, 15), (29, 39), (29, 40),
            (30, 1), (30, 16), (31, 1), (31, 11), (31, 22), (31, 50), (31, 54), (32, 1),
            (32, 7), (32, 42), (33, 1), (33, 56), (34, 1), (34, 4), (34, 29), (35, 1),
            (35, 5), (35, 34), (36, 1), (36, 13)]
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
    check("comma verses match expected (5:21, 6:11, 8:8, 8:12, 14:14, 15:16, 16:5)", comma_found == expected_commas,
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
              sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10) == [(1, 16)],
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)[:5]))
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
              sorted(ref for ref, x in vmap.items() if ref[0] <= 10 and REVERSED_NUN in (x.get("he") or "")) == [(10, 34), (10, 36)],
              str(sorted(ref for ref, x in vmap.items() if ref[0] <= 10 and REVERSED_NUN in (x.get("he") or ""))))
        check("chapters 1..10: 3:39 and 9:10 are the only verses with puncta extraordinaria (U+05C4)",
              sorted(ref for ref, x in vmap.items() if ref[0] <= 10 and (PUNCTUM in (x.get("he") or "") or "\u05C5" in (x.get("he") or ""))) == [(3, 39), (9, 10)],
              str(sorted(ref for ref, x in vmap.items() if ref[0] <= 10 and PUNCTUM in (x.get("he") or ""))))
        check("chapters 1..10 have 54, 34, 51, 49, 31, 27, 89, 26, 23, 36 verses (420; cumulative 420)",
              [c["verse_count"] for c in data["chapters"][:10]] == [54, 34, 51, 49, 31, 27, 89, 26, 23, 36],
              str([c["verse_count"] for c in data["chapters"][:10]]))
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
              not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] <= 10][:5]))
        check("batch 1 state: at least 10 chapters, 420 slots, is_partial matches loaded chapters, total_chapters 36",
              loaded_n >= 10 and total_slots >= 420 and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
    if loaded_n >= 11:
        x111 = vmap.get((11, 1), {})
        check("11:1 Korean text (백성이 여호와의 들으시기에 악한 말로 원망하매 ...)",
              x111.get("ko") == "백성이 여호와의 들으시기에 악한 말로 원망하매 여호와께서 들으시고 진노하사 여호와의 불로 그들 중에 붙어서 진 끝을 사르게 하시매",
              str(x111.get("ko")))
        check("11:1 WLC Hebrew text (וַיְהִ֤י הָעָם֙ כְּמִתְאֹנְנִים ... הַמַּחֲנֶֽה׃)",
              x111.get("he", "").startswith("וַיְהִ֤י הָעָם֙ כְּמִתְאֹ֣נְנִ֔ים")
              and x111.get("he", "").endswith("בִּקְצֵ֥ה הַֽמַּחֲנֶֽה׃"),
              str(x111.get("he")))
        check("11:1 aligned 1:1 (no he_ref)", "he_ref" not in x111 and "he_note" not in x111, str(x111.get("he_ref")))
        check("11:1 has no ketiv/qere", "ketiv" not in x111 and "qere" not in x111)
        check("11:35 Korean text (last verse of chapter 11)",
              vmap.get((11, 35), {}).get("ko") == "백성이 기브롯 핫다아와에서 진행하여 하세롯에 이르러 거기 거하니라",
              str(vmap.get((11, 35), {}).get("ko")))
    if loaded_n >= 12:
        x123 = vmap.get((12, 3), {})
        check("12:3 Korean text (이 사람 모세는 온유함이 지면의 모든 사람보다 승하더라)",
              x123.get("ko") == "이 사람 모세는 온유함이 지면의 모든 사람보다 승하더라",
              str(x123.get("ko")))
        check("12:3 ketiv/qere: ketiv ענו, qere עָנָ֣יו kept",
              x123.get("ketiv") == "ענו" and x123.get("qere") == "עָנָ֣יו", str(x123)[:200])
        check("12:3 he carries qere reading (עָנָ֣יו) and not the ketiv",
              "עָנָ֣יו" in x123.get("he", "") and "ענו" not in x123.get("he", ""), x123.get("he", ""))
        check("12:3 he_note lists ketiv and qere",
              "ענו" in x123.get("he_note", "") and "עָנָ֣יו" in x123.get("he_note", ""),
              str(x123.get("he_note")))
        check("12:3 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x123 and "절 번호 차이" not in x123.get("he_note", ""), str(x123.get("he_ref")))
        check("12:16 Korean text (last verse of chapter 12)",
              vmap.get((12, 16), {}).get("ko") == "그 후에 백성이 하세롯에서 진행하여 바란 광야에 진을 치니라",
              str(vmap.get((12, 16), {}).get("ko")))
    if loaded_n >= 14:
        x1414 = vmap.get((14, 14), {})
        check("14:14 Korean text keeps comma (…구름기둥 가운데서, 밤에는 불기둥 가운데서…)",
              "," in x1414.get("ko", "") and "구름기둥 가운데서, 밤에는" in x1414.get("ko", ""),
              str(x1414.get("ko")))
        x1436 = vmap.get((14, 36), {})
        check("14:36 ketiv/qere: ketiv וילונו, qere וַיַּלִּ֤ינוּ kept",
              x1436.get("ketiv") == "וילונו" and x1436.get("qere") == "וַיַּלִּ֤ינוּ", str(x1436)[:200])
        check("14:36 he carries qere reading (וַיַּלִּ֤ינוּ) and not the ketiv",
              "וַיַּלִּ֤ינוּ" in x1436.get("he", "") and "וילונו" not in x1436.get("he", ""),
              x1436.get("he", ""))
        check("14:36 aligned 1:1 (no he_ref)", "he_ref" not in x1436, str(x1436.get("he_ref")))
        check("14:45 Korean text (last verse of chapter 14)",
              vmap.get((14, 45), {}).get("ko") == "아말렉인과 산지에 거하는 가나안인이 내려와 쳐서 파하고 호르마까지 이르렀더라",
              str(vmap.get((14, 45), {}).get("ko"))[:60])
    if loaded_n >= 15:
        check("15:16 Korean text keeps comma (한 법도, 한 규례니라)",
              vmap.get((15, 16), {}).get("ko") == "너희나 너희 중에 우거하는 타국인이나 한 법도, 한 규례니라",
              str(vmap.get((15, 16), {}).get("ko")))
        check("15:41 Korean text (last verse of chapter 15)",
              vmap.get((15, 41), {}).get("ko") == "나는 너희의 하나님이 되려하여 너희를 애굽 땅에서 인도하여 낸 여호와 너희 하나님이니라 나는 여호와 너희 하나님이니라",
              str(vmap.get((15, 41), {}).get("ko")))
        check("15:41 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((15, 41), {}))
    if loaded_n >= 16:
        check("16:5 Korean text keeps comma (…누구인지, 거룩한 자가 누구인지…)",
              "," in vmap.get((16, 5), {}).get("ko", ""), str(vmap.get((16, 5), {}).get("ko"))[:80])
        x1611 = vmap.get((16, 11), {})
        check("16:11 Korean text (이를 위하여 너와 너의 무리가 다 모여서 …)",
              x1611.get("ko") == "이를 위하여 너와 너의 무리가 다 모여서 여호와를 거스리는도다 아론은 어떠한 사람이관대 너희가 그를 원망하느냐",
              str(x1611.get("ko")))
        check("16:11 ketiv/qere: ketiv תלונו, qere תַלִּ֖ינוּ kept",
              x1611.get("ketiv") == "תלונו" and x1611.get("qere") == "תַלִּ֖ינוּ", str(x1611)[:200])
        check("16:11 he carries qere reading (תַלִּ֖ינוּ) and not the ketiv",
              "תַלִּ֖ינוּ" in x1611.get("he", "") and "תלונו" not in x1611.get("he", ""),
              x1611.get("he", ""))
        check("16:11 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x1611 and "절 번호 차이" not in x1611.get("he_note", ""), str(x1611.get("he_ref")))
        x1636 = vmap.get((16, 36), {})
        x1650 = vmap.get((16, 50), {})
        check("16:36 Korean text (여호와께서 모세에게 일러 가라사대)",
              x1636.get("ko") == "여호와께서 모세에게 일러 가라사대", str(x1636.get("ko")))
        check("16:36 he_ref = 17:1 and he_note explains the shift",
              x1636.get("he_ref") == "17:1"
              and "절 번호 차이" in x1636.get("he_note", "")
              and "개역한글 16:36" in x1636.get("he_note", "")
              and "WLC 17:1" in x1636.get("he_note", ""),
              str(x1636.get("he_note")))
        check("16:36 WLC Hebrew text = WLC 17:1 (וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃)",
              x1636.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃", str(x1636.get("he")))
        check("16:37 WLC Hebrew text = WLC 17:2 (starts אֱמֹ֨ר אֶל־אֶלְעָזָ֜ר)",
              vmap.get((16, 37), {}).get("he_ref") == "17:2"
              and vmap.get((16, 37), {}).get("he", "").startswith("אֱמֹ֨ר אֶל־אֶלְעָזָ֜ר"),
              str(vmap.get((16, 37), {}).get("he", ""))[:60])
        check("16:49 WLC Hebrew text = WLC 17:14 (starts וַיִּהְי֗וּ הַמֵּתִים֙)",
              vmap.get((16, 49), {}).get("he_ref") == "17:14"
              and vmap.get((16, 49), {}).get("he", "").startswith("וַיִּהְי֗וּ הַמֵּתִים֙"),
              str(vmap.get((16, 49), {}).get("he", ""))[:60])
        check("16:50 he_ref = 17:15 and WLC Hebrew text = WLC 17:15",
              x1650.get("he_ref") == "17:15"
              and x1650.get("he") == "וַיָּ֤שָׁב אַהֲרֹן֙ אֶל־מֹשֶׁ֔ה אֶל־פֶּ֖תַח אֹ֣הֶל מוֹעֵ֑ד וְהַמַּגֵּפָ֖ה נֶעֱצָֽרָה׃",
              str(x1650.get("he")))
        ch16_refs = sorted(v["v"] for v in vmap.values() if isinstance(v.get("he_ref"), str) and v["v"] <= 50 and v.get("he_ref", "").startswith("17:") and (16, v["v"]) in vmap)
        check("16:1..35 aligned 1:1 (no he_ref); 16:36..50 all 15 verses carry he_ref 17:1..17:15",
              not any("he_ref" in vmap[(16, v)] for v in range(1, 36))
              and [vmap[(16, v)].get("he_ref") for v in range(36, 51)] == [f"17:{v - 35}" for v in range(36, 51)],
              str([vmap[(16, v)].get("he_ref") for v in range(36, 51)][:5]))
        check("chapter 16 has 50 verses (KRV numbering)", data["chapters"][15]["verse_count"] == 50,
              str(data["chapters"][15]["verse_count"]))
    if loaded_n >= 17:
        x171 = vmap.get((17, 1), {})
        x1713 = vmap.get((17, 13), {})
        check("17:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              x171.get("ko") == "여호와께서 모세에게 일러 가라사대", str(x171.get("ko")))
        check("17:1 he_ref = 17:16 and WLC Hebrew text = WLC 17:16",
              x171.get("he_ref") == "17:16" and x171.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃",
              str(x171.get("he_ref")))
        check("17:13 he_ref = 17:28 and WLC Hebrew text = WLC 17:28 (כֹּ֣ל הַקָּרֵ֧ב ׀ … לִגְוֺֽעַ׃)",
              x1713.get("he_ref") == "17:28"
              and x1713.get("he") == "כֹּ֣ל הַקָּרֵ֧ב ׀ הַקָּרֵ֛ב אֶל־מִשְׁכַּ֥ן יְהוָ֖ה יָמ֑וּת הַאִ֥ם תַּ֖מְנוּ לִגְוֺֽעַ׃",
              str(x1713.get("he")))
        check("17:1..13 all 13 verses carry he_ref 17:16..17:28",
              [vmap[(17, v)].get("he_ref") for v in range(1, 14)] == [f"17:{v + 15}" for v in range(1, 14)],
              str([vmap[(17, v)].get("he_ref") for v in range(1, 14)][:5]))
        check("chapter 17 has 13 verses (KRV numbering)", data["chapters"][16]["verse_count"] == 13,
              str(data["chapters"][16]["verse_count"]))
    if loaded_n >= 18:
        check("18:1 Korean text (여호와께서 아론에게 이르시되 너와 네 아들들과 네 종족은 …)",
              vmap.get((18, 1), {}).get("ko", "").startswith("여호와께서 아론에게 이르시되 너와 네 아들들과 네 종족은"),
              str(vmap.get((18, 1), {}).get("ko"))[:60])
        check("18:1 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((18, 1), {}))
    if loaded_n >= 19:
        check("19:1 Korean text (여호와께서 모세와 아론에게 일러 가라사대)",
              vmap.get((19, 1), {}).get("ko") == "여호와께서 모세와 아론에게 일러 가라사대",
              str(vmap.get((19, 1), {}).get("ko")))
        x191 = vmap.get((19, 1), {})
        check("19:1 WLC Hebrew text (וַיְדַבֵּ֣ר יְהוָ֔ה אֶל־מֹשֶׁ֥ה וְאֶֽל־אַהֲרֹ֖ן לֵאמֹֽר׃)",
              x191.get("he") == "וַיְדַבֵּ֣ר יְהוָ֔ה אֶל־מֹשֶׁ֥ה וְאֶֽל־אַהֲרֹ֖ן לֵאמֹֽר׃", str(x191.get("he")))
        check("19:22 Korean text (last verse of chapter 19)",
              vmap.get((19, 22), {}).get("ko") == "부정한 자가 만진 것은 무엇이든지 부정할 것이며 그것을 만지는 자도 저녁까지 부정하리라",
              str(vmap.get((19, 22), {}).get("ko"))[-40:])
    if loaded_n >= 20:
        check("20:1 Korean text (정월에 이스라엘 자손 곧 온 회중이 신 광야에 이르러서 …)",
              vmap.get((20, 1), {}).get("ko", "").startswith("정월에 이스라엘 자손 곧 온 회중이 신 광야에 이르러서"),
              str(vmap.get((20, 1), {}).get("ko"))[:60])
        check("20:29 Korean text (last verse of chapter 20 / loaded last)",
              vmap.get((20, 29), {}).get("ko") == "온 회중 곧 이스라엘 온 족속이 아론의 죽은 것을 보고 위하여 삼십일을 애곡하였더라",
              str(vmap.get((20, 29), {}).get("ko")))
        check("20:29 WLC Hebrew text (וַיִּרְאוּ֙ כָּל־הָ֣עֵדָ֔ה … בֵּ֥ית יִשְׂרָאֵֽל׃)",
              vmap.get((20, 29), {}).get("he", "").startswith("וַיִּרְאוּ֙ כָּל־הָ֣עֵדָ֔ה") and vmap.get((20, 29), {}).get("he", "").endswith("בֵּ֥ית יִשְׂרָאֵֽל׃"),
              str(vmap.get((20, 29), {}).get("he"))[:60])
        check("chapters 11..20 have 35, 16, 33, 45, 41, 50, 13, 32, 22, 29 verses (316; cumulative through 20 = 736)",
              [c["verse_count"] for c in data["chapters"][10:20]] == [35, 16, 33, 45, 41, 50, 13, 32, 22, 29]
              and sum(c["verse_count"] for c in data["chapters"][:20]) == 736,
              f"{ [c['verse_count'] for c in data['chapters'][10:20]] } cumulative {sum(c['verse_count'] for c in data['chapters'][:20])}")
        check("batch 2 state: at least 20 chapters, 736 slots, is_partial matches loaded chapters, total_chapters 36",
              loaded_n >= 20 and total_slots >= 736 and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("verse-number differences in 1..20: exactly 28 verses (16:36..50 and 17:1..13), no he_ref elsewhere",
              [r for r in sorted(he_ref_found) if r[0] <= 20] == [(16, v) for v in range(36, 51)] + [(17, v) for v in range(1, 14)],
              str([r for r in he_ref_found if r[0] <= 20][:6]))
        check("chapters 11..20 carry no reversed nun (U+05C6) and no puncta extraordinaria (U+05C4), all 316 end with sof pasuq",
              not any(REVERSED_NUN in (x.get("he") or "") for ref, x in vmap.items() if 11 <= ref[0] <= 20)
              and not any(PUNCTUM in (x.get("he") or "") or "\u05C5" in (x.get("he") or "") for ref, x in vmap.items() if 11 <= ref[0] <= 20)
              and all(ends_with_sof_pasuq(x.get("he") or "") for ref, x in vmap.items() if 11 <= ref[0] <= 20),
              "special mark in 11..20")

    if loaded_n >= 21:
        x211 = vmap.get((21, 1), {})
        check("21:1 Korean text (남방에 거하는 가나안 사람 곧 아랏의 왕이 …)",
              x211.get("ko") == "남방에 거하는 가나안 사람 곧 아랏의 왕이 이스라엘이 아다림 길로 온다 함을 듣고 이스라엘을 쳐서 그 중 몇 사람을 사로잡은지라",
              str(x211.get("ko")))
        check("21:1 WLC Hebrew text (וַיִּשְׁמַ֞ע הַכְּנַעֲנִ֤י מֶֽלֶךְ־עֲרָד֙ …)",
              x211.get("he", "").startswith("וַיִּשְׁמַ֞ע הַכְּנַעֲנִ֤י מֶֽלֶךְ־עֲרָד֙") and x211.get("he", "").endswith("שֶֽׁבִי׃"),
              str(x211.get("he")))
        check("21:1 aligned 1:1 (no he_ref, no he_note, no ketiv/qere)",
              "he_ref" not in x211 and "he_note" not in x211 and "ketiv" not in x211)
        check("21:35 Korean text (last verse of chapter 21)",
              vmap.get((21, 35), {}).get("ko") == "이에 그와 그 아들들과 그 백성을 다 쳐서 한 사람도 남기지 아니하고 그 땅을 점령하였더라",
              str(vmap.get((21, 35), {}).get("ko")))
    if loaded_n >= 26:
        x2525 = vmap.get((25, 18), {})
        check("25:18 Korean text (last verse of chapter 25; KRV 25 has 18 verses)",
              x2525.get("ko") == "이는 그들이 궤계로 너희를 박해하되 브올의 일과 미디안 족장의 딸 곧 브올의 일로 염병이 일어난 날에 죽임을 당한 그들의 자매 고스비의 사건으로 너희를 유혹하였음이니라"
              and data["chapters"][24]["verse_count"] == 18,
              str(x2525.get("ko"))[:60])
        check("25:18 is WLC 25:18 (1:1; no he_ref)", "he_ref" not in x2525 and x2525.get("he", "").endswith("פְּעֽוֹר׃"),
              str(x2525.get("he_ref")))
        x261 = vmap.get((26, 1), {})
        check("26:1 Korean text (염병 후에 여호와께서 모세와 제사장 아론의 아들 엘르아살에게 …)",
              x261.get("ko") == "염병 후에 여호와께서 모세와 제사장 아론의 아들 엘르아살에게 일러 가라사대",
              str(x261.get("ko")))
        check("26:1 he_ref = 25:19+26:1 and he_note explains the joined WLC verses",
              x261.get("he_ref") == "25:19+26:1"
              and "절 번호 차이" in x261.get("he_note", "")
              and "개역한글 26:1" in x261.get("he_note", "")
              and "WLC 25:19+26:1" in x261.get("he_note", "")
              and "WLC 25:19와 26:1" in x261.get("he_note", ""),
              str(x261.get("he_note")))
        check("26:1 WLC Hebrew text = WLC 25:19 + space + WLC 26:1 (joined, ends with 26:1 sof pasuq)",
              x261.get("he") == "וַיְהִ֖י אַחֲרֵ֣י הַמַּגֵּפָ֑ה וַיֹּ֤אמֶר יְהוָה֙ אֶל־מֹשֶׁ֔ה וְאֶ֧ל אֶלְעָזָ֛ר בֶּן־אַהֲרֹ֥ן הַכֹּהֵ֖ן לֵאמֹֽר׃"
              and x261.get("he", "").endswith("לֵאמֹֽר׃"),
              str(x261.get("he")))
        x2632 = vmap.get((26, 2), {})
        check("26:2 aligned 1:1 (no he_ref) and WLC 26 text",
              "he_ref" not in x2632 and x2632.get("he", "").startswith("שְׂא֞וּ אֶת־רֹ֣אשׁ ׀"),
              str(x2632.get("he"))[:50])
        x269 = vmap.get((26, 9), {})
        check("26:9 ketiv/qere: ketiv קרואי, qere קְרִיאֵ֣י kept",
              x269.get("ketiv") == "קרואי" and x269.get("qere") == "קְרִיאֵ֣י", str(x269)[:200])
        check("26:9 he carries qere reading (קְרִיאֵ֣י) and not the ketiv",
              "קְרִיאֵ֣י" in x269.get("he", "") and "קרואי" not in x269.get("he", ""), x269.get("he", ""))
        check("26:9 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x269 and "절 번호 차이" not in x269.get("he_note", ""), str(x269.get("he_ref")))
        check("26:65 Korean text (last verse of chapter 26)",
              vmap.get((26, 65), {}).get("ko") == "이는 여호와께서 그들에게 대하여 말씀하시기를 그들이 반드시 광야에서 죽으리라 하셨음이라 이러므로 여분네의 아들 갈렙과 눈의 아들 여호수아 외에는 한 사람도 남지 아니하였더라",
              str(vmap.get((26, 65), {}).get("ko"))[:60])
    if loaded_n >= 27:
        x275 = vmap.get((27, 5), {})
        check("27:5 large letter word kept (מִשְׁפָּטָ֖ן with final nun)",
              x275.get("he") == "וַיַּקְרֵ֥ב מֹשֶׁ֛ה אֶת־מִשְׁפָּטָ֖ן לִפְנֵ֥י יְהוָֽה׃",
              str(x275.get("he")))
        check("27:5 aligned 1:1 (no he_ref)", "he_ref" not in x275)
        check("27:16 Korean text keeps comma (여호와, 모든 육체의 생명의 하나님이시여 …)",
              vmap.get((27, 16), {}).get("ko") == "여호와, 모든 육체의 생명의 하나님이시여 원컨대 한 사람을 이 회중 위에 세워서",
              str(vmap.get((27, 16), {}).get("ko")))
        check("27:23 Korean text (last verse of chapter 27)",
              vmap.get((27, 23), {}).get("ko") == "그에게 안수하여 위탁하되 여호와께서 자기에게 명하신대로 하였더라",
              str(vmap.get((27, 23), {}).get("ko")))
    if loaded_n >= 28:
        check("28:2 Korean text keeps comma (나의 예물, 나의 식물 되는 화제 …)",
              vmap.get((28, 2), {}).get("ko") == "이스라엘 자손에게 명하여 그들에게 이르라 나의 예물, 나의 식물 되는 화제, 나의 향기로운 것은 너희가 그 정한 시기에 삼가 내게 드릴찌니라",
              str(vmap.get((28, 2), {}).get("ko")))
        check("28:31 Korean text (last verse of chapter 28)",
              vmap.get((28, 31), {}).get("ko") == "너희는 다 흠 없는 것으로 상번제와 그 소제와 전제 외에 그것들을 드릴 것이니라",
              str(vmap.get((28, 31), {}).get("ko")))
    if loaded_n >= 29:
        x2915 = vmap.get((29, 15), {})
        check("29:15 puncta extraordinaria kept (וְעִשָּׂרׄוֹן֙ with U+05C4)",
              "וְעִשָּׂרׄוֹן֙" in x2915.get("he", "") and x2915.get("he", "") == "וְעִשָּׂרׄוֹן֙ עִשָּׂר֔וֹן לַכֶּ֖בֶשׂ הָאֶחָ֑ד לְאַרְבָּעָ֥ה עָשָׂ֖ר כְּבָשִֽׂים׃",
              x2915.get("he", ""))
        check("29:39 Korean text keeps commas (번제, 소제, 전제, 화목제를 …)",
              "," in vmap.get((29, 39), {}).get("ko", "") and "번제, 소제, 전제, 화목제를" in vmap.get((29, 39), {}).get("ko", ""),
              str(vmap.get((29, 39), {}).get("ko")))
        x2940 = vmap.get((29, 40), {})
        check("29:40 Korean text (모세가 여호와께서 자기로 명하신 모든 일을 …)",
              x2940.get("ko") == "모세가 여호와께서 자기로 명하신 모든 일을 이스라엘 자손에게 고하니라",
              str(x2940.get("ko")))
        check("29:40 he_ref = 30:1 and WLC Hebrew text = WLC 30:1",
              x2940.get("he_ref") == "30:1"
              and x2940.get("he") == "וַיֹּ֥אמֶר מֹשֶׁ֖ה אֶל־בְּנֵ֣י יִשְׂרָאֵ֑ל כְּכֹ֛ל אֲשֶׁר־צִוָּ֥ה יְהוָ֖ה אֶת־מֹשֶֽׁה׃",
              str((x2940.get("he_ref"), x2940.get("he"))))
        check("29:1..39 aligned 1:1 (no he_ref in 29:1..39)",
              not any("he_ref" in vmap[(29, v)] for v in range(1, 40)))
    if loaded_n >= 30:
        x301 = vmap.get((30, 1), {})
        x3016 = vmap.get((30, 16), {})
        check("30:1 Korean text (모세가 이스라엘 자손 지파의 두령들에게 일러 가로되 …)",
              x301.get("ko") == "모세가 이스라엘 자손 지파의 두령들에게 일러 가로되 여호와의 명령이 이러하니라",
              str(x301.get("ko")))
        check("30:1 he_ref = 30:2 and WLC Hebrew text = WLC 30:2",
              x301.get("he_ref") == "30:2"
              and x301.get("he") == "וַיְדַבֵּ֤ר מֹשֶׁה֙ אֶל־רָאשֵׁ֣י הַמַּטּ֔וֹת לִבְנֵ֥י יִשְׂרָאֵ֖ל לֵאמֹ֑ר זֶ֣ה הַדָּבָ֔ר אֲשֶׁ֖ר צִוָּ֥ה יְהוָֽה׃",
              str((x301.get("he_ref"), x301.get("he"))))
        check("30:16 Korean text keeps comma (남편이 아내에게, 아비가 …) and he_ref = 30:17",
              x3016.get("ko") == "이는 여호와께서 모세에게 명하신 율례니 남편이 아내에게, 아비가 자기 집에 있는 유년 여자에게 대한 것이니라"
              and x3016.get("he_ref") == "30:17"
              and x3016.get("he", "").endswith("בֵּ֥ית אָבִֽיהָ׃"),
              str((x3016.get("ko"), x3016.get("he_ref"))))
        check("30:1..16 all carry he_ref 30:2..30:17",
              [vmap[(30, v)].get("he_ref") for v in range(1, 17)] == [f"30:{v + 1}" for v in range(1, 17)],
              str([vmap[(30, v)].get("he_ref") for v in range(1, 17)][:5]))
        check("chapters 21..30 have 35, 41, 30, 25, 18, 65, 23, 31, 40, 16 verses (324; cumulative through 30 = 1060)",
              [c["verse_count"] for c in data["chapters"][20:30]] == [35, 41, 30, 25, 18, 65, 23, 31, 40, 16]
              and sum(c["verse_count"] for c in data["chapters"][:30]) == 1060,
              f"{[c['verse_count'] for c in data['chapters'][20:30]]} cumulative {sum(c['verse_count'] for c in data['chapters'][:30])}")
        check("batch 3 state: at least 30 chapters, 1060 slots, is_partial matches loaded chapters, total_chapters 36",
              loaded_n >= 30 and total_slots >= 1060 and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("verse-number differences in 21..30: exactly 18 verses (26:1, 29:40, 30:1..16)",
              [r for r in sorted(he_ref_found) if r[0] >= 21] == [(26, 1), (29, 40)] + [(30, v) for v in range(1, 17)],
              str([r for r in he_ref_found if r[0] >= 21]))
        check("chapters 21..30 carry no reversed nun (U+05C6); puncta only at 21:30 and 29:15; all 324 end with sof pasuq",
              not any(REVERSED_NUN in (x.get("he") or "") for ref, x in vmap.items() if 21 <= ref[0] <= 30)
              and sorted(ref for ref, x in vmap.items() if 21 <= ref[0] <= 30 and (PUNCTUM in (x.get("he") or "") or "\u05C5" in (x.get("he") or ""))) == [(21, 30), (29, 15)]
              and all(ends_with_sof_pasuq(x.get("he") or "") for ref, x in vmap.items() if 21 <= ref[0] <= 30),
              "special mark in 21..30")
        check("21:30 puncta extraordinaria kept (אֲשֶׁ֖רׄ with U+05C4)",
              "אֲשֶׁ֖רׄ" in vmap.get((21, 30), {}).get("he", "")
              and vmap.get((21, 30), {}).get("he", "").endswith("עַד־מֵֽידְבָֽא׃"),
              vmap.get((21, 30), {}).get("he", ""))
        check("21:32 ketiv/qere: ketiv ויירש, qere וַיּ֖וֹרֶשׁ kept and he carries qere",
              vmap.get((21, 32), {}).get("ketiv") == "ויירש"
              and vmap.get((21, 32), {}).get("qere") == "וַיּ֖וֹרֶשׁ"
              and "וַיּ֖וֹרֶשׁ" in vmap.get((21, 32), {}).get("he", "")
              and "he_ref" not in vmap.get((21, 32), {}),
              str(vmap.get((21, 32), {}).get("he")))
        check("23:13 ketiv/qere: ketiv לך, qere לְכָה kept and he carries qere (לְכָה־נָּ֨א)",
              vmap.get((23, 13), {}).get("ketiv") == "לך"
              and vmap.get((23, 13), {}).get("qere") == "לְכָה"
              and "לְכָה־נָּ֨א" in vmap.get((23, 13), {}).get("he", "")
              and "he_ref" not in vmap.get((23, 13), {}),
              str(vmap.get((23, 13), {}).get("he"))[:60])
        check("22:18·23:7·24:4·24:5·24:16 commas kept verbatim",
              "은, 금을" in vmap.get((22, 18), {}).get("ko", "")
              and "아람에서, 모압 왕이" in vmap.get((23, 7), {}).get("ko", "")
              and "저주하라, 와서" in vmap.get((23, 7), {}).get("ko", "")
              and vmap.get((24, 4), {}).get("ko", "").startswith("하나님의 말씀을 듣는 자, 전능자의")
              and vmap.get((24, 5), {}).get("ko", "").startswith("야곱이여 네 장막이, 이스라엘이여")
              and "아는 자, 전능자의" in vmap.get((24, 16), {}).get("ko", ""),
              str(vmap.get((22, 18), {}).get("ko"))[:60])

    if loaded_n >= 31:
        x311 = vmap.get((31, 1), {})
        check("31:1 Korean text (여호와께서 모세에게 일러 가라사대)",
              x311.get("ko") == "여호와께서 모세에게 일러 가라사대", str(x311.get("ko")))
        check("31:1 WLC Hebrew text (וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃)",
              x311.get("he") == "וַיְדַבֵּ֥ר יְהוָ֖ה אֶל־מֹשֶׁ֥ה לֵּאמֹֽר׃", str(x311.get("he")))
        check("31:1 aligned 1:1 (no he_ref, no he_note, no ketiv/qere)",
              "he_ref" not in x311 and "he_note" not in x311 and "ketiv" not in x311)
        check("31:11 Korean text keeps commas (탈취한것, 노략한것, …)",
              vmap.get((31, 11), {}).get("ko") == "탈취한것, 노략한것, 사람과 짐승을 다 취하니라",
              str(vmap.get((31, 11), {}).get("ko")))
        check("31:22 Korean text keeps commas (금, 은, 동, 철과 …)",
              vmap.get((31, 22), {}).get("ko") == "금, 은, 동, 철과 상납과 납의",
              str(vmap.get((31, 22), {}).get("ko")))
        check("31:50 Korean text keeps commas (발목고리, 손목고리, 인장반지, 귀고리, 팔고리들을 …)",
              "," in vmap.get((31, 50), {}).get("ko", "") and "발목고리, 손목고리, 인장반지, 귀고리, 팔고리들을" in vmap.get((31, 50), {}).get("ko", ""),
              str(vmap.get((31, 50), {}).get("ko"))[:80])
        check("31:54 Korean text (last verse of chapter 31)",
              vmap.get((31, 54), {}).get("ko") == "모세와 제사장 엘르아살이 천부장과 백부장들에게서 금을 취하여 회막에 들여서 여호와 앞에 이스라엘 자손의 기념을 삼았더라",
              str(vmap.get((31, 54), {}).get("ko")))
    if loaded_n >= 32:
        x327 = vmap.get((32, 7), {})
        check("32:1 Korean text (르우벤 자손과 갓 자손은 심히 많은 가축의 떼가 있었더라 …)",
              vmap.get((32, 1), {}).get("ko", "").startswith("르우벤 자손과 갓 자손은 심히 많은 가축의 떼가 있었더라"),
              str(vmap.get((32, 1), {}).get("ko"))[:60])
        check("32:7 ketiv/qere: ketiv תנואון, qere תְנִיא֔וּן kept",
              x327.get("ketiv") == "תנואון" and x327.get("qere") == "תְנִיא֔וּן", str(x327)[:200])
        check("32:7 he carries qere reading (תְנִיא֔וּן) and not the ketiv",
              "תְנִיא֔וּן" in x327.get("he", "") and "תנואון" not in x327.get("he", ""),
              x327.get("he", ""))
        check("32:7 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x327 and "절 번호 차이" not in x327.get("he_note", ""), str(x327.get("he_ref")))
        check("32:42 Korean text (last verse of chapter 32)",
              vmap.get((32, 42), {}).get("ko") == "노바는 가서 그낫과 그 향촌을 취하고 자기 이름을 따라서 노바라 칭하였더라",
              str(vmap.get((32, 42), {}).get("ko")))
    if loaded_n >= 33:
        check("33:1 Korean text (이스라엘 자손이 모세와 아론의 관할하에 그 항오대로 애굽 땅에서 나오던 때의 노정이 이러하니라)",
              vmap.get((33, 1), {}).get("ko") == "이스라엘 자손이 모세와 아론의 관할하에 그 항오대로 애굽 땅에서 나오던 때의 노정이 이러하니라",
              str(vmap.get((33, 1), {}).get("ko")))
        check("33:56 Korean text (last verse of chapter 33; 56 verses)",
              vmap.get((33, 56), {}).get("ko") == "나는 그들에게 행하기로 생각한 것을 너희에게 행하리라"
              and data["chapters"][32]["verse_count"] == 56,
              str(vmap.get((33, 56), {}).get("ko")))
    if loaded_n >= 34:
        x344 = vmap.get((34, 4), {})
        check("34:4 ketiv/qere: ketiv והיה, qere וְהָיוּ֙ kept",
              x344.get("ketiv") == "והיה" and x344.get("qere") == "וְהָיוּ֙", str(x344)[:200])
        check("34:4 he carries qere reading (וְהָיוּ֙) and not the ketiv",
              "וְהָיוּ֙" in x344.get("he", "") and "והיה" not in x344.get("he", ""),
              x344.get("he", ""))
        check("34:4 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x344 and "절 번호 차이" not in x344.get("he_note", ""), str(x344.get("he_ref")))
        check("34:29 Korean text (last verse of chapter 34)",
              vmap.get((34, 29), {}).get("ko") == "여호와께서 명하사 가나안 땅에서 이스라엘 자손에게 기업을 나누게 하신 자들이 이러하였더라",
              str(vmap.get((34, 29), {}).get("ko")))
    if loaded_n >= 35:
        check("35:5 Korean text keeps commas (동편으로 이천 규빗, 남편으로 이천 규빗, 서편으로 …)",
              vmap.get((35, 5), {}).get("ko", "") == "성을 중앙에 두고 성 밖 동편으로 이천 규빗, 남편으로 이천 규빗, 서편으로 이천 규빗, 북편으로 이천 규빗을 측량할찌니 이는 그들의 성읍의 들이며",
              str(vmap.get((35, 5), {}).get("ko"))[:80])
        check("35:34 Korean text (last verse of chapter 35)",
              vmap.get((35, 34), {}).get("ko") == "너희는 너희 거하는 땅 곧 나의 거하는 땅을 더럽히지 말라 나 여호와가 이스라엘 자손 중에 거함이니라",
              str(vmap.get((35, 34), {}).get("ko")))
    if loaded_n >= 36:
        check("36:1 Korean text (요셉 자손의 가족 중 므낫세의 손자 마길의 아들 길르앗 자손 가족의 두령들이 나아와 …)",
              vmap.get((36, 1), {}).get("ko", "").startswith("요셉 자손의 가족 중 므낫세의 손자 마길의 아들 길르앗 자손 가족의 두령들이 나아와"),
              str(vmap.get((36, 1), {}).get("ko"))[:60])
        check("36:13 Korean text (마지막 절 — 이는 여리고 맞은편 요단 가 모압 평지에서 …)",
              vmap.get((36, 13), {}).get("ko") == "이는 여리고 맞은편 요단 가 모압 평지에서 여호와께서 모세로 이스라엘 자손에게 명하신 명령과 규례니라",
              str(vmap.get((36, 13), {}).get("ko")))
        check("36:13 WLC Hebrew text (אֵ֣לֶּה הַמִּצְוֺ֞ת וְהַמִּשְׁפָּטִ֗ים … יְרֵחֽוֹ׃)",
              vmap.get((36, 13), {}).get("he", "").startswith("אֵ֣לֶּה הַמִּצְוֺ֞ת") and vmap.get((36, 13), {}).get("he", "").endswith("יְרֵחֽוֹ׃"),
              str(vmap.get((36, 13), {}).get("he"))[:50])
        check("chapters 31..36 have 54, 42, 56, 29, 34, 13 verses (228; cumulative 1288)",
              [c["verse_count"] for c in data["chapters"][30:36]] == [54, 42, 56, 29, 34, 13]
              and sum(c["verse_count"] for c in data["chapters"][30:36]) == 228
              and total_slots == 1288,
              f"{[c['verse_count'] for c in data['chapters'][30:36]]} total {total_slots}")
        check("batch 4 complete state: 36 chapters, 1288 slots, is_partial false, total_chapters 36",
              loaded_n == 36 and total_slots == 1288 and data["book"]["is_partial"] is False and data["book"]["total_chapters"] == 36,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("verse-number differences in 1..36: exactly 46 verses (16:36..50, 17:1..13, 26:1, 29:40, 30:1..16); none in 31..36",
              len(he_ref_found) == 46 and not any(r[0] >= 31 for r in he_ref_found)
              and [r for r in sorted(he_ref_found) if r[0] >= 31] == [],
              str(len(he_ref_found)))
        check("chapters 31..36 carry no reversed nun (U+05C6), no puncta (U+05C4); all 228 end with sof pasuq",
              not any(REVERSED_NUN in (x.get("he") or "") for ref, x in vmap.items() if 31 <= ref[0] <= 36)
              and not any(PUNCTUM in (x.get("he") or "") or "\u05C5" in (x.get("he") or "") for ref, x in vmap.items() if 31 <= ref[0] <= 36)
              and all(ends_with_sof_pasuq(x.get("he") or "") for ref, x in vmap.items() if 31 <= ref[0] <= 36),
              "special mark in 31..36")
        check("chapters 31..36 aligned 1:1 with WLC (no he_ref, no 절 번호 차이 notes)",
              not any("he_ref" in x for ch in data["chapters"][30:36] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] >= 31][:5]))

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1:16; 12:3, 14:36, 16:11; 21:32, 23:13, 26:9; 32:7, 34:4)", qere_in_data == expected_qere_refs,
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
