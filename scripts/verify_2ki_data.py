#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 2 Kings sequential data (data/books/2ki.json).

Batch 1 state: chapters 1..10 — first batch of the book (is_partial true,
total_chapters 25, 296 slots, 296 WLC verses). The book is added in three
batches (10 · 20 · 25); this file audits the loaded batch-1 state and stays
valid on the batch boundaries 10, 20 and 25.

Checks (exit non-zero on any failure):
  1. index.json 2KI entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 25, is_partial true at loaded 10)
     + 2ki.json structure, chapters 1..N, contiguous verse numbers; GEN..1KI
     (first eleven OT books unchanged, 1KI eleventh) and 2KI (twelfth, after
     1KI) before the 27 NT entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 2 Kings has no omission in 1..25 (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 2 Kings has no
     exception (719/719 WLC verses in the whole book; 296/296 slots in 1..10).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 719 2 Kings rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 2Kgs.xml (openscriptures/morphhb, when --wlc is given) under the
     versification-aware slot → WLC mapping below. Every WLC verse 1..10 is
     used once across the 296 slots (aligned 1:1).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (2 Kings 1..10: 296 slots / 296 KRV rows /
     296 WLC verses, 10 of 25 chapters — partial). Whole book: KRV 719, WLC 719.
  8. The comma verses 4:34 (자기 입을 그 입에, …), 6:5 (아아, 내 주여 …) and
     6:15 (아아, 내 주여 …) are kept verbatim; 2 Kings 1..10 has no
     parentheses, square brackets, ellipsis or 낫표 (1961).
  9. Ketiv/qere: chapters 1..10 have 25 ketiv/qere verses (27 pairs: 4:7 and
     4:23 have two pairs each; 6:25 has a ketiv phrase of two words): 2:16,
     3:24, 4:2, 4:3, 4:5, 4:7 (two pairs), 4:16, 4:23 (two pairs), 4:34, 5:9,
     5:12, 5:25, 6:10, 6:25, 7:12, 7:13, 7:15, 8:1, 8:10, 8:17, 9:15, 9:25,
     9:33, 9:37, 10:27. Ketiv-only (empty qere reading): 5:18 (ketiv נא — kept
     in `he` as written, verse has ketiv + he_note but no qere field).
     No qere-only verse in chapters 1..10 (19:31 and 19:37 are in batch 2).
     `he` carries the qere reading and ketiv/qere verses keep ketiv, qere and
     he_note fields.
 10. Versification: chapters 1..10 are aligned 1:1 with WLC — no he_ref
     (0 verse-number differences). The chapter 11..12 shift (KRV ch11 21 /
     WLC 20; KRV ch12 21 / WLC 22 — WLC KJV cross-reference notes 12:1 →
     KJV 11:21 … 12:22 → KJV 12:21) is mapped in batch 2.
 11. Special marks (WLC 4.20 2 Kings 1..10):
     - no reversed nun (U+05C6 ׆) anywhere in 2 Kings;
     - no puncta extraordinaria (U+05C4/U+05C5) anywhere in 2 Kings;
     - no large/small letters and no suspended letter anywhere in 2 Kings;
     - paseq / maqqef presence as pinned from the source (1..10: paseq 27
       verses · maqqef 271 verses);
     - no-sof-pasuq exception: none in the whole book.

Usage:
  python3 scripts/verify_2ki_data.py \
      --data data/books/2ki.json --index data/index.json \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Kgs.xml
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
EXPECTED_WLC_2KI_SHA256 = "056db5393beaef0a1159d9bcaac7dfd865df9bab2eb240ea90e9fa3f0c0e7449"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 719
EXPECTED_KRV_VERSES = 719
TOTAL_CHAPTERS = 25
BATCH_CHAPTERS = 10
BATCH_BOUNDARIES = (10, 20, 25)
# WLC 2Kgs.xml chapter verse counts for all 25 chapters (719 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    20, 22, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]
# KRV 1961 chapter verse counts (pinned sqlite has 719 rows; ch11 21 vs WLC 20
# and ch12 21 vs WLC 22 differ — mapped in batch 2).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    21, 21, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    21, 21, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]

# WLC 4.20 2 Kings: every verse ends with sof pasuq (no exception, 719/719).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


# WLC verses joined into a single 개역한글 slot with another WLC verse:
# none in 2 Kings.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10 are aligned 1:1 with WLC (no he_ref). The chapter 11..12
    shift (KRV ch11 21 = WLC 11:1..20 + WLC 12:1; KRV ch12 21 = WLC 12:2..22)
    is mapped in batch 2.
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside 2 Kings (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: none in chapters 1..10 (aligned 1:1 with WLC).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 2 Kings 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 25 verses / 27 pairs
# (4:7 and 4:23 have two pairs each; 6:25 has a ketiv phrase of two words).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 16): [('הגיאות', 'הַגֵּאָי֑וֹת')],
    (3, 24): [('ויבו', 'וַיַּכּוּ')],
    (4, 2): [('לכי', 'לָ֖ךְ')],
    (4, 3): [('שכנכי', 'שְׁכֵנָ֑יִךְ')],
    (4, 5): [('מיצקת', 'מוֹצָֽקֶת')],
    (4, 7): [('נשיכי', 'נִשְׁיֵ֑ךְ'), ('בניכי', 'וּבָנַ֔יִךְ')],
    (4, 16): [('אתי', 'אַ֖תְּ')],
    (4, 23): [('אתי', 'אַ֣תְּ'), ('הלכתי', 'הֹלֶ֤כֶת')],
    (4, 34): [('כפו', 'כַּפָּ֔יו')],
    (5, 9): [('בסוסו', 'בְּסוּסָ֣יו')],
    (5, 12): [('אבנה', 'אֲמָנָ֨ה')],
    (5, 25): [('מאן', 'מֵאַ֖יִן')],
    (6, 10): [('והזהירה', 'וְהִזְהִיר֖וֹ')],
    (6, 25): [('חרי יונים', 'דִּבְיוֹנִ֖ים')],
    (7, 12): [('בהשדה', 'בַשָּׂדֶה֙')],
    (7, 13): [('ההמון', 'הֲמ֤וֹן')],
    (7, 15): [('בהחפזם', 'בְּחָפְזָ֑ם')],
    (8, 1): [('אתי', 'אַ֣תְּ')],
    (8, 10): [('לא', 'ל֖וֹ')],
    (8, 17): [('שנה', 'שָׁנִ֔ים')],
    (9, 15): [('לגיד', 'לְהַגִּ֥יד')],
    (9, 25): [('שלשה', 'שָֽׁלִשׁ֔וֹ')],
    (9, 33): [('שמטהו', 'שִׁמְט֖וּהָ')],
    (9, 37): [('והית', 'וְֽהָיְתָ֞ה')],
    (10, 27): [('למחראות', 'לְמֽוֹצָא֖וֹת')],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# 5:18 has ketiv נא with <rdg type="x-qere" /> — no qere field on the verse.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {(5, 18): "נא"}
# No qere-only verse in 2 Kings 1..10 (19:31, 19:37 are in batch 2).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(4, 34), (6, 5), (6, 15)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC 2Kgs.xml, slot chapters 1..25).
EXPECTED_PASEQ_BY_CHAPTER = [3, 4, 2, 3, 5, 1, 3, 2, 1, 3, 4, 1, 4, 0, 0, 0, 2, 4, 7, 3, 1, 4, 5, 4, 5]
EXPECTED_MAQQEF_BY_CHAPTER = [16, 23, 26, 38, 23, 31, 19, 29, 34, 32, 19, 21, 23, 27, 38, 20, 37, 37, 32, 19, 24, 18, 37, 20, 28]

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
EXPECTED_JOS_ENTRY = {
    "code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT",
    "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658,
    "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}

EXPECTED_RUT_ENTRY = {
    "code": "RUT", "slug": "rut", "name": "룻기", "name_en": "Ruth", "testament": "OT",
    "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 85,
    "ko_verses": 85, "he_verses": 85, "path": "data/books/rut.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_1SA_ENTRY = {
    "code": "1SA", "slug": "1sa", "name": "사무엘상", "name_en": "1 Samuel", "testament": "OT",
    "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 809,
    "ko_verses": 809, "he_verses": 809, "path": "data/books/1sa.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}

EXPECTED_2SA_ENTRY = {
    "code": "2SA", "slug": "2sa", "name": "사무엘하", "name_en": "2 Samuel", "testament": "OT",
    "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 695,
    "ko_verses": 695, "he_verses": 695, "path": "data/books/2sa.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}

EXPECTED_1KI_ENTRY = {
    "code": "1KI", "slug": "1ki", "name": "열왕기상", "name_en": "1 Kings", "testament": "OT",
    "chapters": 22, "total_chapters": 22, "is_partial": False, "verse_slots": 816,
    "ko_verses": 816, "he_verses": 816, "path": "data/books/1ki.json",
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
    """Reading text only (qere at the ketiv slot), same rules as build_2ki_data.py.

    An empty qere reading (2 Kings 5:18: ketiv נא) leaves the ketiv word in the
    reading text as written (same rule as build_2ki_data.py).
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            wtxt = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
            )
            wtxt = wtxt.strip().replace("/", "")
            if el.attrib.get("type") == "x-ketiv":
                pending_ketivs.append(wtxt)
                continue
            append_word(out, wtxt, after_maqqef)
            after_maqqef = False
        elif tag == "seg":
            if el.attrib.get("subType") == "x-ketiv":
                continue  # a maqqef between ketiv words belongs to the ketiv, not the reading text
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
                qt = "".join(rdg.itertext()).strip().replace("/", "")
                if not qt:
                    # Empty qere reading (5:18: ketiv נא) — the ketiv stays.
                    if pending_ketivs:
                        append_word(out, " ".join(pending_ketivs), after_maqqef)
                        after_maqqef = False
                        pending_ketivs = []
                    continue
                if pending_ketivs:
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
    if pending_ketivs:
        raise SystemExit(f"ketiv without qere ({pending_ketivs}) in {v_el.attrib.get('osisID', '?')}")
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/2ki.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/2Kgs.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in 1 Kings
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in 1 Kings
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 39 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 27 NT)", len(entries) == 39, str(len(entries)))
    sa_entries = [b for b in entries if b.get("code") == "2KI" or b.get("slug") == "2ki"]
    check("index has exactly one 2KI entry", len(sa_entries) == 1, str(len(sa_entries)))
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
        check("DEU stays the fifth entry (after NUM, before JOS/1SA/2SA/NT)",
              len(entries) > 4 and entries[4] == EXPECTED_DEU_ENTRY,
              str(entries[4] if len(entries) > 4 else None))
        check("JOS stays the sixth entry (after DEU, before 1SA/2SA/NT)",
              len(entries) > 5 and entries[5] == EXPECTED_JOS_ENTRY,
              str(entries[5] if len(entries) > 5 else None))
        check("JDG is the seventh entry (after JOS, before RUT/1SA/2SA/NT)", len(entries) > 6 and entries[6].get("slug") == "jdg",
              str(entries[6].get("slug") if len(entries) > 6 else None))
        check("RUT is the eighth entry (after JDG, before 1SA/2SA/NT) and unchanged", len(entries) > 7 and entries[7] == EXPECTED_RUT_ENTRY,
              str(entries[7] if len(entries) > 7 else None))
        check("1SA is the ninth entry (after RUT, before 2SA/1KI/NT) and unchanged", len(entries) > 8 and entries[8] == EXPECTED_1SA_ENTRY,
              str(entries[8] if len(entries) > 8 else None))
        check("2SA is the tenth entry (after 1SA, before 1KI/NT) and unchanged", len(entries) > 9 and entries[9] == EXPECTED_2SA_ENTRY,
              str(entries[9] if len(entries) > 9 else None))
        check("1KI is the eleventh entry (after 2SA, before 2KI/NT) and unchanged", len(entries) > 10 and entries[10] == EXPECTED_1KI_ENTRY,
              str(entries[10] if len(entries) > 10 else None))
        check("2KI is the twelfth entry (after 1KI, before NT)", len(entries) > 11 and entries[11].get("slug") == "2ki",
              str(entries[11].get("slug") if len(entries) > 11 else None))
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
    if sa_entries:
        entry = sa_entries[0]
        check("index 2KI path", entry.get("path") == "data/books/2ki.json")
        check("index 2KI slug", entry.get("slug") == "2ki")
        check("index 2KI name", entry.get("name") == "열왕기하")
        check("index 2KI name_en", entry.get("name_en") == "2 Kings")
        check("index 2KI testament OT", entry.get("testament") == "OT")
        check("index 2KI chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 2KI total_chapters == 22", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 2KI is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 2KI editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 2KI he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 2KI verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 2KI ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 2KI he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 2KI", data["book"]["code"] == "2KI")
    check("book slug 2ki", data["book"]["slug"] == "2ki")
    check("book name 열왕기하", data["book"]["name"] == "열왕기하")
    check("book name_en 2 Kings", data["book"].get("name_en") == "2 Kings")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 25", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20 partial · 25 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20, false for 25)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='2KI'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 2Kgs.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_2KI_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="2Kgs"]', OSIS_NS)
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
            elif ref in EXPECTED_QERE_ONLY:
                q_word = EXPECTED_QERE_ONLY[ref]
                if "ketiv" in x or "qere" in x or "he_note" in x:
                    notes.append(f"unexpected ketiv/qere/he_note fields at qere-only {ref}")
                if q_word not in he:
                    notes.append(f"he does not carry qere-only reading at {ref}")
            elif ref in EXPECTED_KETIV_ONLY:
                k_word = EXPECTED_KETIV_ONLY[ref]
                if x.get("ketiv") != k_word or "qere" in x:
                    notes.append(f"ketiv-only fields mismatch at {ref} (expected ketiv {k_word}, no qere)")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", "") or "표기 없음" not in x.get("he_note", ""):
                    notes.append(f"ketiv-only he_note missing at {ref}")
                if k_word not in he:
                    notes.append(f"he does not carry the ketiv-only word at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            # verse-number difference note (KRV ref vs WLC ref)
            if expected_ref_str is not None:
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
            elif "he_note" in x and expected_q is None and ref not in EXPECTED_QERE_ONLY and ref not in EXPECTED_KETIV_ONLY:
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
    check("verse-number difference verses (he_ref + he_note) match expected (1..10: 0 — aligned 1:1)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("no verse-number differences in chapters 1..10 (aligned 1:1 with WLC)",
          he_ref_found == [],
          str(he_ref_found[:5]))
    check("all loaded chapters are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]),
          str(he_ref_found[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (2 Kings: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 2 Kings has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 2 Kings 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 2 Kings 1..10)",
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
        check("sqlite 2KI rows == 719", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 2Kgs.xml (reading text, qere at the ketiv slot)", he_mismatch == 0, str(he_mismatch))
        check("2Kgs.xml WLC verses == 719", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 2Kgs 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 2 Kings 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 2 Kings 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 2 Kings 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_2ki = json.dumps(data, ensure_ascii=False)
    check("2ki.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_2ki and '\"badge\":\"번역본\"' not in raw_2ki)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_2KI_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("2ki.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 17), (1, 18),
        (2, 1), (2, 16), (2, 25),
        (3, 1), (3, 24), (3, 27),
        (4, 1), (4, 2), (4, 7), (4, 16), (4, 23), (4, 34), (4, 44),
        (5, 1), (5, 9), (5, 12), (5, 18), (5, 25), (5, 27),
        (6, 1), (6, 10), (6, 25), (6, 33),
        (7, 1), (7, 12), (7, 20),
        (8, 1), (8, 10), (8, 17), (8, 29),
        (9, 1), (9, 15), (9, 25), (9, 33), (9, 37),
        (10, 1), (10, 27), (10, 36),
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
        if isinstance(x.get("ko"), str) and ("....." in x["ko"] or "…" in x["ko"] or "‥" in x["ko"])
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
    check("bracketed verses in loaded 2 Kings chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded 2 Kings chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (4:34, 6:5, 6:15)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded 2 Kings chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 2 Kings chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        x11 = vmap.get((1, 1), {})
        check("1:1 Korean text (opening verse — 아합이 죽은 후에 모압이 이스라엘을 배반하였더라)",
              x11.get("ko") == '아합이 죽은 후에 모압이 이스라엘을 배반하였더라',
              str(x11.get("ko")))
        check("1:1 WLC Hebrew text (וַיִּפְשַׁ֤ע מוֹאָב֙ … אַחֲרֵ֖י מ֥וֹת אַחְאָֽב׃)",
              x11.get("he") == 'וַיִּפְשַׁ֤ע מוֹאָב֙ בְּיִשְׂרָאֵ֔ל אַחֲרֵ֖י מ֥וֹת אַחְאָֽב׃',
              str(x11.get("he")))
        check("1:18 Korean text (last verse of chapter 1 — 아하시야의 남은 사적은 …)",
              vmap.get((1, 18), {}).get("ko") == '아하시야의 남은 사적은 모두 이스라엘 왕 역대지략에 기록되지 아니하였느냐',
              str(vmap.get((1, 18), {}).get("ko"))[-50:])
        for ref, ket, qer in [
            ((2, 16), 'הגיאות', 'הַגֵּאָי֑וֹת'),
            ((3, 24), 'ויבו', 'וַיַּכּוּ'),
            ((4, 2), 'לכי', 'לָ֖ךְ'),
            ((4, 3), 'שכנכי', 'שְׁכֵנָ֑יִךְ'),
            ((4, 5), 'מיצקת', 'מוֹצָֽקֶת'),
            ((4, 7), 'נשיכי בניכי', 'נִשְׁיֵ֑ךְ וּבָנַ֔יִךְ'),
            ((4, 16), 'אתי', 'אַ֖תְּ'),
            ((4, 23), 'אתי הלכתי', 'אַ֣תְּ הֹלֶ֤כֶת'),
            ((4, 34), 'כפו', 'כַּפָּ֔יו'),
            ((5, 9), 'בסוסו', 'בְּסוּסָ֣יו'),
            ((5, 12), 'אבנה', 'אֲמָנָ֨ה'),
            ((5, 25), 'מאן', 'מֵאַ֖יִן'),
            ((6, 10), 'והזהירה', 'וְהִזְהִיר֖וֹ'),
            ((6, 25), 'חרי יונים', 'דִּבְיוֹנִ֖ים'),
            ((7, 12), 'בהשדה', 'בַשָּׂדֶה֙'),
            ((7, 13), 'ההמון', 'הֲמ֤וֹן'),
            ((7, 15), 'בהחפזם', 'בְּחָפְזָ֑ם'),
            ((8, 1), 'אתי', 'אַ֣תְּ'),
            ((8, 10), 'לא', 'ל֖וֹ'),
            ((8, 17), 'שנה', 'שָׁנִ֔ים'),
            ((9, 15), 'לגיד', 'לְהַגִּ֥יד'),
            ((9, 25), 'שלשה', 'שָֽׁלִשׁ֔וֹ'),
            ((9, 33), 'שמטהו', 'שִׁמְט֖וּהָ'),
            ((9, 37), 'והית', 'וְֽהָיְתָ֞ה'),
            ((10, 27), 'למחראות', 'לְמֽוֹצָא֖וֹת'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries the qere reading ({qer})",
                  all(w in x.get("he", "") for w in qer.split(" ")), x.get("he", ""))
        x518 = vmap.get((5, 18), {})
        check("5:18 ketiv-only (empty qere): ketiv נא kept, no qere field, he carries נא, he_note explains",
              x518.get("ketiv") == "נא" and "qere" not in x518
              and "נא" in x518.get("he", "")
              and isinstance(x518.get("he_note"), str)
              and "케티브" in x518.get("he_note", "") and "표기 없음" in x518.get("he_note", ""),
              str(x518)[:260])
        check("chapters 1..10 have 18, 25, 27, 44, 27, 33, 20, 29, 37, 36 verse slots (296; KRV 296; WLC 296)",
              [c["verse_count"] for c in data["chapters"][:10]] == [18, 25, 27, 44, 27, 33, 20, 29, 37, 36]
              and [c["ko_count"] for c in data["chapters"][:10]] == [18, 25, 27, 44, 27, 33, 20, 29, 37, 36]
              and [c["he_count"] for c in data["chapters"][:10]] == [18, 25, 27, 44, 27, 33, 20, 29, 37, 36]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 296
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 296
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10: 25 ketiv/qere verses (27 pairs) + 1 ketiv-only verse (5:18) = 26 verses",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == sorted(list(EXPECTED_QERE) + list(EXPECTED_KETIV_ONLY))
              and sum(len(x["qere"].split()) for r, x in vmap.items() if 1 <= r[0] <= 10 and x.get("qere")) == 27,
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 296/296 verses end with sof pasuq · paseq 27 verses · maqqef 271 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 296
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 27
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 271,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("4:34 Korean text keeps comma (자기 입을 그 입에, 자기 눈을 그 눈에, …)",
              vmap.get((4, 34), {}).get("ko") == '아이의 위에 올라 엎드려 자기 입을 그 입에, 자기 눈을 그 눈에, 자기 손을 그 손에 대고 그 몸에 엎드리니 아이의 살이 차차 따뜻하더라',
              str(vmap.get((4, 34), {}).get("ko")))
        check("6:5 Korean text keeps comma (… 외쳐 가로되 아아, 내 주여 …)",
              vmap.get((6, 5), {}).get("ko") == '한 사람이 나무를 벨 때에 도끼가 자루에서 빠져 물에 떨어진지라 이에 외쳐 가로되 아아, 내 주여 이는 빌어온 것이니이다',
              str(vmap.get((6, 5), {}).get("ko")))
        check("6:15 Korean text keeps comma (… 고하되 아아, 내 주여 …)",
              vmap.get((6, 15), {}).get("ko") == '하나님의 사람의 수종드는 자가 일찌기 일어나서 나가보니 군사와 말과 병거가 성을 에워쌌는지라 그 사환이 엘리사에게 고하되 아아, 내 주여 우리가 어찌하리이까',
              str(vmap.get((6, 15), {}).get("ko")))
        check("10:36 Korean text (last verse of chapter 10 — 예후가 사마리아에서 … 이십 팔년이더라)",
              vmap.get((10, 36), {}).get("ko") == '예후가 사마리아에서 이스라엘을 다스린 햇수는 이십 팔년이더라',
              str(vmap.get((10, 36), {}).get("ko"))[-50:])
        check("10:36 WLC Hebrew text (last verse of batch 1 — … בְּשֹׁמְרֽוֹן׃)",
              vmap.get((10, 36), {}).get("he") == 'וְהַיָּמִ֗ים אֲשֶׁ֨ר מָלַ֤ךְ יֵהוּא֙ עַל־יִשְׂרָאֵ֔ל עֶשְׂרִ֥ים וּשְׁמֹנֶֽה־שָׁנָ֖ה בְּשֹׁמְרֽוֹן׃',
              str(vmap.get((10, 36), {}).get("he"))[-60:])
        check("batch 1 chapters 1..10 intact: 296 slots, 296 KRV, 296 WLC, no omission, total_chapters 25",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 296
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 296
              and sum(c["he_count"] for c in data["chapters"][:10]) == 296
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 25
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["counts"]["ko_omitted"] == [],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..10: 25 verses / 27 pairs)",
          qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    ketiv_only_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x)
    expected_ketiv_only_refs = sorted(ref for ref in EXPECTED_KETIV_ONLY if ref[0] <= loaded_n)
    check("ketiv-only (empty qere) verses in loaded chapters match expected (1..10: 5:18 נא)",
          ketiv_only_in_data == expected_ketiv_only_refs,
          f"{ketiv_only_in_data} vs {expected_ketiv_only_refs}")
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters: none in 2 Kings 1..10",
          qere_only_refs == [], str(qere_only_refs))

    check("ko_omitted verses in loaded 2 Kings chapters match expected (none)",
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
