#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Joshua sequential data (data/books/jos.json).

Works for batches 1 (chapters 1..10), 2 (chapters 11..20) and 3 (chapters
21..24, current default — cumulative 1..24, is_partial false — complete;
the file may hold any boundary).

Checks (exit non-zero on any failure):
  1. index.json JOS entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 24, is_partial) + jos.json structure,
     chapters 1..N, contiguous verse numbers; GEN first, EXO second, LEV third,
     NUM fourth, DEU fifth, JOS sixth (after DEU, before the New Testament) and
     the 27 NT entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Joshua 1..20: 2:13 only).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 Joshua has no exception
     (658/658 verses in the whole book; 128/128 in chapters 21..24).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     개역한글(1961) prints 2:13 as "12절과 상동" (the verse text is in 2:12) and
     the pinned sqlite has no text row for 2:13: that slot has ko null,
     ko_omitted true and he = WLC 2:13. Chapters 11..24 have no omission.
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Josh.xml (openscriptures/morphhb, when --wlc is given) — chapters 1..24
     are aligned 1:1 with WLC verse numbers (no he_ref anywhere in the book).
     Every WLC verse 1..N is used once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Joshua 1..10: 256 WLC verses / 255 KRV rows
     · 256 slots; 11..20: 274 / 274 · 274 slots; 21..24: 128 / 128 · 128 slots;
     1..24: 658 WLC / 657 KRV · 658 slots; whole book: 658 WLC verses / 657 KRV
     rows · 658 slots, 24 chapters, is_partial false).
  8. The parentheses in 3:15 and 12:7..12:8 and the commas in 8:33, 17:14, 22:8,
     22:22, 24:2 and 24:17 are kept verbatim; chapters 21..24 have no
     parentheses; Joshua 1..24 has no square brackets, 낫표 or ellipsis.
  9. Ketiv/qere: 30 verses in chapters 1..24 (32 pairs) — chapters 1..10 thirteen
     verses (fourteen pairs; 9:7 has two pairs), chapters 11..20 twelve verses
     (thirteen pairs; 18:19 has two pairs): 15:4 (והיה / וְהָי֛וּ), 15:47
     (הגבול / הַגָּד֖וֹל), 15:53 (וינים / וְיָנ֥וּם), 15:63 (יוכלו / יָכְל֥וּ),
     16:3 (תצאתו / תֹּצְאֹתָ֖יו), 18:12 (והיה / וְהָיוּ֙), 18:14 (והיה /
     וְהָי֣וּ), 18:19 (והיה / וְהָי֣וּ and תצאותיו / תֹּצְא֣וֹת), 18:24
     (העמני / הָֽעַמֹּנָ֛ה), 19:22 (ושחצומה / וְשַׁחֲצִ֨ימָה֙), 19:29
     (ויהיו / וְהָי֧וּ), 20:8 (גלון / גּוֹלָ֥ן); chapters 21..24 five verses
     (five pairs): 21:27 (גלון / גּוֹלָ֤ן), 22:7 (מעבר / בְּעֵ֥בֶר), 24:3
     (וארב / וָאַרְבֶּה֙), 24:8 (ואבאה / וָאָבִ֣יא), 24:15 (בעבר / מֵעֵ֣בֶר);
     `he` carries the qere reading and the verse keeps ketiv, qere and he_note
     fields.
 10. Versification: chapters 1..24 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the ketiv/qere verses).
 11. Special marks (WLC 4.20 Joshua 1..24):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4) anywhere
       in Joshua;
     - no large/small letters anywhere in Joshua;
     - paseq / maqqef presence by chapter as pinned from the source (1..24:
       paseq 2, 2, 1, 0, 3, 4, 1, 2, 2, 5, 1, 1, 3, 1, 3, 0, 1, 1, 4, 3,
       2, 9, 3, 4 · maqqef 16, 20, 16, 22, 14, 23, 23, 34, 20, 40, 22, 11, 29,
       13, 35, 8, 16, 23, 30, 9, 44, 32, 16, 31);
     - no-sof-pasuq exceptions: none in the whole book.

Usage:
  python3 scripts/verify_jos_data.py \\
      --data data/books/jos.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Josh.xml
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
EXPECTED_WLC_JOS_SHA256 = "a066200ab2269c0a86a2e9ba119a3d0fce8c5f7ecc44bb53ec134b83dffc6006"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = [(2, 13)]
EXPECTED_WLC_VERSES = 658
EXPECTED_KRV_VERSES = 657
TOTAL_CHAPTERS = 24
BATCH_CHAPTERS = 24
BATCH_BOUNDARIES = (10, 20, 24)
# WLC Josh.xml chapter verse counts for all 24 chapters (658 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    18, 24, 17, 24, 15, 27, 26, 35, 27, 43,
    23, 24, 33, 15, 63, 10, 18, 28, 51, 9,
    45, 34, 16, 33,
]
# KRV 1961 chapter verse counts (pinned sqlite has 657 rows; 2:13 is omitted).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    18, 23, 17, 24, 15, 27, 26, 35, 27, 43,
    23, 24, 33, 15, 63, 10, 18, 28, 51, 9,
    45, 34, 16, 33,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    18, 24, 17, 24, 15, 27, 26, 35, 27, 43,
    23, 24, 33, 15, 63, 10, 18, 28, 51, 9,
    45, 34, 16, 33,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10 are aligned 1:1 with WLC (chapter 2 skips slot 2:13 only
    because the Korean text is omitted — slot 2:13 still carries WLC 2:13).
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences in chapters 1..10: none (aligned 1:1).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere in Joshua 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 13 verses / 14 pairs (9:7 has two).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 13): [("אחותי", "אַחְיוֹתַ֔י")],
    (3, 4): [("ובינו", "וּבֵינָ֔יו")],
    (3, 16): [("באדם", "מֵֽאָדָ֤ם")],
    (4, 18): [("בעלות", "כַּעֲל֨וֹת")],
    (5, 1): [("עברנו", "עָבְרָ֑ם")],
    (6, 5): [("בשמעכם", "כְּשָׁמְעֲכֶם֙")],
    (6, 7): [("ויאמרו", "וַיֹּ֨אמֶר֙")],
    (6, 9): [("תקעו", "תֹּקְעֵ֖י")],
    (6, 13): [("הולך", "הָל֖וֹךְ")],
    (7, 21): [("ואראה", "וָאֵ֣רֶא")],
    (8, 11): [("בינו", "בֵּינָ֥יו")],
    (8, 16): [("בעיר", "בָּעַ֔י")],
    (9, 7): [("ויאמרו", "וַיֹּ֥אמֶר"), ("אכרות", "אֶֽכְרָת")],
    # chapters 11..20: twelve verses, thirteen pairs (18:19 has two pairs)
    (15, 4): [("והיה", "וְהָי֛וּ")],
    (15, 47): [("הגבול", "הַגָּד֖וֹל")],
    (15, 53): [("וינים", "וְיָנ֥וּם")],
    (15, 63): [("יוכלו", "יָכְל֥וּ")],
    (16, 3): [("תצאתו", "תֹּצְאֹתָ֖יו")],
    (18, 12): [("והיה", "וְהָיוּ֙")],
    (18, 14): [("והיה", "וְהָי֣וּ")],
    (18, 19): [("והיה", "וְהָי֣וּ"), ("תצאותיו", "תֹּצְא֣וֹת")],
    (18, 24): [("העמני", "הָֽעַמֹּנָ֛ה")],
    (19, 22): [("ושחצומה", "וְשַׁחֲצִ֨ימָה֙")],
    (19, 29): [("ויהיו", "וְהָי֧וּ")],
    (20, 8): [("גלון", "גּוֹלָ֥ן")],
    # chapters 21..24: five verses, five pairs
    (21, 27): [("גלון", "גּוֹלָ֤ן")],
    (22, 7): [("מעבר", "בְּעֵ֥בֶר")],
    (24, 3): [("וארב", "וָאַרְבֶּה֙")],
    (24, 8): [("ואבאה", "וָאָבִ֣יא")],
    (24, 15): [("בעבר", "מֵעֵ֣בֶר")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(3, 15), (12, 7), (12, 8)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(8, 33), (17, 14), (22, 8), (22, 22), (24, 2), (24, 17)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Josh.xml, 1..24).
EXPECTED_PASEQ_BY_CHAPTER = [2, 2, 1, 0, 3, 4, 1, 2, 2, 5, 1, 1, 3, 1, 3, 0, 1, 1, 4, 3, 2, 9, 3, 4]
EXPECTED_MAQQEF_BY_CHAPTER = [16, 20, 16, 22, 14, 23, 23, 34, 20, 40, 22, 11, 29, 13, 35, 8, 16, 23, 30, 9, 44, 32, 16, 31]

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
EXPECTED_NUM_ENTRY = {
    "code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT",
    "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288,
    "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_DEU_ENTRY = {
    "code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT",
    "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959,
    "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json",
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
    """Reading text only (qere at the ketiv slot), same rules as build_jos_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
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
    ap.add_argument("--data", default="data/books/jos.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Josh.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Joshua
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Joshua
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    jos_entries = [b for b in entries if b.get("code") == "JOS" or b.get("slug") == "jos"]
    check("index has exactly one JOS entry", len(jos_entries) == 1, str(len(jos_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    if entries:
        check("GEN stays the first entry", entries[0] == EXPECTED_GEN_ENTRY, str(entries[0]))
        check("EXO stays the second entry (after GEN, before NT)", len(entries) > 1 and entries[1] == EXPECTED_EXO_ENTRY,
              str(entries[1] if len(entries) > 1 else None))
        check("LEV stays the third entry (after EXO, before NT)", len(entries) > 2 and entries[2] == EXPECTED_LEV_ENTRY,
              str(entries[2] if len(entries) > 2 else None))
        check("NUM stays the fourth entry (after LEV, before DEU/NT)",
              len(entries) > 3 and entries[3] == EXPECTED_NUM_ENTRY,
              str(entries[3] if len(entries) > 3 else None))
        check("DEU stays the fifth entry (after NUM, before JOS/NT)",
              len(entries) > 4 and entries[4] == EXPECTED_DEU_ENTRY,
              str(entries[4] if len(entries) > 4 else None))
        check("JOS is the sixth entry (after DEU, before NT)", len(entries) > 5 and entries[5].get("slug") == "jos",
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
    if jos_entries:
        entry = jos_entries[0]
        check("index JOS path", entry.get("path") == "data/books/jos.json")
        check("index JOS slug", entry.get("slug") == "jos")
        check("index JOS name", entry.get("name") == "여호수아")
        check("index JOS name_en", entry.get("name_en") == "Joshua")
        check("index JOS testament OT", entry.get("testament") == "OT")
        check("index JOS chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index JOS total_chapters == 24", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index JOS is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index JOS editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index JOS he_is_translation = false", entry.get("he_is_translation") is False)
        check("index JOS verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index JOS ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index JOS he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code JOS", data["book"]["code"] == "JOS")
    check("book slug jos", data["book"]["slug"] == "jos")
    check("book name 여호수아", data["book"]["name"] == "여호수아")
    check("book name_en Joshua", data["book"].get("name_en") == "Joshua")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 24", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10/20 partial · 24 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10/20, false for 24)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")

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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='JOS'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Josh.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_JOS_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Josh"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                wlc_src[(cn, vn)] = parse_wlc_verse(v_el)
                if cn <= loaded_n:
                    for el in v_el.iter():
                        if el.tag.endswith("seg") and el.attrib.get("type") in ("x-large", "x-small"):
                            large_letters.append((cn, vn, el.text or ""))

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
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")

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
            # versification: KRV slot (i, v) maps to WLC verse(s) refs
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

    expected_slots = sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_wlc_total = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned 개역한글 slot counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check(f"verse-number difference verses (he_ref + he_note): none in 1..{loaded_n} (aligned 1:1 with WLC)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check(f"chapters 1..{loaded_n} are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"][:loaded_n] for x in ch["verses"]),
          str(he_ref_found[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (2:13)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 Joshua has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Joshua 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Joshua)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] if wlc_src is not None else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite JOS rows == 657", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Josh.xml (reading text, 1:1 versification)", he_mismatch == 0, str(he_mismatch))
        check("Josh.xml WLC verses == 658", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (chapters 1..{loaded_n} aligned 1:1)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Josh 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Joshua 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Joshua 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Joshua 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_jos = json.dumps(data, ensure_ascii=False)
    check("jos.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_jos and '\"badge\":\"번역본\"' not in raw_jos)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_JOS_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("jos.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 18), (2, 1), (2, 12), (2, 13), (2, 14), (2, 24),
        (3, 1), (3, 4), (3, 15), (3, 16), (3, 17), (4, 1), (4, 18), (4, 24),
        (5, 1), (5, 15), (6, 5), (6, 7), (6, 9), (6, 13), (6, 27),
        (7, 21), (7, 26), (8, 11), (8, 16), (8, 33), (8, 35),
        (9, 7), (9, 27), (10, 12), (10, 43),
        (11, 1), (11, 23), (12, 1), (12, 7), (12, 8), (12, 24), (13, 1), (13, 33),
        (14, 1), (14, 15), (15, 1), (15, 4), (15, 47), (15, 53), (15, 63),
        (16, 1), (16, 3), (16, 10), (17, 1), (17, 14), (17, 18),
        (18, 1), (18, 12), (18, 14), (18, 19), (18, 24), (18, 28),
        (19, 1), (19, 22), (19, 29), (19, 51), (20, 1), (20, 8), (20, 9),
    ]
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
    check("bracketed verses in loaded Joshua chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (3:15, 12:7, 12:8)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (8:33, 17:14, 22:8, 22:22, 24:2, 24:17)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Joshua chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Joshua chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "여호와의 종 모세가 죽은 후에 여호와께서 모세의 시종 눈의 아들 여호수아에게 일러 가라사대",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיְהִ֗י אַחֲרֵ֛י מ֥וֹת מֹשֶׁ֖ה ... לֵאמֹֽר׃)",
              vmap.get((1, 1), {}).get("he") == "וַיְהִ֗י אַחֲרֵ֛י מ֥וֹת מֹשֶׁ֖ה עֶ֣בֶד יְהוָ֑ה וַיֹּ֤אמֶר יְהוָה֙ אֶל־יְהוֹשֻׁ֣עַ בִּן־נ֔וּן מְשָׁרֵ֥ת מֹשֶׁ֖ה לֵאמֹֽר׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (내 종 모세가 죽었으니 …)",
              vmap.get((1, 2), {}).get("ko") == "내 종 모세가 죽었으니 이제 너는 이 모든 백성으로 더불어 일어나 이 요단을 건너 내가 그들 곧 이스라엘 자손에게 주는 땅으로 가라",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:18 Korean text (last verse of chapter 1)",
              vmap.get((1, 18), {}).get("ko") == "누구든지 당신의 명령을 거역하며 무릇 당신의 시키시는 말씀을 청종치 아니하는 자 그는 죽임을 당하리니 오직 당신은 마음을 강하게 하시며 담대히 하소서",
              str(vmap.get((1, 18), {}).get("ko")))
        check("chapters 1..10: he_note only at ketiv/qere verses (13 verses)",
              sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)
              == sorted(ref for ref in EXPECTED_QERE if ref[0] <= 10),
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)))
    if loaded_n >= 2:
        check("2:1 Korean text (눈의 아들 여호수아가 싯딤에서 …)",
              vmap.get((2, 1), {}).get("ko", "").startswith("눈의 아들 여호수아가 싯딤에서 두 사람을 정탐으로 가만히 보내며"),
              str(vmap.get((2, 1), {}).get("ko"))[:50])
        x212 = vmap.get((2, 12), {})
        check("2:12 Korean text (includes the 2:13 content; 개역한글 2:13 is '12절과 상동')",
              x212.get("ko") == "그러므로 청하노니 내가 너희를 선대하였은즉 너희도 내 아버지의 집을 선대하여 나의 부모와 남녀 형제와 무릇 그들에게 있는 모든 자를 살려주어 우리 생명을 죽는데서 건져내기로 이제 여호와로 맹세하고 내게 진실한 표를 내라",
              str(x212.get("ko")))
        x213 = vmap.get((2, 13), {})
        check("2:13 is a ko_omitted slot (ko null, ko_omitted true, standard ko_note)",
              x213.get("ko") is None and x213.get("ko_omitted") is True and x213.get("ko_note") == KO_OMITTED_NOTE,
              str(x213)[:200])
        check("2:13 WLC Hebrew text (וְהַחֲיִתֶ֞ם … מִמָּֽוֶת׃) kept with sof pasuq",
              x213.get("he") == "וְהַחֲיִתֶ֞ם אֶת־אָבִ֣י וְאֶת־אִמִּ֗י וְאֶת־אַחַי֙ וְאֶת־אַחְיוֹתַ֔י וְאֵ֖ת כָּל־אֲשֶׁ֣ר לָהֶ֑ם וְהִצַּלְתֶּ֥ם אֶת־נַפְשֹׁתֵ֖ינוּ מִמָּֽוֶת׃",
              str(x213.get("he")))
        check("2:13 ketiv/qere kept (ketiv אחותי, qere אַחְיוֹתַ֔י) and he carries the qere",
              x213.get("ketiv") == "אחותי" and x213.get("qere") == "אַחְיוֹתַ֔י"
              and "אַחְיוֹתַ֔י" in x213.get("he", "") and "אחותי" not in x213.get("he", ""),
              str(x213)[:260])
        check("2:13 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x213 and "절 번호 차이" not in x213.get("he_note", ""), str(x213.get("he_ref")))
        check("chapter 2 has 24 slots / 23 KRV verses (omitted_ko_verses [13])",
              data["chapters"][1]["verse_count"] == 24 and data["chapters"][1]["ko_count"] == 23
              and data["chapters"][1]["omitted_ko_verses"] == [13],
              str({k: data["chapters"][1][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
        check("2:14 Korean text follows the omitted slot (두 사람이 그에게 이르되 …)",
              vmap.get((2, 14), {}).get("ko", "").startswith("두 사람이 그에게 이르되 네가 우리의 이 일을 누설치 아니하면"),
              str(vmap.get((2, 14), {}).get("ko"))[:40])
        check("2:24 Korean text (last verse of chapter 2)",
              vmap.get((2, 24), {}).get("ko") == "또 여호수아에게 이르되 진실로 여호와께서 그 온 땅을 우리 손에 붙이셨으므로 그 땅의 모든 거민이 우리 앞에서 간담이 녹더이다",
              str(vmap.get((2, 24), {}).get("ko")))
    if loaded_n >= 3:
        x34 = vmap.get((3, 4), {})
        check("3:4 ketiv/qere: ketiv ובינו, qere וּבֵינָ֔יו kept",
              x34.get("ketiv") == "ובינו" and x34.get("qere") == "וּבֵינָ֔יו", str(x34)[:200])
        check("3:4 he carries qere reading (וּבֵינָ֔יו) and not the ketiv",
              "וּבֵינָ֔יו" in x34.get("he", "") and "ובינו" not in x34.get("he", ""), x34.get("he", ""))
        check("3:15 Korean text keeps parentheses ((요단이 모맥 거두는 시기에는 항상 언덕에 넘치더라) …)",
              vmap.get((3, 15), {}).get("ko") == "(요단이 모맥 거두는 시기에는 항상 언덕에 넘치더라) 궤를 멘 자들이 요단에 이르며 궤를 멘 제사장들의 발이 물가에 잠기자",
              str(vmap.get((3, 15), {}).get("ko")))
        x316 = vmap.get((3, 16), {})
        check("3:16 ketiv/qere: ketiv באדם, qere מֵֽאָדָ֤ם kept",
              x316.get("ketiv") == "באדם" and x316.get("qere") == "מֵֽאָדָ֤ם", str(x316)[:200])
        check("3:16 he carries qere reading (מֵֽאָדָ֤ם) and not the ketiv",
              "מֵֽאָדָ֤ם" in x316.get("he", "") and "באדם" not in x316.get("he", ""), x316.get("he", ""))
        check("3:17 Korean text (last verse of chapter 3)",
              vmap.get((3, 17), {}).get("ko") == "여호와의 언약궤를 멘 제사장들은 요단 가운데 마른 땅에 굳게 섰고 온 이스라엘 백성은 마른 땅으로 행하여 요단을 건너니라",
              str(vmap.get((3, 17), {}).get("ko")))
        check("chapter 3 has 17 verses, aligned 1:1 (no he_ref)", data["chapters"][2]["verse_count"] == 17)
    if loaded_n >= 4:
        x418 = vmap.get((4, 18), {})
        check("4:18 ketiv/qere: ketiv בעלות, qere כַּעֲל֨וֹת kept",
              x418.get("ketiv") == "בעלות" and x418.get("qere") == "כַּעֲל֨וֹת", str(x418)[:200])
        check("4:18 he carries qere reading (כַּעֲל֨וֹת) and not the ketiv",
              "כַּעֲל֨וֹת" in x418.get("he", "") and "בעלות" not in x418.get("he", ""), x418.get("he", ""))
        check("4:24 Korean text (last verse of chapter 4)",
              vmap.get((4, 24), {}).get("ko") == "이는 땅의 모든 백성으로 여호와의 손이 능하심을 알게 하며 너희로 너희 하나님 여호와를 영원토록 경외하게 하려 하심이라 하라",
              str(vmap.get((4, 24), {}).get("ko")))
        check("chapter 4 has 24 verses, aligned 1:1 (no he_ref)", data["chapters"][3]["verse_count"] == 24)
    if loaded_n >= 5:
        x51 = vmap.get((5, 1), {})
        check("5:1 ketiv/qere: ketiv עברנו, qere עָבְרָ֑ם kept",
              x51.get("ketiv") == "עברנו" and x51.get("qere") == "עָבְרָ֑ם", str(x51)[:200])
        check("5:1 he carries qere reading (עָבְרָ֑ם) and not the ketiv",
              "עָבְרָ֑ם" in x51.get("he", "") and "עברנו" not in x51.get("he", ""), x51.get("he", ""))
        check("5:15 Korean text (last verse of chapter 5)",
              vmap.get((5, 15), {}).get("ko") == "여호와의 군대장관이 여호수아에게 이르되 네 발에서 신을 벗으라 네가 선 곳은 거룩하니라 여호수아가 그대로 행하니라",
              str(vmap.get((5, 15), {}).get("ko")))
        check("chapter 5 has 15 verses, aligned 1:1 (no he_ref)", data["chapters"][4]["verse_count"] == 15)
    if loaded_n >= 6:
        for v, ket, qer in ((5, "בשמעכם", "כְּשָׁמְעֲכֶם֙"), (7, "ויאמרו", "וַיֹּ֨אמֶר֙"),
                            (9, "תקעו", "תֹּקְעֵ֖י"), (13, "הולך", "הָל֖וֹךְ")):
            x6 = vmap.get((6, v), {})
            check(f"6:{v} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x6.get("ketiv") == ket and x6.get("qere") == qer, str(x6)[:200])
            check(f"6:{v} he carries qere reading and not the ketiv",
                  qer in x6.get("he", "") and ket not in x6.get("he", ""), x6.get("he", ""))
        check("6:27 Korean text (last verse of chapter 6)",
              vmap.get((6, 27), {}).get("ko") == "여호와께서 여호수아와 함께 하시니 여호수아의 명성이 그 온 땅에 퍼지니라",
              str(vmap.get((6, 27), {}).get("ko")))
        check("chapter 6 has 27 verses, aligned 1:1 (no he_ref)", data["chapters"][5]["verse_count"] == 27)
    if loaded_n >= 7:
        x721 = vmap.get((7, 21), {})
        check("7:21 ketiv/qere: ketiv ואראה, qere וָאֵ֣רֶא kept",
              x721.get("ketiv") == "ואראה" and x721.get("qere") == "וָאֵ֣רֶא", str(x721)[:200])
        check("7:21 he carries qere reading (וָאֵ֣רֶא) and not the ketiv",
              "וָאֵ֣רֶא" in x721.get("he", "") and "ואראה" not in x721.get("he", ""), x721.get("he", ""))
        check("7:26 Korean text (last verse of chapter 7)",
              vmap.get((7, 26), {}).get("ko") == "그 위에 돌 무더기를 크게 쌓았더니 오늘날까지 있더라 여호와께서 그 극렬한 분노를 그치시니 그러므로 그곳 이름을 오늘날까지 아골 골짜기라 부르더라",
              str(vmap.get((7, 26), {}).get("ko")))
        check("chapter 7 has 26 verses, aligned 1:1 (no he_ref)", data["chapters"][6]["verse_count"] == 26)
    if loaded_n >= 8:
        x811 = vmap.get((8, 11), {})
        check("8:11 ketiv/qere: ketiv בינו, qere בֵּינָ֥יו kept",
              x811.get("ketiv") == "בינו" and x811.get("qere") == "בֵּינָ֥יו", str(x811)[:200])
        check("8:11 he carries qere reading (בֵּינָ֥יו) and not the ketiv",
              "בֵּינָ֥יו" in x811.get("he", "") and "בינו" not in x811.get("he", ""), x811.get("he", ""))
        x816 = vmap.get((8, 16), {})
        check("8:16 ketiv/qere: ketiv בעיר, qere בָּעַ֔י kept",
              x816.get("ketiv") == "בעיר" and x816.get("qere") == "בָּעַ֔י", str(x816)[:200])
        check("8:16 he carries qere reading (בָּעַ֔י) and not the ketiv",
              "בָּעַ֔י" in x816.get("he", "") and "בעיר" not in x816.get("he", ""), x816.get("he", ""))
        check("8:33 Korean text keeps comma (…그리심산 앞에, 절반은 에발산 앞에 섰으니…)",
              vmap.get((8, 33), {}).get("ko") == "온 이스라엘과 그 장로들과 유사들과 재판장들과 본토인 뿐 아니라 이방인까지 여호와의 언약궤를 멘 레위 사람 제사장들 앞에서 궤의 좌우에 서되 절반은 그리심산 앞에, 절반은 에발산 앞에 섰으니 이는 이왕에 여호와의 종 모세가 이스라엘 백성에게 축복하라고 명한대로 함이라",
              str(vmap.get((8, 33), {}).get("ko"))[:80])
        check("8:35 Korean text (last verse of chapter 8)",
              vmap.get((8, 35), {}).get("ko") == "모세의 명한 것은 여호수아가 이스라엘 온 회중과 여인과 아이와 그들 중에 동거하는 객들 앞에 낭독하지 아니한 말이 하나도 없었더라",
              str(vmap.get((8, 35), {}).get("ko")))
        check("chapter 8 has 35 verses, aligned 1:1 (no he_ref)", data["chapters"][7]["verse_count"] == 35)
    if loaded_n >= 9:
        x97 = vmap.get((9, 7), {})
        check("9:7 ketiv/qere: two pairs kept (ketiv ויאמרו אכרות / qere וַיֹּ֥אמֶר אֶֽכְרָת)",
              x97.get("ketiv") == "ויאמרו אכרות" and x97.get("qere") == "וַיֹּ֥אמֶר אֶֽכְרָת", str(x97)[:240])
        check("9:7 he carries both qere readings and not the ketiv",
              "וַיֹּ֥אמֶר" in x97.get("he", "") and "אֶֽכְרָת" in x97.get("he", "")
              and "ויאמרו" not in x97.get("he", "") and "אכרות" not in x97.get("he", ""),
              x97.get("he", ""))
        check("9:27 Korean text (last verse of chapter 9)",
              vmap.get((9, 27), {}).get("ko") == "그 날에 여호수아가 그들로 여호와의 택하신 곳에서 회중을 위하며 여호와의 단을 위하여 나무 패며 물 긷는 자를 삼았더니 오늘까지 이르니라",
              str(vmap.get((9, 27), {}).get("ko")))
        check("chapter 9 has 27 verses, aligned 1:1 (no he_ref)", data["chapters"][8]["verse_count"] == 27)
    if loaded_n >= 10:
        check("10:12 Korean text (태양아 너는 기브온 위에 머무르라 …)",
              vmap.get((10, 12), {}).get("ko") == "여호와께서 아모리 사람을 이스라엘 자손에게 붙이시던 날에 여호수아가 여호와께 고하되 이스라엘 목전에서 가로되 태양아 너는 기브온 위에 머무르라 달아 너도 아얄론 골짜기에 그리할찌어다 하매",
              str(vmap.get((10, 12), {}).get("ko")))
        check("10:43 Korean text + WLC Hebrew text (last verse of chapter 10)",
              vmap.get((10, 43), {}).get("ko") == "여호수아가 온 이스라엘로 더불어 길갈 진으로 돌아왔더라"
              and vmap.get((10, 43), {}).get("he") == "וַיָּ֤שָׁב יְהוֹשֻׁ֨עַ֙ וְכָל־יִשְׂרָאֵ֣ל עִמּ֔וֹ אֶל־הַֽמַּחֲנֶ֖ה הַגִּלְגָּֽלָה׃",
              str(vmap.get((10, 43), {}).get("ko"))[:60])
        check("chapters 1..10 have 18, 24, 17, 24, 15, 27, 26, 35, 27, 43 verse slots (256; KRV 255)",
              [c["verse_count"] for c in data["chapters"][:10]] == [18, 24, 17, 24, 15, 27, 26, 35, 27, 43]
              and [c["ko_count"] for c in data["chapters"][:10]] == [18, 23, 17, 24, 15, 27, 26, 35, 27, 43]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 256
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 255,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
              not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] <= 10][:5]))
        check("batch 1 state: chapters 1..10 intact (256 slots, 255 KRV, 2:13 omitted)",
              [c["verse_count"] for c in data["chapters"][:10]] == [18, 24, 17, 24, 15, 27, 26, 35, 27, 43]
              and [c["ko_count"] for c in data["chapters"][:10]] == [18, 23, 17, 24, 15, 27, 26, 35, 27, 43]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 256
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 255
              and data["chapters"][1]["omitted_ko_verses"] == [13],
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / {[c['ko_count'] for c in data['chapters'][:10]]}")
    if loaded_n >= 20:
        b2 = data["chapters"][10:20]
        check("chapters 11..20 have 23, 24, 33, 15, 63, 10, 18, 28, 51, 9 verse slots (274; KRV 274)",
              [c["verse_count"] for c in b2] == [23, 24, 33, 15, 63, 10, 18, 28, 51, 9]
              and [c["ko_count"] for c in b2] == [23, 24, 33, 15, 63, 10, 18, 28, 51, 9]
              and [c["he_count"] for c in b2] == [23, 24, 33, 15, 63, 10, 18, 28, 51, 9]
              and sum(c["verse_count"] for c in b2) == 274
              and sum(c["ko_count"] for c in b2) == 274
              and sum(c["he_count"] for c in b2) == 274,
              f"{[c['verse_count'] for c in b2]} / {[c['ko_count'] for c in b2]}")
        check("chapters 11..20: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b2),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b2 if c["omitted_ko_verses"]]))
        check("chapters 11..20 aligned 1:1 with WLC (no he_ref in 11..20)",
              not any("he_ref" in x for ch in b2 for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] >= 11][:5]))
        check("chapters 1..20 cumulative totals: 530 slots · 529 KRV rows · 530 WLC verses · ko_omitted 1 (2:13)",
              sum(c["verse_count"] for c in data["chapters"][:20]) == 530
              and sum(c["ko_count"] for c in data["chapters"][:20]) == 529
              and sum(c["he_count"] for c in data["chapters"][:20]) == 530
              and [r for r in omitted_found if r[0] <= 20] == [(2, 13)],
              f"{[sum(c[k] for c in data['chapters'][:20]) for k in ('verse_count', 'ko_count', 'he_count')]}")
        check("batch 2 state (loaded 20) keeps is_partial true and total_chapters 24",
              loaded_n == 24 or (data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 24),
              f"{loaded_n} / {data['book']['is_partial']}")
        check("chapters 11..20 have no ko_omitted slots (only 2:13 in 1..10 is omitted)",
              [x for ch in b2 for x in ch["verses"] if x.get("ko_omitted")] == [])

    if loaded_n >= 20:
        check("11:1 Korean text (하솔 왕 야빈이 이 소식을 듣고 …)",
              vmap.get((11, 1), {}).get("ko") == "하솔 왕 야빈이 이 소식을 듣고 마돈 왕 요밥과 시므론 왕과 악삽 왕과",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:23 Korean text (last verse of chapter 11: … 그 땅에 전쟁이 그쳤더라)",
              vmap.get((11, 23), {}).get("ko") == "이와 같이 여호수아가 여호와께서 모세에게 이르신 말씀대로 그 온 땅을 취하여 이스라엘 지파의 구별을 따라 기업으로 주었더라 그 땅에 전쟁이 그쳤더라",
              str(vmap.get((11, 23), {}).get("ko")))
        check("12:7 Korean text keeps opening parenthesis ((그 땅을 여호수아가 …)",
              vmap.get((12, 7), {}).get("ko", "").endswith("(그 땅을 여호수아가 이스라엘의 구별을 따라 그 지파에게 기업으로 주었으니"),
              str(vmap.get((12, 7), {}).get("ko"))[-60:])
        check("12:8 Korean text keeps closing parenthesis (… 여부스 사람의 땅이라)",
              vmap.get((12, 8), {}).get("ko") == "곧 산지와 평지와 아라바와 경사지와 광야와 남방 곧 헷 사람과 아모리 사람과 가나안 사람과 브리스 사람과 히위 사람과 여부스 사람의 땅이라)",
              str(vmap.get((12, 8), {}).get("ko")))
        check("12:24 Korean text (last verse of chapter 12: 도합 삼십 일 왕이었더라)",
              vmap.get((12, 24), {}).get("ko") == "하나는 디르사 왕이라 도합 삼십 일 왕이었더라",
              str(vmap.get((12, 24), {}).get("ko")))
        check("13:33 Korean text (last verse of chapter 13)",
              vmap.get((13, 33), {}).get("ko") == "오직 레위 지파에게는 모세가 기업을 주지 아니하였으니 이는 그들에게 말씀하심 같이 이스라엘 하나님 여호와께서 그 기업이 되심이었더라",
              str(vmap.get((13, 33), {}).get("ko")))
        check("14:15 Korean text (last verse of chapter 14: … 그 땅에 전쟁이 그쳤더라)",
              vmap.get((14, 15), {}).get("ko", "").endswith("그 땅에 전쟁이 그쳤더라"),
              str(vmap.get((14, 15), {}).get("ko"))[-40:])
        check("15:63 Korean text (last verse of chapter 15)",
              vmap.get((15, 63), {}).get("ko") == "예루살렘 거민 여부스 사람을 유다 자손이 쫓아내지 못하였으므로 여부스 사람이 오늘날까지 유다 자손과 함께 예루살렘에 거하니라",
              str(vmap.get((15, 63), {}).get("ko")))
        check("16:3 ketiv/qere: ketiv תצאתו, qere תֹצְאֹתָ֖יו kept",
              vmap.get((16, 3), {}).get("ketiv") == "תצאתו" and vmap.get((16, 3), {}).get("qere") == "תֹצְאֹתָ֖יו",
              str(vmap.get((16, 3), {}))[:200])
        check("16:10 Korean text (last verse of chapter 16)",
              vmap.get((16, 10), {}).get("ko") == "그들이 게셀에 거하는 가나안 사람을 쫓아내지 아니하였으므로 가나안 사람이 오늘날까지 에브라임 가운데 거하며 사역하는 종이 되니라",
              str(vmap.get((16, 10), {}).get("ko")))
        check("17:14 Korean text keeps comma (… 한 제비, 한 분깃으로만 내게 주심은 어찜이니이까)",
              vmap.get((17, 14), {}).get("ko") == "요셉 자손이 여호수아에게 말하여 가로되 여호와께서 지금까지 내게 복을 주시므로 내가 큰 민족이 되었거늘 당신이 나의 기업을 위하여 한 제비, 한 분깃으로만 내게 주심은 어찜이니이까",
              str(vmap.get((17, 14), {}).get("ko"))[:80])
        check("17:18 Korean text (last verse of chapter 17)",
              vmap.get((17, 18), {}).get("ko", "").endswith("가나안 사람이 비록 철병거를 가졌고 강할찌라도 네가 능히 그를 쫓아내리라"),
              str(vmap.get((17, 18), {}).get("ko"))[-50:])
        x1819 = vmap.get((18, 19), {})
        check("18:19 ketiv/qere: two pairs kept (ketiv והיה תצאותיו / qere וְהָי֣וּ תֹּצְא֣וֹת)",
              x1819.get("ketiv") == "והיה תצאותיו" and x1819.get("qere") == "וְהָי֣וּ תֹּצְא֣וֹת", str(x1819)[:240])
        check("18:19 he carries both qere readings and not the ketiv",
              "וְהָי֣וּ" in x1819.get("he", "") and "תֹּצְא֣וֹת" in x1819.get("he", "")
              and "והיה" not in x1819.get("he", "") and "תצאותיו" not in x1819.get("he", ""),
              x1819.get("he", ""))
        check("18:28 Korean text (last verse of chapter 18)",
              vmap.get((18, 28), {}).get("ko", "").endswith("십 사 성읍이요 또 그 촌락이라 이는 베냐민 자손이 그 가족대로 얻은 기업이었더라"),
              str(vmap.get((18, 28), {}).get("ko"))[-50:])
        check("19:51 Korean text (last verse of chapter 19)",
              vmap.get((19, 51), {}).get("ko", "").startswith("제사장 엘르아살과 눈의 아들 여호수아와 이스라엘 자손 지파의 족장들이 실로에서"),
              str(vmap.get((19, 51), {}).get("ko"))[:50])
        check("20:1 Korean text (여호와께서 여호수아에게 일러 가라사대)",
              vmap.get((20, 1), {}).get("ko") == "여호와께서 여호수아에게 일러 가라사대",
              str(vmap.get((20, 1), {}).get("ko")))
        check("20:9 Korean text + WLC Hebrew text (last verse of chapter 20 / batch 2)",
              vmap.get((20, 9), {}).get("ko") == "이는 곧 이스라엘 모든 자손과 그들 중에 우거하는 객을 위하여 선정한 성읍들로서 누구든지 부지중 살인한 자로 그리로 도망하여 피의 보수자의 손에 죽지 않게 하기 위함이며 그는 회중 앞에 설 때까지 거기 있을것이니라"
              and vmap.get((20, 9), {}).get("he") == "אֵ֣לֶּה הָיוּ֩ עָרֵ֨י הַמּֽוּעָדָ֜ה לְכֹ֣ל ׀ בְּנֵ֣י יִשְׂרָאֵ֗ל וְלַגֵּר֙ הַגָּ֣ר בְּתוֹכָ֔ם לָנ֣וּס שָׁ֔מָּה כָּל־מַכֵּה־נֶ֖פֶשׁ בִּשְׁגָגָ֑ה וְלֹ֣א יָמ֗וּת בְּיַד֙ גֹּאֵ֣ל הַדָּ֔ם עַד־עָמְד֖וֹ לִפְנֵ֥י הָעֵדָֽה׃",
              str(vmap.get((20, 9), {}).get("ko"))[:60])
        check("chapters 11..20 ketiv/qere verses present (15:4·15:47·15:53·15:63·16:3·18:12·18:14·18:19·18:24·19:22·19:29·20:8)",
              sorted(ref for ref, x in vmap.items() if "ketiv" in x and 11 <= ref[0] <= 20)
              == [(15, 4), (15, 47), (15, 53), (15, 63), (16, 3), (18, 12), (18, 14), (18, 19), (18, 24), (19, 22), (19, 29), (20, 8)],
              str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and 11 <= ref[0] <= 20)))

    if loaded_n >= 24:
        check("21:1 Korean text (때에 레위 사람의 족장들이 …)",
              vmap.get((21, 1), {}).get("ko") == "때에 레위 사람의 족장들이 제사장 엘르아살과 눈의 아들 여호수아와 이스라엘 자손의 지파 족장들에게 나아와",
              str(vmap.get((21, 1), {}).get("ko"))[:60])
        check("21:1 WLC Hebrew text (וַֽיִּגְּשׁ֗וּ רָאשֵׁי֙ … לִבְנֵ֥י יִשְׂרָאֵֽל׃)",
              vmap.get((21, 1), {}).get("he") == "וַֽיִּגְּשׁ֗וּ רָאשֵׁי֙ אֲב֣וֹת הַלְוִיִּ֔ם אֶל־אֶלְעָזָר֙ הַכֹּהֵ֔ן וְאֶל־יְהוֹשֻׁ֖עַ בִּן־נ֑וּן וְאֶל־רָאשֵׁ֛י אֲב֥וֹת הַמַּטּ֖וֹת לִבְנֵ֥י יִשְׂרָאֵֽל׃",
              str(vmap.get((21, 1), {}).get("he")))
        check("21:45 Korean text (last verse of chapter 21)",
              vmap.get((21, 45), {}).get("ko") == "여호와께서 이스라엘 족속에게 말씀하신 선한 일이 하나도 남음이 없이 다 응하였더라",
              str(vmap.get((21, 45), {}).get("ko")))
        check("22:8 Korean text keeps commas (… 은, 금, 동, 철과 …)",
              vmap.get((22, 8), {}).get("ko") == "일러 가로되 너희는 많은 재산과 심히 많은 가축과 은, 금, 동, 철과 심히 많은 의복을 가지고 너희의 장막으로 돌아가서 너희의 대적에게서 탈취한 것을 너희의 형제와 나눌찌니라 하매",
              str(vmap.get((22, 8), {}).get("ko"))[:80])
        check("22:22 Korean text keeps comma (전능하신 자 하나님 여호와, …)",
              vmap.get((22, 22), {}).get("ko", "").startswith("전능하신 자 하나님 여호와, 전능하신 자 하나님 여호와께서 아시나니"),
              str(vmap.get((22, 22), {}).get("ko"))[:50])
        check("22:34 Korean text (last verse of chapter 22)",
              vmap.get((22, 34), {}).get("ko") == "르우벤 자손과 갓 자손이 그 단을 엣이라 칭하였으니 우리 사이에 이 단은 여호와께서 하나님이 되시는 증거라 함이었더라",
              str(vmap.get((22, 34), {}).get("ko")))
        check("23:16 Korean text (last verse of chapter 23)",
              vmap.get((23, 16), {}).get("ko") == "만일 너희가 너희 하나님 여호와께서 너희에게 명하신 언약을 범하고 가서 다른 신들을 섬겨 그에게 절하면 여호와의 진노가 너희에게 미치리니 너희에게 주신 아름다운 땅에서 너희가 속히 망하리라",
              str(vmap.get((23, 16), {}).get("ko"))[:60])
        check("24:2 Korean text keeps comma (… 곧 아브라함의 아비, 나홀의 아비 데라가 …)",
              vmap.get((24, 2), {}).get("ko", "").startswith("여호수아가 모든 백성에게 이르되 이스라엘 하나님 여호와의 말씀에 옛적에 너희 조상들 곧 아브라함의 아비, 나홀의 아비 데라가"),
              str(vmap.get((24, 2), {}).get("ko"))[:60])
        x2127 = vmap.get((21, 27), {})
        check("21:27 ketiv/qere: ketiv גלון, qere גּוֹלָ֤ן kept",
              x2127.get("ketiv") == "גלון" and x2127.get("qere") == "גּוֹלָ֤ן", str(x2127)[:200])
        check("21:27 he carries qere reading (גּוֹלָ֤ן) and not the ketiv",
              "גּוֹלָ֤ן" in x2127.get("he", "") and "גלון" not in x2127.get("he", ""), x2127.get("he", ""))
        x227 = vmap.get((22, 7), {})
        check("22:7 ketiv/qere: ketiv מעבר, qere בְּעֵ֥בֶר kept",
              x227.get("ketiv") == "מעבר" and x227.get("qere") == "בְּעֵ֥בֶר", str(x227)[:200])
        check("22:7 he carries qere reading (בְּעֵ֥בֶר) and not the ketiv",
              "בְּעֵ֥בֶר" in x227.get("he", "") and "מעבר" not in x227.get("he", ""), x227.get("he", ""))
        x243 = vmap.get((24, 3), {})
        check("24:3 ketiv/qere: ketiv וארב, qere וָאַרְבֶּה֙ kept",
              x243.get("ketiv") == "וארב" and x243.get("qere") == "וָאַרְבֶּה֙", str(x243)[:200])
        check("24:3 he carries qere reading (וָאַרְבֶּה֙) and not the ketiv",
              "וָאַרְבֶּה֙" in x243.get("he", "") and "וארב" not in x243.get("he", ""), x243.get("he", ""))
        x248 = vmap.get((24, 8), {})
        check("24:8 ketiv/qere: ketiv ואבאה, qere וָאָבִ֣יא kept",
              x248.get("ketiv") == "ואבאה" and x248.get("qere") == "וָאָבִ֣יא", str(x248)[:200])
        check("24:8 he carries qere reading (וָאָבִ֣יא) and not the ketiv",
              "וָאָבִ֣יא" in x248.get("he", "") and "ואבאה" not in x248.get("he", ""), x248.get("he", ""))
        x2415 = vmap.get((24, 15), {})
        check("24:15 ketiv/qere: ketiv בעבר, qere מֵעֵ֣בֶר kept",
              x2415.get("ketiv") == "בעבר" and x2415.get("qere") == "מֵעֵ֣בֶר", str(x2415)[:200])
        check("24:15 he carries qere reading (מֵעֵ֣בֶר) and not the ketiv",
              "מֵעֵ֣בֶר" in x2415.get("he", "") and "בעבר" not in x2415.get("he", ""), x2415.get("he", ""))
        check("24:17 Korean text keeps comma (… 우리가 행한 모든 길에서, …)",
              vmap.get((24, 17), {}).get("ko", "").startswith("이는 우리 하나님 여호와 그가 우리와 우리 열조를 인도하여")
              and "모든 길에서," in vmap.get((24, 17), {}).get("ko", ""),
              str(vmap.get((24, 17), {}).get("ko"))[:60])
        check("24:33 Korean text + WLC Hebrew text (last verse of chapter 24 / whole book)",
              vmap.get((24, 33), {}).get("ko") == "아론의 아들 엘르아살도 죽으매 무리가 그를 그 아들 비느하스가 에브라임 산지에서 받은 산에 장사하였더라"
              and vmap.get((24, 33), {}).get("he") == "וְאֶלְעָזָ֥ר בֶּֽן־אַהֲרֹ֖ן מֵ֑ת וַיִּקְבְּר֣וּ אֹת֗וֹ בְּגִבְעַת֙ פִּֽינְחָ֣ס בְּנ֔וֹ אֲשֶׁ֥ר נִתַּן־ל֖וֹ בְּהַ֥ר אֶפְרָֽיִם׃",
              str(vmap.get((24, 33), {}).get("ko"))[:60])
        check("chapter 24 has 33 verses, aligned 1:1 (no he_ref)",
              data["chapters"][23]["verse_count"] == 33 and data["chapters"][23]["ko_count"] == 33
              and not any("he_ref" in vmap[(24, v)] for v in range(1, 34)),
              str(data["chapters"][23]["verse_count"]))
        b3 = data["chapters"][20:24]
        check("chapters 21..24 have 45, 34, 16, 33 verse slots (128; KRV 128 · WLC 128)",
              [c["verse_count"] for c in b3] == [45, 34, 16, 33]
              and [c["ko_count"] for c in b3] == [45, 34, 16, 33]
              and [c["he_count"] for c in b3] == [45, 34, 16, 33]
              and sum(c["verse_count"] for c in b3) == 128
              and sum(c["ko_count"] for c in b3) == 128
              and sum(c["he_count"] for c in b3) == 128,
              f"{[c['verse_count'] for c in b3]} / ko {[c['ko_count'] for c in b3]}")
        check("chapters 21..24: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b3),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b3 if c["omitted_ko_verses"]]))
        check("chapters 21..24 aligned 1:1 with WLC (no he_ref in 21..24); 0 he_ref verses in the whole book",
              not any("he_ref" in x for ch in b3 for x in ch["verses"])
              and len([r for r, x in vmap.items() if "he_ref" in x]) == 0,
              str(len([r for r, x in vmap.items() if "he_ref" in x])))
        check("chapters 21..24: 5 ketiv/qere verses (21:27, 22:7, 24:3, 24:8, 24:15); 30 ketiv/qere verses in the whole book",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and ("ketiv" in x or "qere" in x))
              == [(21, 27), (22, 7), (24, 3), (24, 8), (24, 15)]
              and len([r for r, x in vmap.items() if "ketiv" in x or "qere" in x]) == 30,
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and ("ketiv" in x or "qere" in x))))
        check("chapters 21..24: no parenthesis; 4 comma verses (22:8·22:22·24:2·24:17); no bracket/ellipsis/낫표",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and isinstance(x.get("ko"), str) and "," in x["ko"])
              == [(22, 8), (22, 22), (24, 2), (24, 17)]
              and not any("(" in (x.get("ko") or "") or ")" in (x.get("ko") or "")
                          for c in b3 for x in c["verses"]),
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and isinstance(x.get("ko"), str) and "," in x["ko"])))
        check("chapters 21..24: 128/128 verses end with sof pasuq · paseq 18 verses · maqqef 123 verses",
              sum(1 for c in b3 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 128
              and sum(1 for c in b3 for x in c["verses"] if PASEQ in x["he"]) == 18
              and sum(1 for c in b3 for x in c["verses"] if MAQQEF in x["he"]) == 123,
              f"sof {sum(1 for c in b3 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b3 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b3 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..24 (whole book): 658 slots · 657 KRV rows · 658 WLC verses, ko_omitted 1 (2:13), is_partial false, total 24",
              loaded_n == 24 and total_slots == 658 and total_ko == 657 and total_he == 658
              and omitted_found == [(2, 13)] and data["book"]["is_partial"] is False
              and data["book"]["total_chapters"] == 24
              and data["counts"] == {"chapters": 24, "verse_slots": 658, "ko_verses": 657, "he_verses": 658,
                                     "ko_omitted": [{"chapter": 2, "verse": 13}]},
              f"{loaded_n} chapters, {total_slots} slots, ko {total_ko}, he {total_he}, omitted {omitted_found}, partial={data['book']['is_partial']}")
        check("whole book: 658/658 verses end with sof pasuq · paseq 58 verses · maqqef 547 verses",
              sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 658
              and paseq_verses == 58 and maqqef_verses == 547,
              f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {paseq_verses} · maqqef {maqqef_verses}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..10: 13 verses / 14 pairs; 11..20: 12 verses / 13 pairs; 21..24: 5 verses / 5 pairs; 9:7 and 18:19 two pairs)", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded Joshua chapters match expected (2:13)",
          omitted_found == expected_omitted, f"{omitted_found} vs {expected_omitted}")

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
