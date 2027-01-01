#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Deuteronomy sequential data (data/books/deu.json).

Works for batch 1 (chapters 1..10), batch 2 (chapters 1..20), batch 3 (chapters 1..30) or batch 4 (chapters 1..34, complete).

Checks (exit non-zero on any failure):
  1. index.json DEU entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 34, is_partial) + deu.json structure,
     chapters 1..N, contiguous verse numbers; GEN first, EXO second, LEV third,
     NUM fourth, DEU fifth (after NUM, before the New Testament) and the 27 NT
     entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Deuteronomy 1..10: 6:19; 11..20 adds 15:5;
     21..30 adds 30:10).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — except WLC 4.20 Deut 9:20 and
     25:9 (no sof pasuq in the source, kept verbatim).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     개역한글(1961) prints 6:19 as "(18절에 포함되어 있음)", 15:5 as
     "(4절에 포함되어 있음)" and 30:10 as "(9절에 포함되어 있음)"; the pinned
     sqlite has no text row for any of them: those slots have ko null,
     ko_omitted true and he = WLC 6:19 / 15:5 / 30:10.
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Deut.xml (openscriptures/morphhb, when --wlc is given) — versification-aware:
     chapters 1..11, 14, 15:1..4, 15:6..23, 16..21, 24..28 and 30 are aligned 1:1;
     chapters 12..13 carry the WLC chapter boundary inside 개역한글 chapter 12
     (개역한글 12:32 = WLC 13:1 and 13:1..18 = WLC 13:2..19 — 19 `he_ref`),
     chapters 22..23 inside chapter 22 (개역한글 22:30 = WLC 23:1 and 23:1..25 =
     WLC 23:2..26 — 26 `he_ref`), and chapters 28..29 around chapter 29
     (개역한글 29:1 = WLC 28:69 and 29:2..29 = WLC 29:1..28 — 29 `he_ref`).
     55 `he_ref` verses in chapters 21..30 (74 through chapter 30). Every WLC
     verse 1..N is used once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Deuteronomy 1..10: 316 WLC verses / 315 KRV
     rows; 11..20: 239 WLC verses / 238 KRV rows · 239 slots; 21..30: 281 WLC
     verses / 280 KRV rows · 281 slots; 31..34: 123 WLC verses / 123 KRV rows ·
     123 slots; through chapter 20: 555 slots / 553 KRV rows / 555 WLC verses;
     through chapter 30: 836 slots / 833 KRV rows / 836 WLC verses; whole book:
     959 slots / 956 KRV rows / 959 WLC verses, chapters 34/34, is_partial false).
  8. The parentheses in 2:10, 2:12, 2:20, 2:23, 3:9, 3:11, 3:13, 3:14, 10:6,
     10:9 and 29:16~17 (paired across verses: 2:10~12, 2:20~23, 3:13~14,
     10:6~9, 29:16~17; single verse 3:9, 3:11) and the commas printed in 1:33,
     3:25, 4:16, 4:17, 4:18, 5:22, 7:8 (1..10), 11:14, 11:19, 15:10, 17:11,
     19:4, 19:21 (11..20) and 23:19, 25:16, 28:49, 29:16 (21..30) and 32:8,
     32:10, 32:13, 32:17, 32:25, 32:38, 33:10, 33:16, 33:19 (31..34) are kept
     verbatim; Deuteronomy has no square brackets, 낫표 or ellipsis.
  9. Ketiv/qere: 2:33 (ketiv בנו, qere בָּנָ֖יו), 5:10 (ketiv מצותו, qere
     מִצְוֺתָֽי), 7:9 (ketiv מצותו, qere מִצְוֺתָ֖יו), 8:2 (ketiv מצותו, qere
     מִצְוֺתָ֖יו) and 13:15 (slot 13:15 = WLC 13:16; ketiv ההוא, qere הַהִ֖יא,
     he_ref 13:16) — five in chapters 1..20; chapters 21..30 add 15: 21:7,
     22:15 (two pairs), 22:16, 22:20, 22:21, 22:23, 22:24, 22:25, 22:26 (two
     pairs), 22:27, 22:28, 22:29, 28:27, 28:30 and 29:23 (= WLC 29:22, with
     he_ref 29:22) — 20 through chapter 30; chapters 31..34 add 3: 32:13 (ketiv
     במותי, qere בָּ֣מֳתֵי), 33:2 (ketiv אשדת, qere אֵ֥שׁ דָּ֖ת — two words)
     and 33:9 (ketiv בנו, qere בָּנָ֖יו) — 23 through chapter 34; `he` carries
     the qere reading and the verse keeps ketiv, qere and he_note fields.
 10. Versification: chapters 1..10 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the four ketiv/qere verses).
     Chapters 11..20: 19 he_ref verses — 개역한글 12:32 = WLC 13:1 and
     개역한글 13:1..18 = WLC 13:2..19. Chapters 21..30: 55 he_ref verses —
     개역한글 22:30 = WLC 23:1, 개역한글 23:1..25 = WLC 23:2..26, 개역한글 29:1
     = WLC 28:69 and 개역한글 29:2..29 = WLC 29:1..28 — each with he_note.
     Chapters 31..34: 1:1 (no he_ref) — 74 he_ref verses through chapter 34.
     All other verses are 1:1.
 11. Special marks (WLC 4.20 Deuteronomy 1..34):
     - no reversed nun (U+05C6 ׆) anywhere in Deuteronomy;
     - puncta extraordinaria (U+05C4) only at WLC 29:28 = 개역한글 slot 29:29
       (on לָ֤ׄנׄוּׄ and וּׄלְׄבָׄנֵׄ֨יׄנׄוּׄ֙) — kept verbatim; none in 1..28 or 30..34;
     - large letters: 6:4 has two inline large letters (ע in שְׁמַ֖ע and ד in
       אֶחָֽד) — kept verbatim inside the words; chapters 11..34 have none;
     - paseq / maqqef presence by chapter as pinned from the source (31..34:
       paseq 7, 1, 0, 0 · maqqef 27, 32, 18, 11);
     - no-sof-pasuq exceptions: 9:20 and 25:9 (kept verbatim without sof pasuq);
       all 123 verses of chapters 31..34 end with sof pasuq.

Usage:
  python3 scripts/verify_deu_data.py \\
      --data data/books/deu.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml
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
EXPECTED_WLC_DEU_SHA256 = "04f8087442a1e67a631cd70f2ac4e42fe0a780ae132edb165a3a29f3f290358f"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = [(6, 19), (15, 5), (30, 10)]
EXPECTED_WLC_VERSES = 959
EXPECTED_KRV_VERSES = 956
TOTAL_CHAPTERS = 34
BATCH_CHAPTERS = 34
BATCH_BOUNDARIES = (10, 20, 30, 34)
# WLC Deut.xml chapter verse counts for all 34 chapters (959 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22,
    32, 31, 19, 29, 23, 22, 20, 22, 21, 20,
    23, 29, 26, 22, 19, 19, 26, 69, 28, 20,
    30, 52, 29, 12,
]
# KRV 1961 chapter verse counts (pinned sqlite has 956 rows; 6:19, 15:5 and
# 30:10 are omitted). Later chapters carry their own differences.
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 24, 26, 20, 29, 22,
    32, 32, 18, 29, 22, 22, 20, 22, 21, 20,
    23, 30, 25, 22, 19, 19, 26, 68, 29, 19,
    30, 52, 29, 12,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
# Slots follow the 개역한글 1961 verse numbers; in chapters 12~13 the WLC chapter
# boundary falls inside 개역한글 chapter 12 (개역한글 12:32 = WLC 13:1):
# 12: 32 slots (WLC 31) · 13: 18 slots (WLC 19). Chapters 1..20 are pinned in
# this batch; 21..34 stay unused until later batches pin 22~23·28~30.
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22,
    32, 32, 18, 29, 23, 22, 20, 22, 21, 20,
    23, 30, 25, 22, 19, 19, 26, 68, 29, 20,
    30, 52, 29, 12,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(9, 20), (25, 9)]

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..11, 14, 15:1..4, 15:6..23, 16..21, 24..28 and 30 are aligned 1:1.
    Chapters 12..13: 개역한글 12:32 = WLC 13:1, 개역한글 13:1..18 = WLC 13:2..19.
    Chapters 22..23: 개역한글 22:30 = WLC 23:1, 개역한글 23:1..25 = WLC 23:2..26.
    Chapters 28..29: 개역한글 29:1 = WLC 28:69, 개역한글 29:2..29 = WLC 29:1..28.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 12 and v == 32:
        return ((13, 1),)          # 개역한글 12:32 = WLC 13:1
    if ch == 13:
        return ((13, v + 1),)      # 개역한글 13:1..18 = WLC 13:2..19
    if ch == 22 and v == 30:
        return ((23, 1),)          # 개역한글 22:30 = WLC 23:1
    if ch == 23:
        return ((23, v + 1),)      # 개역한글 23:1..25 = WLC 23:2..26
    if ch == 29 and v == 1:
        return ((28, 69),)         # 개역한글 29:1 = WLC 28:69
    if ch == 29:
        return ((29, v - 1),)      # 개역한글 29:2..29 = WLC 29:1..28
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences in chapters 1..34: 19 in 12~13 (12:32, 13:1..18),
# 26 in 22~23 (22:30, 23:1..25) and 29 in 29 (29:1 = WLC 28:69, 29:2..29 = WLC
# 29:1..28) — 74 through chapter 34. Chapters 1..10 and 31..34: none.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Deuteronomy 1..34 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 13:15 = WLC 13:16 (he_ref "13:16");
# 29:23 = WLC 29:22 (he_ref "29:22"). 23 verses through chapter 34 (15 in 21..30,
# 3 in 31..34: 32:13 במותי/בָּ֣מֳתֵי · 33:2 אשדת/אֵ֥שׁ דָּ֖ת · 33:9 בנו/בָּנָ֖יו).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 33): [("בנו", "בָּנָ֖יו")],
    (5, 10): [("מצותו", "מִצְוֺתָֽי")],
    (7, 9): [("מצותו", "מִצְוֺתָ֖יו")],
    (8, 2): [("מצותו", "מִצְוֺתָ֖יו")],
    (13, 15): [("ההוא", "הַהִ֖יא")],
    (21, 7): [("שפכה", "שָֽׁפְכוּ֙")],
    (22, 15): [("הנער", "הַֽנַּעֲרָ֖ה"), ("הנער", "הַֽנַּעֲרָ֛ה")],
    (22, 16): [("הנער", "הַֽנַּעַרָ֖ה")],
    (22, 20): [("לנער", "לַֽנַּעֲרָֽה")],
    (22, 21): [("הנער", "הַֽנַּעֲרָ֜ה")],
    (22, 23): [("נער", "נַעֲרָ֣ה")],
    (22, 24): [("הנער", "הַֽנַּעֲרָ֗ה")],
    (22, 25): [("הנער", "הַֽנַּעֲרָה֙")],
    (22, 26): [("ולנער", "וְלַֽנַּעֲרָה֙"), ("לנער", "לַֽנַּעֲרָ֖ה")],
    (22, 27): [("הנער", "הַֽנַּעֲרָה֙")],
    (22, 28): [("נער", "נַעֲרָ֤ה")],
    (22, 29): [("הנער", "הַֽנַּעֲרָ֖ה")],
    (28, 27): [("ובעפלים", "וּבַטְּחֹרִ֔ים")],
    (28, 30): [("ישגלנה", "יִשְׁכָּבֶ֔נָּה")],
    (29, 23): [("וצביים", "וּצְבוֹיִ֔ם")],
    (32, 13): [("במותי", "בָּ֣מֳתֵי")],
    (33, 2): [("אשדת", "אֵ֥שׁ דָּ֖ת")],
    (33, 9): [("בנו", "בָּנָ֖יו")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [
    (2, 10), (2, 12), (2, 20), (2, 23), (3, 9), (3, 11), (3, 13), (3, 14), (10, 6), (10, 9),
    (29, 16), (29, 17),
]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 33), (3, 25), (4, 16), (4, 17), (4, 18), (5, 22), (7, 8),
    (11, 14), (11, 19), (15, 10), (17, 11), (19, 4), (19, 21),
    (23, 19), (25, 16), (28, 49), (29, 16),
    (32, 8), (32, 10), (32, 13), (32, 17), (32, 25), (32, 38),
    (33, 10), (33, 16), (33, 19),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Deut.xml, 1..34).
EXPECTED_PASEQ_BY_CHAPTER = [
    4, 2, 3, 4, 5, 3, 4, 1, 4, 0,
    2, 1, 2, 2, 1, 2, 3, 1, 1, 0,
    0, 3, 1, 0, 1, 2, 2, 7, 1, 1,
    7, 1, 0, 0,
]
EXPECTED_MAQQEF_BY_CHAPTER = [
    37, 31, 26, 39, 23, 19, 24, 18, 26, 19,
    29, 29, 17, 25, 22, 16, 20, 19, 15, 20,
    23, 26, 23, 18, 18, 16, 25, 52, 22, 20,
    27, 32, 18, 11,
]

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
    """Reading text only (qere at the ketiv slot), same rules as build_deu_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            # include inline <seg> text/tail inside a word (e.g. Deut 6:4 large letters)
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
    ap.add_argument("--data", default="data/books/deu.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Deut.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = [(29, 29)] if loaded_n >= 30 else []  # WLC 29:28 = slot 29:29
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Deuteronomy
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    deu_entries = [b for b in entries if b.get("code") == "DEU" or b.get("slug") == "deu"]
    check("index has exactly one DEU entry", len(deu_entries) == 1, str(len(deu_entries)))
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
        check("DEU is the fifth entry (after NUM, before JOS/NT)", len(entries) > 4 and entries[4].get("slug") == "deu",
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
    if deu_entries:
        entry = deu_entries[0]
        check("index DEU path", entry.get("path") == "data/books/deu.json")
        check("index DEU slug", entry.get("slug") == "deu")
        check("index DEU name", entry.get("name") == "신명기")
        check("index DEU name_en", entry.get("name_en") == "Deuteronomy")
        check("index DEU testament OT", entry.get("testament") == "OT")
        check("index DEU chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index DEU total_chapters == 34", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index DEU is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index DEU editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index DEU he_is_translation = false", entry.get("he_is_translation") is False)
        check("index DEU verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index DEU ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index DEU he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code DEU", data["book"]["code"] == "DEU")
    check("book slug deu", data["book"]["slug"] == "deu")
    check("book name 신명기", data["book"]["name"] == "신명기")
    check("book name_en Deuteronomy", data["book"].get("name_en") == "Deuteronomy")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 34", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10/20/30 partial · 34 complete)",
          loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10/20/30, false for 34)",
          loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='DEU'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Deut.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_DEU_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Deut"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected (12:32 + 13:1..18; +22:30 + 23:1..25 + 29:1..29 through chapter 34)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("chapters 1..10 are aligned 1:1 with WLC (no he_ref in 1..10)",
          not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] <= 10][:5]))
    check("verse-number differences only in chapters 12, 13, 22, 23, 29",
          not any(c not in (12, 13, 22, 23, 29) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (12, 13, 22, 23, 29)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (6:19; +15:5 through chapter 20; +30:10 through chapter 34)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq except WLC 4.20 Deut 9:20 and 25:9 (source has none)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present (9:20 in 1..10; +25:9 through chapter 34)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("no reversed nun (U+05C6) anywhere in Deuteronomy 1..34", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 1..28 and 30..34; WLC 29:28 = slot 29:29 through chapter 34)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite DEU rows == 956", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Deut.xml (reading text, versification-aware)", he_mismatch == 0, str(he_mismatch))
        check("Deut.xml WLC verses == 959", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check("every slot maps to distinct WLC verse(s) (1..loaded; 12:32→13:1 · 13:1..18→13:2..19 · 22:30→23:1 · 23:1..25→23:2..26 · 29:1→28:69 · 29:2..29→29:1..28)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Deut 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Deuteronomy 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Deuteronomy 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Deuteronomy 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_deu = json.dumps(data, ensure_ascii=False)
    check("deu.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_deu and '\"badge\":\"번역본\"' not in raw_deu)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_DEU_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("deu.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 46), (2, 1), (2, 10), (2, 12), (2, 20), (2, 23), (2, 33), (2, 37),
        (3, 9), (3, 11), (3, 13), (3, 14), (3, 29), (4, 1), (4, 2), (4, 16), (4, 17), (4, 18), (4, 49),
        (5, 6), (5, 10), (5, 22), (5, 33), (6, 4), (6, 18), (6, 19), (6, 20), (6, 25),
        (7, 8), (7, 9), (7, 26), (8, 2), (8, 20), (9, 1), (9, 20), (9, 29), (10, 6), (10, 9), (10, 22),
        (11, 1), (11, 14), (11, 19), (11, 25), (11, 32),
        (12, 1), (12, 15), (12, 31), (12, 32), (13, 1), (13, 15), (13, 18),
        (14, 1), (14, 29), (15, 1), (15, 4), (15, 5), (15, 6), (15, 10), (15, 23),
        (16, 1), (16, 16), (16, 22), (17, 1), (17, 11), (17, 20), (18, 1), (18, 22),
        (19, 1), (19, 4), (19, 21), (20, 1), (20, 20),
        (21, 1), (21, 7), (21, 23),
        (22, 1), (22, 15), (22, 28), (22, 29), (22, 30),
        (23, 1), (23, 19), (23, 25),
        (24, 1), (24, 22), (25, 1), (25, 9), (25, 16), (25, 19),
        (26, 1), (26, 19), (27, 1), (27, 26),
        (28, 1), (28, 27), (28, 30), (28, 49), (28, 68),
        (29, 1), (29, 16), (29, 17), (29, 23), (29, 29),
        (30, 1), (30, 9), (30, 10), (30, 11), (30, 20),
        (31, 1), (31, 14), (31, 30),
        (32, 1), (32, 8), (32, 13), (32, 43), (32, 52),
        (33, 1), (33, 2), (33, 9), (33, 10), (33, 29),
        (34, 1), (34, 12),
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
    check("bracketed verses in loaded Deuteronomy chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (2:10·2:12·2:20·2:23·3:9·3:11·3:13·3:14·10:6·10:9; +29:16·29:17 through chapter 30)",
          paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:33·3:25·4:16·4:17·4:18·5:22·7:8·11:14·11:19·15:10·17:11·19:4·19:21; +23:19·25:16·28:49·29:16)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Deuteronomy chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Deuteronomy chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "이는 모세가 요단 저편 숩 맞은편의 아라바 광야 곧 바란과 도벨과 라반과 하세롯과 디사합 사이에서 이스라엘 무리에게 선포한 말씀이니라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (אֵ֣לֶּה הַדְּבָרִ֗ים ... וְדִ֥י זָהָֽב׃)",
              vmap.get((1, 1), {}).get("he") == "אֵ֣לֶּה הַדְּבָרִ֗ים אֲשֶׁ֨ר דִּבֶּ֤ר מֹשֶׁה֙ אֶל־כָּל־יִשְׂרָאֵ֔ל בְּעֵ֖בֶר הַיַּרְדֵּ֑ן בַּמִּדְבָּ֡ר בָּֽעֲרָבָה֩ מ֨וֹל ס֜וּף בֵּֽין־פָּארָ֧ן וּבֵֽין־תֹּ֛פֶל וְלָבָ֥ן וַחֲצֵרֹ֖ת וְדִ֥י זָהָֽב׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (호렙산에서 세일산을 지나 ...)",
              vmap.get((1, 2), {}).get("ko") == "호렙산에서 세일산을 지나 가데스 바네아에까지 열 하룻길이었더라",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:2 WLC Hebrew text (אַחַ֨ד עָשָׂ֥ר יוֹם֙ ... קָדֵ֥שׁ בַּרְנֵֽעַ׃)",
              vmap.get((1, 2), {}).get("he") == "אַחַ֨ד עָשָׂ֥ר יוֹם֙ מֵֽחֹרֵ֔ב דֶּ֖רֶךְ הַר־שֵׂעִ֑יר עַ֖ד קָדֵ֥שׁ בַּרְנֵֽעַ׃",
              str(vmap.get((1, 2), {}).get("he")))
        check("1:46 Korean text (last verse of chapter 1)",
              vmap.get((1, 46), {}).get("ko") == "너희가 가데스에 여러날 동안 거하였었나니 곧 너희가 그곳에 거하던 날 수대로니라",
              str(vmap.get((1, 46), {}).get("ko")))
        check("1:46 WLC Hebrew text (וַתֵּשְׁב֥וּ בְקָדֵ֖שׁ ... יְשַׁבְתֶּֽם׃)",
              vmap.get((1, 46), {}).get("he") == "וַתֵּשְׁב֥וּ בְקָדֵ֖שׁ יָמִ֣ים רַבִּ֑ים כַּיָּמִ֖ים אֲשֶׁ֥ר יְשַׁבְתֶּֽם׃",
              str(vmap.get((1, 46), {}).get("he")))
        check("chapters 1..10: he_note only at ketiv/qere verses (2:33, 5:10, 7:9, 8:2)",
              sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)
              == [(2, 33), (5, 10), (7, 9), (8, 2)],
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)))
    if loaded_n >= 2:
        check("2:1 Korean text (우리가 회정하여 여호와께서 내게 명하신대로 홍해 길로 ...)",
              vmap.get((2, 1), {}).get("ko") == "우리가 회정하여 여호와께서 내게 명하신대로 홍해 길로 광야에 들어가서 여러날 동안 세일산을 두루 행하더니",
              str(vmap.get((2, 1), {}).get("ko")))
        x233 = vmap.get((2, 33), {})
        check("2:33 ketiv/qere: ketiv בנו, qere בָּנָ֖יו kept",
              x233.get("ketiv") == "בנו" and x233.get("qere") == "בָּנָ֖יו", str(x233)[:200])
        check("2:33 he carries qere reading (בָּנָ֖יו) and not the ketiv",
              "בָּנָ֖יו" in x233.get("he", "") and "בנו" not in x233.get("he", ""), x233.get("he", ""))
        check("2:33 he_note lists ketiv and qere",
              "בנו" in x233.get("he_note", "") and "בָּנָ֖יו" in x233.get("he_note", ""),
              str(x233.get("he_note")))
        check("2:33 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x233 and "절 번호 차이" not in x233.get("he_note", ""), str(x233.get("he_ref")))
        check("2:10 Korean text opens the parenthesis pair (옛적에 엠 사람이 ...)",
              vmap.get((2, 10), {}).get("ko", "").startswith("(옛적에 엠 사람이 거기 거하여")
              and vmap.get((2, 10), {}).get("ko", "").endswith("키가 크므로"),
              str(vmap.get((2, 10), {}).get("ko"))[:60])
        check("2:12 Korean text closes the parenthesis pair (…일반이었느니라)",
              vmap.get((2, 12), {}).get("ko", "").endswith("일반이었느니라)"),
              str(vmap.get((2, 12), {}).get("ko"))[-30:])
        check("2:37 Korean text (last verse of chapter 2)",
              vmap.get((2, 37), {}).get("ko") == "오직 암몬 족속의 땅 얍복강 가와 산지에 있는 성읍들과 무릇 우리 하나님 여호와께서 우리의 가기를 금하신 곳은 네가 가까이 하지 못하였느니라",
              str(vmap.get((2, 37), {}).get("ko")))
    if loaded_n >= 3:
        check("3:9 Korean text keeps parentheses ((헤르몬산을 시돈 사람은 시룐이라 …))",
              vmap.get((3, 9), {}).get("ko") == "(헤르몬산을 시돈 사람은 시룐이라 칭하고 아모리 족속은 스닐이라 칭하였느니라)",
              str(vmap.get((3, 9), {}).get("ko")))
        check("3:9 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((3, 9), {}) and "he_note" not in vmap.get((3, 9), {}),
              str(vmap.get((3, 9), {}).get("he_ref")))
        check("3:11 Korean text keeps parentheses ((르바임 족속의 남은 자는 …))",
              vmap.get((3, 11), {}).get("ko", "").startswith("(르바임 족속의 남은 자는 바산 왕 옥뿐이었으며")
              and vmap.get((3, 11), {}).get("ko", "").endswith("광이 네 규빗이니라)"),
              str(vmap.get((3, 11), {}).get("ko"))[:60])
        check("3:13 Korean text opens the parenthesis pair (… (바산을 옛적에는 …)",
              "(바산을 옛적에는 르바임의 땅이라 칭하더니" in vmap.get((3, 13), {}).get("ko", ""),
              str(vmap.get((3, 13), {}).get("ko"))[-40:])
        check("3:14 Korean text closes the parenthesis pair (… 오늘까지 이르느니라)",
              vmap.get((3, 14), {}).get("ko", "").endswith("오늘까지 이르느니라)"),
              str(vmap.get((3, 14), {}).get("ko"))[-30:])
        check("3:29 Korean text (last verse of chapter 3)",
              vmap.get((3, 29), {}).get("ko") == "그때에 우리가 벧브올 맞은편 골짜기에 거하였었느니라",
              str(vmap.get((3, 29), {}).get("ko")))
    if loaded_n >= 4:
        check("4:1 Korean text (이스라엘아 이제 내가 너희에게 가르치는 규례와 법도를 듣고 준행하라 …)",
              vmap.get((4, 1), {}).get("ko", "").startswith("이스라엘아 이제 내가 너희에게 가르치는 규례와 법도를 듣고 준행하라"),
              str(vmap.get((4, 1), {}).get("ko"))[:60])
        check("4:2 Korean text (no parenthesis, verbatim)",
              vmap.get((4, 2), {}).get("ko") == "내가 너희에게 명하는 말을 너희는 가감하지 말고 내가 너희에게 명하는 너희 하나님 여호와의 명령을 지키라",
              str(vmap.get((4, 2), {}).get("ko")))
        check("4:2 WLC Hebrew text (לֹ֣א תֹסִ֗פוּ ... מְצַוֶּ֥ה אֶתְכֶֽם׃)",
              vmap.get((4, 2), {}).get("he") == "לֹ֣א תֹסִ֗פוּ עַל־הַדָּבָר֙ אֲשֶׁ֤ר אָנֹכִי֙ מְצַוֶּ֣ה אֶתְכֶ֔ם וְלֹ֥א תִגְרְע֖וּ מִמֶּ֑נּוּ לִשְׁמֹ֗ר אֶת־מִצְוֺת֙ יְהוָ֣ה אֱלֹֽהֵיכֶ֔ם אֲשֶׁ֥ר אָנֹכִ֖י מְצַוֶּ֥ה אֶתְכֶֽם׃",
              str(vmap.get((4, 2), {}).get("he")))
        check("4:16·4:17·4:18 Korean text keeps commas",
              "," in vmap.get((4, 16), {}).get("ko", "")
              and "," in vmap.get((4, 17), {}).get("ko", "")
              and "," in vmap.get((4, 18), {}).get("ko", ""),
              str(vmap.get((4, 18), {}).get("ko"))[-30:])
        check("4:49 Korean text (last verse of chapter 4)",
              vmap.get((4, 49), {}).get("ko") == "요단 이편 곧 그 동편 온 아라바니 비스가 산록 아래 아라바의 바다까지니라",
              str(vmap.get((4, 49), {}).get("ko")))
    if loaded_n >= 5:
        check("5:6 Korean text (나는 너를 애굽 땅에서 종 되었던 집에서 인도하여 낸 너희 하나님 여호와로라)",
              vmap.get((5, 6), {}).get("ko") == "나는 너를 애굽 땅에서 종 되었던 집에서 인도하여 낸 너희 하나님 여호와로라",
              str(vmap.get((5, 6), {}).get("ko")))
        check("5:6 WLC Hebrew text ignores the alternative Decalogue readings (אָֽנֹכִי֙ יְהוָ֣ה ... עֲבָדִֽים׃)",
              vmap.get((5, 6), {}).get("he") == "אָֽנֹכִי֙ יְהוָ֣ה אֱלֹהֶ֔יךָ אֲשֶׁ֧ר הוֹצֵאתִ֛יךָ מֵאֶ֥רֶץ מִצְרַ֖יִם מִבֵּ֥ית עֲבָדִֽים׃",
              str(vmap.get((5, 6), {}).get("he")))
        x510 = vmap.get((5, 10), {})
        check("5:10 ketiv/qere: ketiv מצותו, qere מִצְוֺתָֽי kept",
              x510.get("ketiv") == "מצותו" and x510.get("qere") == "מִצְוֺתָֽי", str(x510)[:200])
        check("5:10 he carries qere reading (מִצְוֺתָֽי) and not the ketiv",
              "מִצְוֺתָֽי" in x510.get("he", "") and "מצותו" not in x510.get("he", ""), x510.get("he", ""))
        check("5:10 he equals WLC reading text with no alternative-reading duplication",
              x510.get("he") == "וְעֹ֥שֶׂה חֶ֖סֶד לַֽאֲלָפִ֑ים לְאֹהֲבַ֖י וּלְשֹׁמְרֵ֥י מִצְוֺתָֽי׃",
              x510.get("he", ""))
        check("5:10 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x510 and "절 번호 차이" not in x510.get("he_note", ""), str(x510.get("he_ref")))
        check("5:22 Korean text keeps commas (불 가운데, 구름 가운데, 흑암 가운데서)",
              vmap.get((5, 22), {}).get("ko") == "여호와께서 이 모든 말씀을 산 위 불 가운데, 구름 가운데, 흑암 가운데서 큰 음성으로 너희 총회에 이르신 후에 더 말씀하지 아니하시고 그것을 두 돌판에 써서 내게 주셨느니라",
              str(vmap.get((5, 22), {}).get("ko")))
        check("5:33 Korean text (last verse of chapter 5)",
              vmap.get((5, 33), {}).get("ko") == "너희 하나님 여호와께서 너희에게 명하신 모든 도를 행하라 그리하면 너희가 삶을 얻고 복을 얻어서 너희의 얻은 땅에서 너희의 날이 장구하리라",
              str(vmap.get((5, 33), {}).get("ko")))
    if loaded_n >= 6:
        check("6:4 Korean text (이스라엘아 들으라 우리 하나님 여호와는 오직 하나인 여호와시니)",
              vmap.get((6, 4), {}).get("ko") == "이스라엘아 들으라 우리 하나님 여호와는 오직 하나인 여호와시니",
              str(vmap.get((6, 4), {}).get("ko")))
        check("6:4 WLC Hebrew text keeps both large letters inline (שְׁמַ֖ע ... אֶחָֽד׃)",
              vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃",
              str(vmap.get((6, 4), {}).get("he")))
        x619 = vmap.get((6, 19), {})
        check("6:19 is a ko_omitted slot (ko null, ko_omitted true, standard ko_note)",
              x619.get("ko") is None and x619.get("ko_omitted") is True and x619.get("ko_note") == KO_OMITTED_NOTE,
              str(x619)[:200])
        check("6:19 WLC Hebrew text (לַהֲדֹ֥ף ... יְהוָֽה׃) kept with sof pasuq",
              x619.get("he") == "לַהֲדֹ֥ף אֶת־כָּל־אֹיְבֶ֖יךָ מִפָּנֶ֑יךָ כַּאֲשֶׁ֖ר דִּבֶּ֥ר יְהוָֽה׃",
              str(x619.get("he")))
        check("6:19 aligned 1:1 (no he_ref, no he_note)",
              "he_ref" not in x619 and "he_note" not in x619, str(x619.get("he_ref")))
        check("chapter 6 has 25 WLC slots / 24 KRV verses (omitted_ko_verses [19])",
              data["chapters"][5]["verse_count"] == 25 and data["chapters"][5]["ko_count"] == 24
              and data["chapters"][5]["omitted_ko_verses"] == [19],
              str({k: data["chapters"][5][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
        check("6:20 Korean text follows the omitted slot (후일에 네 아들이 네게 묻기를 …)",
              vmap.get((6, 20), {}).get("ko", "").startswith("후일에 네 아들이 네게 묻기를"),
              str(vmap.get((6, 20), {}).get("ko"))[:40])
        check("6:25 Korean text (last verse of chapter 6)",
              vmap.get((6, 25), {}).get("ko") == "우리가 그 명하신대로 이 모든 명령을 우리 하나님 여호와 앞에서 삼가 지키면 그것이 곧 우리의 의로움이니라 할찌니라",
              str(vmap.get((6, 25), {}).get("ko")))
        check("6:25 WLC Hebrew text (וּצְדָקָ֖ה ... צִוָּֽנוּ׃)",
              vmap.get((6, 25), {}).get("he") == "וּצְדָקָ֖ה תִּֽהְיֶה־לָּ֑נוּ כִּֽי־נִשְׁמֹ֨ר לַעֲשׂ֜וֹת אֶת־כָּל־הַמִּצְוָ֣ה הַזֹּ֗את לִפְנֵ֛י יְהוָ֥ה אֱלֹהֵ֖ינוּ כַּאֲשֶׁ֥ר צִוָּֽנוּ׃",
              str(vmap.get((6, 25), {}).get("he")))
    if loaded_n >= 7:
        check("7:8 Korean text keeps comma (사랑하심을 인하여, 또는 …)",
              vmap.get((7, 8), {}).get("ko") == "여호와께서 다만 너희를 사랑하심을 인하여, 또는 너희 열조에게 하신 맹세를 지키려 하심을 인하여 자기의 권능의 손으로 너희를 인도하여 내시되 너희를 그 종 되었던 집에서 애굽 왕 바로의 손에서 속량하셨나니",
              str(vmap.get((7, 8), {}).get("ko"))[:80])
        x79 = vmap.get((7, 9), {})
        check("7:9 ketiv/qere: ketiv מצותו, qere מִצְוֺתָ֖יו kept",
              x79.get("ketiv") == "מצותו" and x79.get("qere") == "מִצְוֺתָ֖יו", str(x79)[:200])
        check("7:9 he carries qere reading (מִצְוֺתָ֖יו) and not the ketiv",
              "מִצְוֺתָ֖יו" in x79.get("he", "") and "מצותו" not in x79.get("he", ""), x79.get("he", ""))
        check("7:9 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x79 and "절 번호 차이" not in x79.get("he_note", ""), str(x79.get("he_ref")))
        check("7:26 Korean text (last verse of chapter 7)",
              vmap.get((7, 26), {}).get("ko") == "너는 가증한 것을 네 집에 들이지 말라 너도 그와 같이 진멸 당할 것이 될까 하노라 너는 그것을 극히 꺼리며 심히 미워하라 그것은 진멸 당할 것임이니라",
              str(vmap.get((7, 26), {}).get("ko")))
    if loaded_n >= 8:
        x82 = vmap.get((8, 2), {})
        check("8:2 ketiv/qere: ketiv מצותו, qere מִצְוֺתָ֖יו kept",
              x82.get("ketiv") == "מצותו" and x82.get("qere") == "מִצְוֺתָ֖יו", str(x82)[:200])
        check("8:2 he carries qere reading (מִצְוֺתָ֖יו) and not the ketiv",
              "מִצְוֺתָ֖יו" in x82.get("he", "") and "מצותו" not in x82.get("he", ""), x82.get("he", ""))
        check("8:2 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x82 and "절 번호 차이" not in x82.get("he_note", ""), str(x82.get("he_ref")))
        check("8:20 Korean text (last verse of chapter 8)",
              vmap.get((8, 20), {}).get("ko") == "여호와께서 너희의 앞에서 멸망시키신 민족들 같이 너희도 멸망하리니 이는 너희가 너희 하나님 여호와의 소리를 청종치 아니함이니라",
              str(vmap.get((8, 20), {}).get("ko")))
    if loaded_n >= 9:
        check("9:1 Korean text (이스라엘아 들으라 네가 오늘 요단을 건너 …)",
              vmap.get((9, 1), {}).get("ko", "").startswith("이스라엘아 들으라 네가 오늘 요단을 건너"),
              str(vmap.get((9, 1), {}).get("ko"))[:50])
        x920 = vmap.get((9, 20), {})
        check("9:20 Korean text exact (여호와께서 또 아론에게 진노하사 …)",
              x920.get("ko") == "여호와께서 또 아론에게 진노하사 그를 멸하려 하셨으므로 내가 그 때에도 아론을 위하여 기도하고",
              str(x920.get("ko")))
        check("9:20 WLC has no sof pasuq (kept verbatim: … בָּעֵ֥ת הַהִֽוא)",
              x920.get("he") == "וּֽבְאַהֲרֹ֗ן הִתְאַנַּ֧ף יְהוָ֛ה מְאֹ֖ד לְהַשְׁמִיד֑וֹ וָֽאֶתְפַּלֵּ֛ל גַּם־בְּעַ֥ד אַהֲרֹ֖ן בָּעֵ֥ת הַהִֽוא"
              and not x920.get("he", "").endswith("׃"),
              x920.get("he", ""))
        check("9:29 Korean text (last verse of chapter 9)",
              vmap.get((9, 29), {}).get("ko") == "그들은 주의 큰 능력과 펴신 팔로 인도하여 내신 주의 백성 곧 주의 기업이로소이다 하였었노라",
              str(vmap.get((9, 29), {}).get("ko"))[:50])
    if loaded_n >= 10:
        check("10:6 Korean text opens parenthesis pair ((이스라엘 자손이 브에롯 브네야아간에서 발행하여 …)",
              vmap.get((10, 6), {}).get("ko", "").startswith("(이스라엘 자손이 브에롯 브네야아간에서 발행하여"),
              str(vmap.get((10, 6), {}).get("ko"))[:50])
        check("10:9 Korean text closes parenthesis pair (… 여호와가 그의 기업이시니라)",
              vmap.get((10, 9), {}).get("ko", "").endswith("여호와가 그의 기업이시니라)"),
              str(vmap.get((10, 9), {}).get("ko"))[-30:])
        check("10:22 Korean text (last verse of chapter 10)",
              vmap.get((10, 22), {}).get("ko") == "애굽에 내려간 네 열조가 겨우 칠십인이었으나 이제는 네 하나님 여호와께서 너를 하늘의 별 같이 많게 하셨느니라",
              str(vmap.get((10, 22), {}).get("ko")))
        check("10:22 WLC Hebrew text (בְּשִׁבְעִ֣ים נֶ֔פֶשׁ ... לָרֹֽב׃)",
              vmap.get((10, 22), {}).get("he") == "בְּשִׁבְעִ֣ים נֶ֔פֶשׁ יָרְד֥וּ אֲבֹתֶ֖יךָ מִצְרָ֑יְמָהּ וְעַתָּ֗ה שָֽׂמְךָ֙ יְהוָ֣ה אֱלֹהֶ֔יךָ כְּכוֹכְבֵ֥י הַשָּׁמַ֖יִם לָרֹֽב׃",
              str(vmap.get((10, 22), {}).get("he")))
        check("chapters 1..10 have 46, 37, 29, 49, 33, 25, 26, 20, 29, 22 verse slots (316; KRV 315)",
              [c["verse_count"] for c in data["chapters"][:10]] == [46, 37, 29, 49, 33, 25, 26, 20, 29, 22]
              and [c["ko_count"] for c in data["chapters"][:10]] == [46, 37, 29, 49, 33, 24, 26, 20, 29, 22]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 316
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 315,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
              not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] <= 10][:5]))
        check("batch 1 state: at least 10 chapters, 316 slots, is_partial matches loaded chapters, total_chapters 34",
              loaded_n >= 10 and total_slots >= 316 and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 34,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        if wlc_src is not None:
            check("large letters: 6:4 only (2 inline x-large seg letters ע, ד) — parsed he keeps them",
                  vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃"
                  and large_letters == [(6, 4, "ע"), (6, 4, "ד")],
                  f"{vmap.get((6, 4), {}).get('he')} / {large_letters}")
        else:
            check("large letters: 6:4 he carries both large letters inline (שְׁמַ֖ע ... אֶחָֽד׃)",
                  vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃",
                  str(vmap.get((6, 4), {}).get("he")))

    if loaded_n >= 11:
        check("11:1 Korean text (그런즉 네 하나님 여호와를 사랑하여 …)",
              vmap.get((11, 1), {}).get("ko") == "그런즉 네 하나님 여호와를 사랑하여 그 직임과 법도와 규례와 명령을 항상 지키라",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:1 WLC Hebrew text (וְאָ֣הַבְתָּ֔ ... כָּל־הַיָּמִֽים׃)",
              vmap.get((11, 1), {}).get("he") == "וְאָ֣הַבְתָּ֔ אֵ֖ת יְהוָ֣ה אֱלֹהֶ֑יךָ וְשָׁמַרְתָּ֣ מִשְׁמַרְתּ֗וֹ וְחֻקֹּתָ֧יו וּמִשְׁפָּטָ֛יו וּמִצְוֺתָ֖יו כָּל־הַיָּמִֽים׃",
              str(vmap.get((11, 1), {}).get("he")))
        check("11:1 aligned 1:1 (no he_ref, no he_note)",
              "he_ref" not in vmap.get((11, 1), {}) and "he_note" not in vmap.get((11, 1), {}),
              str(vmap.get((11, 1), {}).get("he_ref")))
        check("11:14 Korean text keeps comma (이른비, 늦은비)",
              vmap.get((11, 14), {}).get("ko") == "여호와께서 너희 땅에 이른비, 늦은비를 적당한 때에 내리시리니 너희가 곡식과 포도주와 기름을 얻을 것이요",
              str(vmap.get((11, 14), {}).get("ko")))
        check("11:19 Korean text keeps commas (…앉았을 때에든지, …행할 때에든지, …누웠을 때에든지, …일어날 때에든지…)",
              vmap.get((11, 19), {}).get("ko") == "또 그것을 너희의 자녀에게 가르치며 집에 앉았을 때에든지, 길에 행할 때에든지, 누웠을 때에든지, 일어날 때에든지 이 말씀을 강론하고",
              str(vmap.get((11, 19), {}).get("ko")))
        check("11:32 Korean text (last verse of chapter 11)",
              vmap.get((11, 32), {}).get("ko") == "내가 오늘날 너희 앞에 베푸는 모든 규례와 법도를 너희는 지켜 행할찌니라",
              str(vmap.get((11, 32), {}).get("ko")))
        check("11:32 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((11, 32), {}))
        check("chapter 11 has 32 verses (KRV = WLC)",
              data["chapters"][10]["verse_count"] == 32 and data["chapters"][10]["ko_count"] == 32,
              str(data["chapters"][10]["verse_count"]))
    if loaded_n >= 12:
        check("12:1 Korean text (네 열조의 하나님 여호와께서 네게 주셔서 얻게 하신 땅에서 …)",
              vmap.get((12, 1), {}).get("ko") == "네 열조의 하나님 여호와께서 네게 주셔서 얻게 하신 땅에서 너희가 평생에 지켜 행할 규례와 법도는 이러하니라",
              str(vmap.get((12, 1), {}).get("ko"))[:60])
        x1232 = vmap.get((12, 32), {})
        check("12:32 Korean text (last verse of chapter 12)",
              x1232.get("ko") == "내가 너희에게 명하는 이 모든 말을 너희는 지켜 행하고 그것에 가감하지 말찌니라",
              str(x1232.get("ko")))
        check("12:32 he_ref = 13:1 and he_note explains the shift",
              x1232.get("he_ref") == "13:1"
              and "절 번호 차이" in x1232.get("he_note", "")
              and "개역한글 12:32" in x1232.get("he_note", "")
              and "WLC 13:1" in x1232.get("he_note", ""),
              str(x1232.get("he_note")))
        check("12:32 WLC Hebrew text = WLC 13:1 (אֵ֣ת כָּל־הַדָּבָ֗ר … מִמֶּֽנּוּ׃)",
              x1232.get("he") == "אֵ֣ת כָּל־הַדָּבָ֗ר אֲשֶׁ֤ר אָנֹכִי֙ מְצַוֶּ֣ה אֶתְכֶ֔ם אֹת֥וֹ תִשְׁמְר֖וּ לַעֲשׂ֑וֹת לֹא־תֹסֵ֣ף עָלָ֔יו וְלֹ֥א תִגְרַ֖ע מִמֶּֽנּוּ׃",
              str(x1232.get("he")))
        check("12:1..31 aligned 1:1 (no he_ref); 12:32 only he_ref in chapter 12",
              not any("he_ref" in vmap[(12, v)] for v in range(1, 32)) and x1232.get("he_ref") == "13:1",
              str([v for v in range(1, 32) if "he_ref" in vmap[(12, v)]][:5]))
        check("chapter 12 has 32 verses (KRV numbering; WLC chapter 12 has 31)",
              data["chapters"][11]["verse_count"] == 32 and data["chapters"][11]["ko_count"] == 32,
              str(data["chapters"][11]["verse_count"]))
    if loaded_n >= 13:
        x131 = vmap.get((13, 1), {})
        x1315 = vmap.get((13, 15), {})
        check("13:1 Korean text (너희 중에 선지자나 꿈 꾸는 자가 일어나서 …)",
              x131.get("ko") == "너희 중에 선지자나 꿈 꾸는 자가 일어나서 이적과 기사를 네게 보이고",
              str(x131.get("ko")))
        check("13:1 he_ref = 13:2 and WLC Hebrew text = WLC 13:2 (כִּֽי־יָק֤וּם … מוֹפֵֽת׃)",
              x131.get("he_ref") == "13:2"
              and x131.get("he") == "כִּֽי־יָק֤וּם בְּקִרְבְּךָ֙ נָבִ֔יא א֖וֹ חֹלֵ֣ם חֲל֑וֹם וְנָתַ֥ן אֵלֶ֛יךָ א֖וֹת א֥וֹ מוֹפֵֽת׃"
              and "개역한글 13:1 = 히브리어 WLC 13:2" in x131.get("he_note", ""),
              str(x131.get("he_note")))
        check("13:15 ketiv/qere: ketiv ההוא, qere הַהִ֖יא kept (slot 13:15 = WLC 13:16)",
              x1315.get("ketiv") == "ההוא" and x1315.get("qere") == "הַהִ֖יא", str(x1315)[:200])
        check("13:15 he carries qere reading (הַהִ֖יא) and not the ketiv",
              "הַהִ֖יא" in x1315.get("he", "") and "ההוא" not in x1315.get("he", ""), x1315.get("he", ""))
        check("13:15 he_ref = 13:16 and he_note carries both ketiv/qere and verse-ref note",
              x1315.get("he_ref") == "13:16"
              and "케티브" in x1315.get("he_note", "")
              and "절 번호 차이" in x1315.get("he_note", "")
              and "개역한글 13:15 = 히브리어 WLC 13:16" in x1315.get("he_note", ""),
              str(x1315.get("he_note")))
        check("13:15 WLC Hebrew text = WLC 13:16 (הַכֵּ֣ה תַכֶּ֗ה … לְפִי־חָֽרֶב׃)",
              x1315.get("he") == "הַכֵּ֣ה תַכֶּ֗ה אֶת־יֹֽשְׁבֵ֛י הָעִ֥יר הַהִ֖יא לְפִי־חָ֑רֶב הַחֲרֵ֨ם אֹתָ֧הּ וְאֶת־כָּל־אֲשֶׁר־בָּ֛הּ וְאֶת־בְּהֶמְתָּ֖הּ לְפִי־חָֽרֶב׃",
              str(x1315.get("he")))
        check("13:18 Korean text (last verse of chapter 13)",
              vmap.get((13, 18), {}).get("ko") == "네가 만일 네 하나님 여호와의 말씀을 듣고 오늘날 내가 네게 명하는 그 모든 명령을 지켜 네 하나님 여호와의 목전에 정직을 행하면 이같이 되리라",
              str(vmap.get((13, 18), {}).get("ko"))[:60])
        check("13:1..18 all 18 verses carry he_ref 13:2..13:19",
              [vmap[(13, v)].get("he_ref") for v in range(1, 19)] == [f"13:{v + 1}" for v in range(1, 19)],
              str([vmap[(13, v)].get("he_ref") for v in range(1, 19)][:5]))
        check("chapter 13 has 18 verses (KRV numbering; WLC chapter 13 has 19)",
              data["chapters"][12]["verse_count"] == 18 and data["chapters"][12]["ko_count"] == 18,
              str(data["chapters"][12]["verse_count"]))
    if loaded_n >= 14:
        check("14:1 Korean text (너희는 너희 하나님 여호와의 자녀니 …)",
              vmap.get((14, 1), {}).get("ko") == "너희는 너희 하나님 여호와의 자녀니 죽은 자를 위하여 자기 몸을 베지 말며 눈썹 사이 이마 위의 털을 밀지 말라",
              str(vmap.get((14, 1), {}).get("ko"))[:60])
        check("14:1 WLC Hebrew text (בָּנִ֣ים אַתֶּ֔ם … לָמֵֽת׃)",
              vmap.get((14, 1), {}).get("he") == "בָּנִ֣ים אַתֶּ֔ם לַֽיהוָ֖ה אֱלֹהֵיכֶ֑ם לֹ֣א תִתְגֹּֽדְד֗וּ וְלֹֽא־תָשִׂ֧ימוּ קָרְחָ֛ה בֵּ֥ין עֵינֵיכֶ֖ם לָמֵֽת׃",
              str(vmap.get((14, 1), {}).get("he")))
        check("14:29 Korean text (last verse of chapter 14)",
              vmap.get((14, 29), {}).get("ko") == "너의 중에 분깃이나 기업이 없는 레위인과 네 성중에 우거하는 객과 및 고아와 과부들로 와서 먹어 배부르게 하라 그리하면 네 하나님 여호와께서 너의 손으로 하는 범사에 네게 복을 주시리라",
              str(vmap.get((14, 29), {}).get("ko"))[:60])
        check("chapter 14: aligned 1:1 (no he_ref in chapter 14)",
              not any("he_ref" in vmap[(14, v)] for v in range(1, 30)),
              str([v for v in range(1, 30) if "he_ref" in vmap[(14, v)]][:5]))
    if loaded_n >= 15:
        check("15:1 Korean text (매 칠년 끝에 면제하라)",
              vmap.get((15, 1), {}).get("ko") == "매 칠년 끝에 면제하라", str(vmap.get((15, 1), {}).get("ko")))
        x154 = vmap.get((15, 4), {})
        x155 = vmap.get((15, 5), {})
        check("15:4 Korean text (네가 만일 네 하나님 여호와의 말씀만 듣고 … 너희 중에 가난한 자가 없으리라)",
              x154.get("ko") == "네가 만일 네 하나님 여호와의 말씀만 듣고 내가 오늘날 네게 명하는 그 명령을 다 지켜 행하면 네 하나님 여호와께서 네게 유업으로 주신 땅에서 네가 정녕 복을 받으리니 너희 중에 가난한 자가 없으리라",
              str(x154.get("ko"))[:60])
        check("15:5 is a ko_omitted slot (ko null, ko_omitted true, standard ko_note) — 개역한글은 '(4절에 포함되어 있음)'",
              x155.get("ko") is None and x155.get("ko_omitted") is True and x155.get("ko_note") == KO_OMITTED_NOTE,
              str(x155)[:200])
        check("15:5 WLC Hebrew text (רַ֚ק אִם־שָׁמ֣וֹעַ … הַיּֽוֹם׃) kept with sof pasuq",
              x155.get("he") == "רַ֚ק אִם־שָׁמ֣וֹעַ תִּשְׁמַ֔ע בְּק֖וֹל יְהוָ֣ה אֱלֹהֶ֑יךָ לִשְׁמֹ֤ר לַעֲשׂוֹת֙ אֶת־כָּל־הַמִּצְוָ֣ה הַזֹּ֔את אֲשֶׁ֛ר אָנֹכִ֥י מְצַוְּךָ֖ הַיּֽוֹם׃",
              str(x155.get("he")))
        check("15:5 aligned 1:1 (no he_ref, no he_note, no ketiv/qere)",
              "he_ref" not in x155 and "he_note" not in x155 and "ketiv" not in x155, str(x155.get("he_ref")))
        check("15:6 Korean text follows the omitted slot (네 하나님 여호와께서 … 치리함을 받지 아니하리라)",
              vmap.get((15, 6), {}).get("ko") == "네 하나님 여호와께서 네게 허락하신 대로 네게 복을 주시리니 네가 여러 나라에 꾸어 줄지라도 너는 꾸지 아니하겠고 네가 여러 나라를 치리할지라도 너는 치리함을 받지 아니하리라",
              str(vmap.get((15, 6), {}).get("ko"))[:60])
        check("15:10 Korean text keeps comma (…구제할 것이요, 구제할 때에는…)",
              vmap.get((15, 10), {}).get("ko") == "너는 반드시 그에게 구제할 것이요, 구제할 때에는 아끼는 마음을 품지 말 것이니라 이로 인하여 네 하나님 여호와께서 네 범사와 네 손으로 하는바에 네게 복을 주시리라",
              str(vmap.get((15, 10), {}).get("ko"))[:60])
        check("15:23 Korean text (last verse of chapter 15)",
              vmap.get((15, 23), {}).get("ko") == "오직 피는 먹지 말고 물 같이 땅에 쏟을찌니라",
              str(vmap.get((15, 23), {}).get("ko")))
        check("chapter 15 has 23 slots / 22 KRV verses (omitted_ko_verses [5])",
              data["chapters"][14]["verse_count"] == 23 and data["chapters"][14]["ko_count"] == 22
              and data["chapters"][14]["omitted_ko_verses"] == [5],
              str({k: data["chapters"][14][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    if loaded_n >= 16:
        check("16:1 Korean text (아빕월을 지켜 네 하나님 여호와의 유월절 예식을 행하라 …)",
              vmap.get((16, 1), {}).get("ko") == "아빕월을 지켜 네 하나님 여호와의 유월절 예식을 행하라 이는 아빕월에 네 하나님 여호와께서 밤에 너를 애굽에서 인도하여 내셨음이라",
              str(vmap.get((16, 1), {}).get("ko"))[:60])
        check("16:22 Korean text (last verse of chapter 16)",
              vmap.get((16, 22), {}).get("ko") == "자기를 위하여 주상을 세우지 말라 네 하나님 여호와께서 미워하시느니라",
              str(vmap.get((16, 22), {}).get("ko")))
        check("16:22 WLC Hebrew text (וְלֹֽא־תָקִ֥ים … אֱלֹהֶֽיךָ׃)",
              vmap.get((16, 22), {}).get("he") == "וְלֹֽא־תָקִ֥ים לְךָ֖ מַצֵּבָ֑ה אֲשֶׁ֥ר שָׂנֵ֖א יְהוָ֥ה אֱלֹהֶֽיךָ׃",
              str(vmap.get((16, 22), {}).get("he")))
        check("chapter 16: aligned 1:1 (no he_ref in chapter 16)",
              not any("he_ref" in vmap[(16, v)] for v in range(1, 23)),
              str([v for v in range(1, 23) if "he_ref" in vmap[(16, v)]][:5]))
    if loaded_n >= 17:
        check("17:1 Korean text (무릇 흠이나 악질이 있는 우양은 …)",
              vmap.get((17, 1), {}).get("ko") == "무릇 흠이나 악질이 있는 우양은 네 하나님 여호와께 드리지 말찌니 이는 네 하나님 여호와께 가증한 것이 됨이니라",
              str(vmap.get((17, 1), {}).get("ko"))[:60])
        check("17:11 Korean text keeps comma (…법률의 뜻대로, …판결대로 …)",
              vmap.get((17, 11), {}).get("ko") == "곧 그들이 네게 가르치는 법률의 뜻대로, 그들이 네게 고하는 판결대로 행할 것이요 그들이 네게 보이는 판결을 어기어서 좌로나 우로나 치우치지 말것이니라",
              str(vmap.get((17, 11), {}).get("ko"))[:60])
        check("17:20 Korean text (last verse of chapter 17)",
              vmap.get((17, 20), {}).get("ko") == "그리하면 그의 마음이 그 형제 위에 교만하지 아니하고 이 명령에서 떠나 좌로나 우로나 치우치지 아니하리니 이스라엘 중에서 그와 그의 자손의 왕위에 있는 날이 장구하리라",
              str(vmap.get((17, 20), {}).get("ko"))[:60])
        check("chapter 17: aligned 1:1 (no he_ref in chapter 17)",
              not any("he_ref" in vmap[(17, v)] for v in range(1, 21)),
              str([v for v in range(1, 21) if "he_ref" in vmap[(17, v)]][:5]))
    if loaded_n >= 18:
        check("18:1 Korean text (레위 사람 제사장과 레위의 온 지파는 …)",
              vmap.get((18, 1), {}).get("ko") == "레위 사람 제사장과 레위의 온 지파는 이스라엘 중에 분깃도 없고 기업도 없을찌니 그들은 여호와의 화제물과 그 기업을 먹을 것이라",
              str(vmap.get((18, 1), {}).get("ko"))[:60])
        check("18:22 Korean text (last verse of chapter 18)",
              vmap.get((18, 22), {}).get("ko") == "만일 선지자가 있어서 여호와의 이름으로 말한 일에 증험도 없고 성취함도 없으면 이는 여호와의 말씀하신 것이 아니요 그 선지자가 방자히 한 말이니 너는 그를 두려워 말찌니라",
              str(vmap.get((18, 22), {}).get("ko"))[:60])
        check("chapter 18: aligned 1:1 (no he_ref in chapter 18)",
              not any("he_ref" in vmap[(18, v)] for v in range(1, 23)),
              str([v for v in range(1, 23) if "he_ref" in vmap[(18, v)]][:5]))
    if loaded_n >= 19:
        check("19:1 Korean text (네 하나님 여호와께서 이 열국을 멸절하시고 …)",
              vmap.get((19, 1), {}).get("ko") == "네 하나님 여호와께서 이 열국을 멸절하시고 네 하나님 여호와께서 그 땅을 네게 주시므로 네가 필경 그것을 얻고 그들의 각 성읍과 각 가옥에 거할 때에",
              str(vmap.get((19, 1), {}).get("ko"))[:60])
        check("19:4 Korean text keeps comma (…부지중에 그 이웃을 죽인 일,)",
              vmap.get((19, 4), {}).get("ko") == "살인자가 그리로 도피하여 살만한 경위는 이러하니 곧 누구든지 본래 혐원이 없이 부지중에 그 이웃을 죽인 일,",
              str(vmap.get((19, 4), {}).get("ko")))
        check("19:21 Korean text keeps commas (생명은 생명으로, 눈은 눈으로, 이는 이로, 손은 손으로, …)",
              vmap.get((19, 21), {}).get("ko") == "네 눈이 긍휼히 보지 말라 생명은 생명으로, 눈은 눈으로, 이는 이로, 손은 손으로, 발은 발로니라",
              str(vmap.get((19, 21), {}).get("ko")))
        check("chapter 19: aligned 1:1 (no he_ref in chapter 19)",
              not any("he_ref" in vmap[(19, v)] for v in range(1, 22)),
              str([v for v in range(1, 22) if "he_ref" in vmap[(19, v)]][:5]))
    if loaded_n >= 20:
        check("20:1 Korean text (네가 나가 대적과 싸우려할 때에 …)",
              vmap.get((20, 1), {}).get("ko") == "네가 나가 대적과 싸우려할 때에 말과 병거와 민중이 너보다 많음을 볼찌라도 그들을 두려워 말라 애굽 땅에서 너를 인도하여 내신 네 하나님 여호와께서 너와 함께 하시느니라",
              str(vmap.get((20, 1), {}).get("ko"))[:60])
        check("20:20 Korean text (last verse of chapter 20)",
              vmap.get((20, 20), {}).get("ko") == "오직 과목이 아닌 줄로 아는 수목은 작벌하여 너희와 싸우는 그 성읍을 치는 기구를 만들어 그 성읍을 함락시킬 때까지 쓸찌니라",
              str(vmap.get((20, 20), {}).get("ko"))[:60])
        check("20:20 WLC Hebrew text (רַ֞ק עֵ֣ץ אֲשֶׁר־תֵּדַ֗ע … עַ֥ד רִדְתָּֽהּ׃)",
              vmap.get((20, 20), {}).get("he") == "רַ֞ק עֵ֣ץ אֲשֶׁר־תֵּדַ֗ע כִּֽי־לֹא־עֵ֤ץ מַאֲכָל֙ ה֔וּא אֹת֥וֹ תַשְׁחִ֖ית וְכָרָ֑תָּ וּבָנִ֣יתָ מָצ֗וֹר עַל־הָעִיר֙ אֲשֶׁר־הִ֨וא עֹשָׂ֧ה עִמְּךָ֛ מִלְחָמָ֖ה עַ֥ד רִדְתָּֽהּ׃",
              str(vmap.get((20, 20), {}).get("he")))
        check("chapter 20: aligned 1:1 (no he_ref in chapter 20)",
              not any("he_ref" in vmap[(20, v)] for v in range(1, 21)),
              str([v for v in range(1, 21) if "he_ref" in vmap[(20, v)]][:5]))
        check("chapters 11..20 have 32, 32, 18, 29, 23, 22, 20, 22, 21, 20 verse slots (239; KRV 238)",
              [c["verse_count"] for c in data["chapters"][10:20]] == [32, 32, 18, 29, 23, 22, 20, 22, 21, 20]
              and [c["ko_count"] for c in data["chapters"][10:20]] == [32, 32, 18, 29, 22, 22, 20, 22, 21, 20]
              and sum(c["verse_count"] for c in data["chapters"][10:20]) == 239,
              f"{[c['verse_count'] for c in data['chapters'][10:20]]} / ko {[c['ko_count'] for c in data['chapters'][10:20]]}")
        slots_1_20 = sum(c["verse_count"] for c in data["chapters"][:20])
        ko_1_20 = sum(c["ko_count"] for c in data["chapters"][:20])
        he_1_20 = sum(c["he_count"] for c in data["chapters"][:20])
        om_1_20 = [r for r in omitted_found if r[0] <= 20]
        check("chapters 1..20: 555 slots · 553 KRV rows · 555 WLC verses, ko_omitted 2 (6:19, 15:5)",
              slots_1_20 == 555 and ko_1_20 == 553 and he_1_20 == 555
              and om_1_20 == [(6, 19), (15, 5)],
              f"{slots_1_20} slots, ko {ko_1_20}, he {he_1_20}, omitted {om_1_20}")
        check("chapters 11..20: he_note only at 12:32 and 13:1..13:18 (19 verse-number differences)",
              sorted(ref for ref, x in vmap.items() if "he_note" in x and 11 <= ref[0] <= 20)
              == sorted([(12, 32)] + [(13, v) for v in range(1, 19)]),
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x and 11 <= ref[0] <= 20)[:5]))

    if loaded_n >= 21:
        check("21:1 Korean text (네 하나님 여호와께서 네게 주어 얻게 하시는 땅에서 …)",
              vmap.get((21, 1), {}).get("ko") == "네 하나님 여호와께서 네게 주어 얻게 하시는 땅에서 혹시 피살한 시체가 들에 엎드러진 것을 발견하고 그 쳐 죽인 자가 누구인지 알지 못하거든",
              str(vmap.get((21, 1), {}).get("ko"))[:60])
        check("21:1 WLC Hebrew text (כִּי־יִמָּצֵ֣א חָלָ֗ל … מִ֥י הִכָּֽהוּ׃)",
              vmap.get((21, 1), {}).get("he") == "כִּי־יִמָּצֵ֣א חָלָ֗ל בָּאֲדָמָה֙ אֲשֶׁר֩ יְהוָ֨ה אֱלֹהֶ֜יךָ נֹתֵ֤ן לְךָ֙ לְרִשְׁתָּ֔הּ נֹפֵ֖ל בַּשָּׂדֶ֑ה לֹ֥א נוֹדַ֖ע מִ֥י הִכָּֽהוּ׃",
              str(vmap.get((21, 1), {}).get("he")))
        x217 = vmap.get((21, 7), {})
        check("21:7 ketiv/qere: ketiv שפכה, qere שָֽׁפְכוּ֙ kept",
              x217.get("ketiv") == "שפכה" and x217.get("qere") == "שָֽׁפְכוּ֙", str(x217)[:200])
        check("21:7 he carries qere reading (שָֽׁפְכוּ֙) and not the ketiv",
              "שָֽׁפְכוּ֙" in x217.get("he", "") and "שפכה" not in x217.get("he", ""), x217.get("he", ""))
        check("21:7 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x217 and "절 번호 차이" not in x217.get("he_note", ""), str(x217.get("he_ref")))
        check("21:23 Korean text (last verse of chapter 21)",
              vmap.get((21, 23), {}).get("ko") == "그 시체를 나무 위에 밤새도록 두지 말고 당일에 장사하여 네 하나님 여호와께서 네게 기업으로 주시는 땅을 더럽히지 말라 나무에 달린 자는 하나님께 저주를 받았음이니라",
              str(vmap.get((21, 23), {}).get("ko"))[:60])
        check("chapter 21 has 23 verses, aligned 1:1 (no he_ref)",
              data["chapters"][20]["verse_count"] == 23 and data["chapters"][20]["ko_count"] == 23
              and not any("he_ref" in vmap[(21, v)] for v in range(1, 24)),
              str(data["chapters"][20]["verse_count"]))
    if loaded_n >= 22:
        check("22:1 Korean text (네 형제의 우양의 길 잃은 것을 보거든 …)",
              vmap.get((22, 1), {}).get("ko") == "네 형제의 우양의 길 잃은 것을 보거든 못본체 하지 말고 너는 반드시 끌어다가 네 형제에게 돌릴 것이요",
              str(vmap.get((22, 1), {}).get("ko"))[:60])
        x2215 = vmap.get((22, 15), {})
        check("22:15 ketiv/qere: two pairs kept (ketiv הנער הנער / qere הַֽנַּעֲרָ֖ה הַֽנַּעֲרָ֛ה)",
              x2215.get("ketiv") == "הנער הנער" and x2215.get("qere") == "הַֽנַּעֲרָ֖ה הַֽנַּעֲרָ֛ה", str(x2215)[:240])
        check("22:15 he carries both qere readings",
              "הַֽנַּעֲרָ֖ה" in x2215.get("he", "") and "הַֽנַּעֲרָ֛ה" in x2215.get("he", ""), x2215.get("he", "")[:120])
        x2229 = vmap.get((22, 29), {})
        check("22:29 ketiv/qere: ketiv הנער, qere הַֽנַּעֲרָ֖ה kept",
              x2229.get("ketiv") == "הנער" and x2229.get("qere") == "הַֽנַּעֲרָ֖ה", str(x2229)[:200])
        check("22:29 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x2229 and "절 번호 차이" not in x2229.get("he_note", ""), str(x2229.get("he_ref")))
        x2230 = vmap.get((22, 30), {})
        check("22:30 Korean text (사람이 그 아비의 후실을 취하여 아비의 하체를 드러내지 말찌니라)",
              x2230.get("ko") == "사람이 그 아비의 후실을 취하여 아비의 하체를 드러내지 말찌니라",
              str(x2230.get("ko")))
        check("22:30 he_ref = 23:1 and he_note explains the shift",
              x2230.get("he_ref") == "23:1"
              and "절 번호 차이" in x2230.get("he_note", "")
              and "개역한글 22:30" in x2230.get("he_note", "")
              and "WLC 23:1" in x2230.get("he_note", ""),
              str(x2230.get("he_note")))
        check("22:30 WLC Hebrew text = WLC 23:1 (לֹא־יִקַּ֥ח אִ֖ישׁ … כְּנַ֥ף אָבִֽיו׃)",
              x2230.get("he") == "לֹא־יִקַּ֥ח אִ֖ישׁ אֶת־אֵ֣שֶׁת אָבִ֑יו וְלֹ֥א יְגַלֶּ֖ה כְּנַ֥ף אָבִֽיו׃",
              str(x2230.get("he")))
        check("22:1..29 aligned 1:1 (no he_ref); 22:30 only he_ref in chapter 22",
              not any("he_ref" in vmap[(22, v)] for v in range(1, 30)) and x2230.get("he_ref") == "23:1",
              str([v for v in range(1, 30) if "he_ref" in vmap[(22, v)]][:5]))
        check("chapter 22 has 30 verses (KRV numbering; WLC chapter 22 has 29)",
              data["chapters"][21]["verse_count"] == 30 and data["chapters"][21]["ko_count"] == 30,
              str(data["chapters"][21]["verse_count"]))
    if loaded_n >= 23:
        x231 = vmap.get((23, 1), {})
        check("23:1 Korean text (신낭이 상한 자나 신을 베인 자는 …)",
              x231.get("ko") == "신낭이 상한 자나 신을 베인 자는 여호와의 총회에 들어오지 못하리라",
              str(x231.get("ko")))
        check("23:1 he_ref = 23:2 and WLC Hebrew text = WLC 23:2 (לֹֽא־יָבֹ֧א פְצֽוּעַ־דַּכָּ֛א …)",
              x231.get("he_ref") == "23:2"
              and x231.get("he") == "לֹֽא־יָבֹ֧א פְצֽוּעַ־דַּכָּ֛א וּכְר֥וּת שָׁפְכָ֖ה בִּקְהַ֥ל יְהוָֽה׃"
              and "개역한글 23:1 = 히브리어 WLC 23:2" in x231.get("he_note", ""),
              str(x231.get("he_note")))
        check("23:19 Korean text keeps comma (돈의 이식, 식물의 이식, …)",
              "," in vmap.get((23, 19), {}).get("ko", "") and vmap.get((23, 19), {}).get("he_ref") == "23:20",
              str(vmap.get((23, 19), {}).get("ko"))[:80])
        check("23:25 Korean text (last verse of chapter 23) with he_ref 23:26",
              vmap.get((23, 25), {}).get("ko") == "네 이웃의 곡식밭에 들어갈 때에 네가 손으로 그 이삭을 따도 가하니라 그러나 네 이웃의 곡식 밭에 낫을 대지 말찌니라"
              and vmap.get((23, 25), {}).get("he_ref") == "23:26",
              str(vmap.get((23, 25), {}).get("ko"))[:60])
        check("23:1..25 all 25 verses carry he_ref 23:2..23:26",
              [vmap[(23, v)].get("he_ref") for v in range(1, 26)] == [f"23:{v + 1}" for v in range(1, 26)],
              str([vmap[(23, v)].get("he_ref") for v in range(1, 26)][:5]))
        check("chapter 23 has 25 verses (KRV numbering; WLC chapter 23 has 26)",
              data["chapters"][22]["verse_count"] == 25 and data["chapters"][22]["ko_count"] == 25,
              str(data["chapters"][22]["verse_count"]))
    if loaded_n >= 24:
        check("24:1 Korean text (사람이 아내를 취하여 데려온 후에 …)",
              vmap.get((24, 1), {}).get("ko") == "사람이 아내를 취하여 데려온 후에 수치되는 일이 그에게 있음을 발견하고 그를 기뻐하지 아니하거든 이혼 증서를 써서 그 손에 주고 그를 자기 집에서 내어 보낼 것이요",
              str(vmap.get((24, 1), {}).get("ko"))[:60])
        check("24:22 Korean text + WLC Hebrew text (last verse of chapter 24)",
              vmap.get((24, 22), {}).get("ko") == "너는 애굽 땅에서 종 되었던 것을 기억하라 이러므로 내가 네게 이 일을 행하라 명하노라"
              and vmap.get((24, 22), {}).get("he") == "וְזָ֣כַרְתָּ֔ כִּי־עֶ֥בֶד הָיִ֖יתָ בְּאֶ֣רֶץ מִצְרָ֑יִם עַל־כֵּ֞ן אָנֹכִ֤י מְצַוְּךָ֙ לַעֲשׂ֔וֹת אֶת־הַדָּבָ֖ר הַזֶּֽה׃",
              str(vmap.get((24, 22), {}).get("ko"))[:60])
        check("chapter 24 has 22 verses, aligned 1:1 (no he_ref)",
              data["chapters"][23]["verse_count"] == 22
              and not any("he_ref" in vmap[(24, v)] for v in range(1, 23)),
              str(data["chapters"][23]["verse_count"]))
    if loaded_n >= 25:
        check("25:1 Korean text (사람과 사람 사이에 시비가 생겨서 …)",
              vmap.get((25, 1), {}).get("ko") == "사람과 사람 사이에 시비가 생겨서 재판을 청하거든 재판장은 그들을 재판하여 의인은 의롭다 하고 악인은 정죄할 것이며",
              str(vmap.get((25, 1), {}).get("ko"))[:60])
        x259 = vmap.get((25, 9), {})
        check("25:9 Korean text exact (그 형제의 아내가 장로들 앞에서 …)",
              x259.get("ko") == "그 형제의 아내가 장로들 앞에서 그에게 나아가서 그의 발에서 신을 벗기고 그 얼굴에 침을 뱉으며 이르기를 그 형제의 집 세우기를 즐겨 아니하는 자에게는 이같이 할 것이라 할 것이며",
              str(x259.get("ko"))[:60])
        check("25:9 WLC has no sof pasuq (kept verbatim: … אֶת־בֵּ֥ית אָחִֽיו)",
              x259.get("he") == "וְנִגְּשָׁ֨ה יְבִמְתּ֣וֹ אֵלָיו֮ לְעֵינֵ֣י הַזְּקֵנִים֒ וְחָלְצָ֤ה נַעֲלוֹ֙ מֵעַ֣ל רַגְל֔וֹ וְיָרְקָ֖ה בְּפָנָ֑יו וְעָֽנְתָה֙ וְאָ֣מְרָ֔ה כָּ֚כָה יֵעָשֶׂ֣ה לָאִ֔ישׁ אֲשֶׁ֥ר לֹא־יִבְנֶ֖ה אֶת־בֵּ֥ית אָחִֽיו"
              and not x259.get("he", "").endswith("׃"),
              x259.get("he", ""))
        check("25:16 Korean text keeps comma (무릇 이같이 하는자, 무릇 부정당히 행하는 자는 …)",
              vmap.get((25, 16), {}).get("ko") == "무릇 이같이 하는자, 무릇 부정당히 행하는 자는 네 하나님 여호와께 가증하니라",
              str(vmap.get((25, 16), {}).get("ko")))
        check("25:19 Korean text (last verse of chapter 25)",
              vmap.get((25, 19), {}).get("ko", "").startswith("그러므로 네 하나님 여호와께서 네게 주어 기업으로 얻게 하시는 땅에서")
              and vmap.get((25, 19), {}).get("ko", "").endswith("너는 잊지 말찌니라"),
              str(vmap.get((25, 19), {}).get("ko"))[:60])
        check("chapter 25 has 19 verses, aligned 1:1 (no he_ref)",
              data["chapters"][24]["verse_count"] == 19
              and not any("he_ref" in vmap[(25, v)] for v in range(1, 20)),
              str(data["chapters"][24]["verse_count"]))
    if loaded_n >= 26:
        check("26:1 Korean text (네 하나님 여호와께서 네게 기업으로 주사 얻게 하시는 땅에 …)",
              vmap.get((26, 1), {}).get("ko") == "네 하나님 여호와께서 네게 기업으로 주사 얻게 하시는 땅에 네가 들어가서 거기 거할 때에",
              str(vmap.get((26, 1), {}).get("ko"))[:60])
        check("26:19 Korean text + WLC Hebrew text (last verse of chapter 26)",
              vmap.get((26, 19), {}).get("ko") == "여호와께서 너의 칭찬과 명예와 영광으로 그 지으신 모든 민족 위에 뛰어나게 하시고 그 말씀하신대로 너로 네 하나님 여호와의 성민이 되게 하시리라"
              and vmap.get((26, 19), {}).get("he") == "וּֽלְתִתְּךָ֣ עֶלְי֗וֹן עַ֤ל כָּל־הַגּוֹיִם֙ אֲשֶׁ֣ר עָשָׂ֔ה לִתְהִלָּ֖ה וּלְשֵׁ֣ם וּלְתִפְאָ֑רֶת וְלִֽהְיֹתְךָ֧ עַם־קָדֹ֛שׁ לַיהוָ֥ה אֱלֹהֶ֖יךָ כַּאֲשֶׁ֥ר דִּבֵּֽר׃",
              str(vmap.get((26, 19), {}).get("ko"))[:60])
        check("chapter 26 has 19 verses, aligned 1:1 (no he_ref)",
              data["chapters"][25]["verse_count"] == 19
              and not any("he_ref" in vmap[(26, v)] for v in range(1, 20)),
              str(data["chapters"][25]["verse_count"]))
    if loaded_n >= 27:
        check("27:1 Korean text (모세가 이스라엘 장로들로 더불어 백성에게 명하여 가로되 …)",
              vmap.get((27, 1), {}).get("ko") == "모세가 이스라엘 장로들로 더불어 백성에게 명하여 가로되 내가 오늘날 너희에게 명하는 이 명령을 너희는 다 지킬찌니라",
              str(vmap.get((27, 1), {}).get("ko"))[:60])
        check("27:26 Korean text + WLC Hebrew text (last verse of chapter 27)",
              vmap.get((27, 26), {}).get("ko") == "이 율법의 모든 말씀을 실행치 아니하는 자는 저주를 받을 것이라 할 것이요 모든 백성은 아멘 할찌니라"
              and vmap.get((27, 26), {}).get("he") == "אָר֗וּר אֲשֶׁ֧ר לֹא־יָקִ֛ים אֶת־דִּבְרֵ֥י הַתּוֹרָֽה־הַזֹּ֖את לַעֲשׂ֣וֹת אוֹתָ֑ם וְאָמַ֥ר כָּל־הָעָ֖ם אָמֵֽן׃",
              str(vmap.get((27, 26), {}).get("ko"))[:60])
        check("chapter 27 has 26 verses, aligned 1:1 (no he_ref)",
              data["chapters"][26]["verse_count"] == 26
              and not any("he_ref" in vmap[(27, v)] for v in range(1, 27)),
              str(data["chapters"][26]["verse_count"]))
    if loaded_n >= 28:
        check("28:1 Korean text (네가 네 하나님 여호와의 말씀을 삼가 듣고 …)",
              vmap.get((28, 1), {}).get("ko") == "네가 네 하나님 여호와의 말씀을 삼가 듣고 내가 오늘날 네게 명하는 그 모든 명령을 지켜 행하면 네 하나님 여호와께서 너를 세계 모든 민족 위에 뛰어나게 하실 것이라",
              str(vmap.get((28, 1), {}).get("ko"))[:60])
        x2827 = vmap.get((28, 27), {})
        check("28:27 ketiv/qere: ketiv ובעפלים, qere וּבַטְּחֹרִ֔ים kept",
              x2827.get("ketiv") == "ובעפלים" and x2827.get("qere") == "וּבַטְּחֹרִ֔ים", str(x2827)[:200])
        x2830 = vmap.get((28, 30), {})
        check("28:30 ketiv/qere: ketiv ישגלנה, qere יִשְׁכָּבֶ֔נָּה kept",
              x2830.get("ketiv") == "ישגלנה" and x2830.get("qere") == "יִשְׁכָּבֶ֔נָּה", str(x2830)[:200])
        check("28:49 Korean text keeps comma (원방에서, 땅끝에서 …)",
              vmap.get((28, 49), {}).get("ko") == "곧 여호와께서 원방에서, 땅끝에서 한 민족을 독수리의 날음 같이 너를 치러 오게 하시리니 이는 네가 그 언어를 알지 못하는 민족이요",
              str(vmap.get((28, 49), {}).get("ko"))[:60])
        check("28:68 Korean text + WLC Hebrew text (last verse of chapter 28)",
              vmap.get((28, 68), {}).get("ko") == "여호와께서 너를 배에 실으시고 전에 네게 고하여 이르시기를 네가 다시는 그 길을 보지 아니하리라 하시던 그 길로 너를 애굽으로 끌어가실 것이라 거기서 너희가 너희 몸을 대적에게 노비로 팔려하나 너희를 살 자가 없으리라"
              and vmap.get((28, 68), {}).get("he") == "וֶֽהֱשִֽׁיבְךָ֨ יְהוָ֥ה ׀ מִצְרַיִם֮ בָּאֳנִיּוֹת֒ בַּדֶּ֨רֶךְ֙ אֲשֶׁ֣ר אָמַ֣רְתִּֽי לְךָ֔ לֹא־תֹסִ֥יף ע֖וֹד לִרְאֹתָ֑הּ וְהִתְמַכַּרְתֶּ֨ם שָׁ֧ם לְאֹיְבֶ֛יךָ לַעֲבָדִ֥ים וְלִשְׁפָח֖וֹת וְאֵ֥ין קֹנֶֽה׃",
              str(vmap.get((28, 68), {}).get("ko"))[:60])
        check("chapter 28 has 68 verses (KRV numbering; WLC chapter 28 has 69), aligned 1:1 (no he_ref)",
              data["chapters"][27]["verse_count"] == 68
              and not any("he_ref" in vmap[(28, v)] for v in range(1, 69)),
              str(data["chapters"][27]["verse_count"]))
    if loaded_n >= 29:
        x291 = vmap.get((29, 1), {})
        check("29:1 Korean text (호렙에서 이스라엘 자손과 세우신 언약 외에 …)",
              x291.get("ko") == "호렙에서 이스라엘 자손과 세우신 언약 외에 여호와께서 모세에게 명하사 모압땅에서 또 그들과 세우신 언약의 말씀이 이러하니라",
              str(x291.get("ko"))[:60])
        check("29:1 he_ref = 28:69 and WLC Hebrew text = WLC 28:69 (אֵלֶּה֩ דִבְרֵ֨י הַבְּרִ֜ית … בְּחֹרֵֽב׃)",
              x291.get("he_ref") == "28:69"
              and x291.get("he") == "אֵלֶּה֩ דִבְרֵ֨י הַבְּרִ֜ית אֲֽשֶׁר־צִוָּ֧ה יְהוָ֣ה אֶת־מֹשֶׁ֗ה לִכְרֹ֛ת אֶת־בְּנֵ֥י יִשְׂרָאֵ֖ל בְּאֶ֣רֶץ מוֹאָ֑ב מִלְּבַ֣ד הַבְּרִ֔ית אֲשֶׁר־כָּרַ֥ת אִתָּ֖ם בְּחֹרֵֽב׃"
              and "개역한글 29:1 = 히브리어 WLC 28:69" in x291.get("he_note", ""),
              str(x291.get("he_note")))
        check("29:2 he_ref = 29:1 and he_note explains the shift",
              vmap.get((29, 2), {}).get("he_ref") == "29:1"
              and "개역한글 29:2 = 히브리어 WLC 29:1" in vmap.get((29, 2), {}).get("he_note", ""),
              str(vmap.get((29, 2), {}).get("he_note")))
        check("29:16 Korean text keeps parenthesis open + comma ((우리가 애굽 땅에 어떻게 거하였었는지, …), he_ref 29:15",
              vmap.get((29, 16), {}).get("ko") == "(우리가 애굽 땅에 어떻게 거하였었는지, 너희가 여러 나라를 어떻게 통과하여 왔었는지 너희가 알며"
              and vmap.get((29, 16), {}).get("he_ref") == "29:15",
              str(vmap.get((29, 16), {}).get("ko")))
        check("29:17 Korean text closes parenthesis pair (… 우상을 보았느니라), he_ref 29:16",
              vmap.get((29, 17), {}).get("ko") == "너희가 또 그들 중에 있는 가증한 것과 목석과 은금의 우상을 보았느니라)"
              and vmap.get((29, 17), {}).get("he_ref") == "29:16",
              str(vmap.get((29, 17), {}).get("ko")))
        x2923 = vmap.get((29, 23), {})
        check("29:23 ketiv/qere: ketiv וצביים, qere וּצְבוֹיִ֔ם kept (slot 29:23 = WLC 29:22)",
              x2923.get("ketiv") == "וצביים" and x2923.get("qere") == "וּצְבוֹיִ֔ם", str(x2923)[:220])
        check("29:23 he_ref = 29:22 and he_note carries both ketiv/qere and verse-ref note",
              x2923.get("he_ref") == "29:22"
              and "케티브" in x2923.get("he_note", "")
              and "절 번호 차이" in x2923.get("he_note", "")
              and "개역한글 29:23 = 히브리어 WLC 29:22" in x2923.get("he_note", ""),
              str(x2923.get("he_note")))
        x2929 = vmap.get((29, 29), {})
        check("29:29 Korean text (last verse of chapter 29)",
              x2929.get("ko") == "오묘한 일은 우리 하나님 여호와께 속하였거니와 나타난 일은 영구히 우리와 우리 자손에게 속하였나니 이는 우리로 이 율법의 모든 말씀을 행하게 하심이니라",
              str(x2929.get("ko"))[:60])
        check("29:29 he_ref = 29:28 and WLC 29:28 puncta extraordinaria kept verbatim",
              x2929.get("he_ref") == "29:28"
              and x2929.get("he") == "הַ֨נִּסְתָּרֹ֔ת לַיהוָ֖ה אֱלֹהֵ֑ינוּ וְהַנִּגְלֹ֞ת לָ֤ׄנׄוּׄ וּׄלְׄבָׄנֵׄ֨יׄנׄוּׄ֙ עַד־עוֹלָ֔ם לַעֲשׂ֕וֹת אֶת־כָּל־דִּבְרֵ֖י הַתּוֹרָ֥ה הַזֹּֽאת׃"
              and "\u05C4" in x2929.get("he", ""),
              str(x2929.get("he")))
        check("29:1..29 all 29 verses carry he_ref (29:1 = 28:69, 29:2..29 = 29:1..28)",
              [vmap[(29, v)].get("he_ref") for v in range(1, 30)]
              == ["28:69"] + [f"29:{v}" for v in range(1, 29)],
              str([vmap[(29, v)].get("he_ref") for v in range(1, 30)][:5]))
        check("chapter 29 has 29 verses (KRV numbering; WLC chapter 29 has 28)",
              data["chapters"][28]["verse_count"] == 29 and data["chapters"][28]["ko_count"] == 29,
              str(data["chapters"][28]["verse_count"]))
    if loaded_n >= 30:
        check("30:1 Korean text (내가 네게 진술한 모든 복과 저주가 네게 임하므로 …)",
              vmap.get((30, 1), {}).get("ko") == "내가 네게 진술한 모든 복과 저주가 네게 임하므로 네가 네 하나님 여호와께 쫓겨간 모든 나라 가운데서 이 일이 마음에서 기억이 나거든",
              str(vmap.get((30, 1), {}).get("ko"))[:60])
        check("30:1 WLC Hebrew text (וְהָיָה֩ כִֽי־יָבֹ֨אוּ עָלֶ֜יךָ … שָֽׁמָּה׃)",
              vmap.get((30, 1), {}).get("he") == "וְהָיָה֩ כִֽי־יָבֹ֨אוּ עָלֶ֜יךָ כָּל־הַדְּבָרִ֣ים הָאֵ֗לֶּה הַבְּרָכָה֙ וְהַקְּלָלָ֔ה אֲשֶׁ֥ר נָתַ֖תִּי לְפָנֶ֑יךָ וַהֲשֵׁבֹתָ֙ אֶל־לְבָבֶ֔ךָ בְּכָל־הַגּוֹיִ֔ם אֲשֶׁ֧ר הִדִּיחֲךָ֛ יְהוָ֥ה אֱלֹהֶ֖יךָ שָֽׁמָּה׃",
              str(vmap.get((30, 1), {}).get("he")))
        check("30:9 Korean text (… 여호와께서 네 열조를 기뻐하신 것과 같이 너를 다시 기뻐하사 …)",
              vmap.get((30, 9), {}).get("ko", "").startswith("네가 네 하나님 여호와의 말씀을 순종하여 이 율법 책에 기록된")
              and vmap.get((30, 9), {}).get("ko", "").endswith("너를 다시 기뻐하사 네게 복을 주시리라"),
              str(vmap.get((30, 9), {}).get("ko"))[:60])
        x3010 = vmap.get((30, 10), {})
        check("30:10 is a ko_omitted slot (ko null, ko_omitted true, standard ko_note) — 개역한글은 '(9절에 포함되어 있음)'",
              x3010.get("ko") is None and x3010.get("ko_omitted") is True and x3010.get("ko_note") == KO_OMITTED_NOTE,
              str(x3010)[:200])
        check("30:10 WLC Hebrew text (כִּ֣י תִשְׁמַ֗ע בְּקוֹל֙ … וּבְכָל־נַפְשֶֽׁךָ׃) kept with sof pasuq",
              x3010.get("he") == "כִּ֣י תִשְׁמַ֗ע בְּקוֹל֙ יְהוָ֣ה אֱלֹהֶ֔יךָ לִשְׁמֹ֤ר מִצְוֺתָיו֙ וְחֻקֹּתָ֔יו הַכְּתוּבָ֕ה בְּסֵ֥פֶר הַתּוֹרָ֖ה הַזֶּ֑ה כִּ֤י תָשׁוּב֙ אֶל־יְהוָ֣ה אֱלֹהֶ֔יךָ בְּכָל־לְבָבְךָ֖ וּבְכָל־נַפְשֶֽׁךָ׃",
              str(x3010.get("he")))
        check("30:10 aligned 1:1 (no he_ref, no he_note, no ketiv/qere)",
              "he_ref" not in x3010 and "he_note" not in x3010 and "ketiv" not in x3010, str(x3010.get("he_ref")))
        check("30:11 Korean text follows the omitted slot (내가 오늘날 네게 명한 이 명령은 …)",
              vmap.get((30, 11), {}).get("ko") == "내가 오늘날 네게 명한 이 명령은 네게 어려운 것도 아니요 먼 것도 아니라",
              str(vmap.get((30, 11), {}).get("ko"))[:60])
        check("30:20 Korean text (last verse of chapter 30 / last verse of the loaded batches)",
              vmap.get((30, 20), {}).get("ko") == "네 하나님 여호와를 사랑하고 그 말씀을 순종하며 또 그에게 부종하라 그는 네 생명이시요 네 장수시니 여호와께서 네 열조 아브라함과 이삭과 야곱에게 주리라고 맹세하신 땅에 네가 거하리라",
              str(vmap.get((30, 20), {}).get("ko"))[:60])
        check("30:20 WLC Hebrew text (לְאַֽהֲבָה֙ אֶת־יְהוָ֣ה … לָתֵ֥ת לָהֶֽם׃)",
              vmap.get((30, 20), {}).get("he") == "לְאַֽהֲבָה֙ אֶת־יְהוָ֣ה אֱלֹהֶ֔יךָ לִשְׁמֹ֥עַ בְּקֹל֖וֹ וּלְדָבְקָה־ב֑וֹ כִּ֣י ה֤וּא חַיֶּ֨יךָ֙ וְאֹ֣רֶךְ יָמֶ֔יךָ לָשֶׁ֣בֶת עַל־הָאֲדָמָ֗ה אֲשֶׁר֩ נִשְׁבַּ֨ע יְהוָ֧ה לַאֲבֹתֶ֛יךָ לְאַבְרָהָ֛ם לְיִצְחָ֥ק וּֽלְיַעֲקֹ֖ב לָתֵ֥ת לָהֶֽם׃",
              str(vmap.get((30, 20), {}).get("he")))
        check("chapter 30 has 20 slots / 19 KRV verses (omitted_ko_verses [10]), aligned 1:1 (no he_ref)",
              data["chapters"][29]["verse_count"] == 20 and data["chapters"][29]["ko_count"] == 19
              and data["chapters"][29]["omitted_ko_verses"] == [10]
              and not any("he_ref" in vmap[(30, v)] for v in range(1, 21)),
              str({k: data["chapters"][29][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
        check("chapters 21..30 have 23, 30, 25, 22, 19, 19, 26, 68, 29, 20 verse slots (281; KRV 280)",
              [c["verse_count"] for c in data["chapters"][20:30]] == [23, 30, 25, 22, 19, 19, 26, 68, 29, 20]
              and [c["ko_count"] for c in data["chapters"][20:30]] == [23, 30, 25, 22, 19, 19, 26, 68, 29, 19]
              and sum(c["verse_count"] for c in data["chapters"][20:30]) == 281,
              f"{[c['verse_count'] for c in data['chapters'][20:30]]} / ko {[c['ko_count'] for c in data['chapters'][20:30]]}")
        check("chapters 1..30: 836 slots · 833 KRV rows · 836 WLC verses, ko_omitted 3 (6:19, 15:5, 30:10), is_partial true, total 34",
              (loaded_n == 30 and total_slots == 836 and total_ko == 833 and total_he == 836
               and data["book"]["is_partial"] is True)
              or (loaded_n == 34 and sum(c["verse_count"] for c in data["chapters"][:30]) == 836
                  and sum(c["ko_count"] for c in data["chapters"][:30]) == 833
                  and sum(c["he_count"] for c in data["chapters"][:30]) == 836),
              f"{loaded_n} chapters, {total_slots} slots, ko {total_ko}, omitted {omitted_found}, partial={data['book']['is_partial']}")
        check("chapters 1..30 cumulative totals: 836 slots · 833 KRV rows · 836 WLC verses · ko_omitted 3 (6:19, 15:5, 30:10)",
              sum(c["verse_count"] for c in data["chapters"][:30]) == 836
              and sum(c["ko_count"] for c in data["chapters"][:30]) == 833
              and sum(c["he_count"] for c in data["chapters"][:30]) == 836
              and [r for r in omitted_found if r[0] <= 30] == [(6, 19), (15, 5), (30, 10)],
              f"{[sum(c[k] for c in data['chapters'][:30]) for k in ('verse_count', 'ko_count', 'he_count')]}")
        check("batch 3 state (loaded 30) keeps is_partial true and total_chapters 34",
              loaded_n == 34 or (data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 34), f"{loaded_n} / {data['book']['is_partial']}")
        check("chapters 21..30: 55 he_ref verses (22:30, 23:1..25, 29:1..29) + ketiv/qere 15 verses",
              sorted(ref for ref, x in vmap.items() if 21 <= ref[0] <= 30 and "he_ref" in x)
              == sorted([(22, 30)] + [(23, v) for v in range(1, 26)] + [(29, v) for v in range(1, 30)]),
              str(sorted(ref for ref, x in vmap.items() if 21 <= ref[0] <= 30 and "he_ref" in x)[:5]))

    if loaded_n >= 31:
        check("31:1 Korean text (모세가 가서 온 이스라엘에게 이 말씀을 베푸니라)",
              vmap.get((31, 1), {}).get("ko") == "모세가 가서 온 이스라엘에게 이 말씀을 베푸니라",
              str(vmap.get((31, 1), {}).get("ko"))[:60])
        check("31:1 WLC Hebrew text (וַיֵּ֖לֶךְ מֹשֶׁ֑ה ... אֶל־כָּל־יִשְׂרָאֵֽל׃)",
              vmap.get((31, 1), {}).get("he") == "וַיֵּ֖לֶךְ מֹשֶׁ֑ה וַיְדַבֵּ֛ר אֶת־הַדְּבָרִ֥ים הָאֵ֖לֶּה אֶל־כָּל־יִשְׂרָאֵֽל׃",
              str(vmap.get((31, 1), {}).get("he")))
        check("31:14 Korean text keeps 가까왔으니 (개역한글 표기; KLCCL은 가까웠으니)",
              vmap.get((31, 14), {}).get("ko", "").startswith("여호와께서 모세에게 이르시되 너의 죽을 기한이 가까왔으니")
              and vmap.get((31, 14), {}).get("ko", "").endswith("모세와 여호수아가 나아가서 회막에 서니"),
              str(vmap.get((31, 14), {}).get("ko"))[:60])
        check("31:30 Korean text (last verse of chapter 31)",
              vmap.get((31, 30), {}).get("ko") == "모세가 이스라엘 총회에게 이 노래의 말씀을 끝까지 읽어 들리니라",
              str(vmap.get((31, 30), {}).get("ko"))[:60])
        check("31:30 WLC Hebrew text (וַיְדַבֵּ֣ר מֹשֶׁ֗ה ... עַ֖ד תֻּמָּֽם׃)",
              vmap.get((31, 30), {}).get("he") == "וַיְדַבֵּ֣ר מֹשֶׁ֗ה בְּאָזְנֵי֙ כָּל־קְהַ֣ל יִשְׂרָאֵ֔ל אֶת־דִּבְרֵ֥י הַשִּׁירָ֖ה הַזֹּ֑את עַ֖ד תֻּמָּֽם׃",
              str(vmap.get((31, 30), {}).get("he")))
        check("chapter 31 has 30 verses, aligned 1:1 (no he_ref)",
              data["chapters"][30]["verse_count"] == 30 and data["chapters"][30]["ko_count"] == 30
              and not any("he_ref" in vmap[(31, v)] for v in range(1, 31)),
              str(data["chapters"][30]["verse_count"]))
    if loaded_n >= 32:
        check("32:1 Korean text (하늘이여 귀를 기울이라 내가 말하리라 땅은 내 입의 말을 들을찌어다)",
              vmap.get((32, 1), {}).get("ko") == "하늘이여 귀를 기울이라 내가 말하리라 땅은 내 입의 말을 들을찌어다",
              str(vmap.get((32, 1), {}).get("ko"))[:60])
        check("32:1 WLC Hebrew text (הַאֲזִ֥ינוּ הַשָּׁמַ֖יִם ... אִמְרֵי־פִֽי׃)",
              vmap.get((32, 1), {}).get("he") == "הַאֲזִ֥ינוּ הַשָּׁמַ֖יִם וַאֲדַבֵּ֑רָה וְתִשְׁמַ֥ע הָאָ֖רֶץ אִמְרֵי־פִֽי׃",
              str(vmap.get((32, 1), {}).get("he")))
        check("32:8 Korean text keeps comma (열국의 기업을 주실 때, 인종을 분정하실 때에)",
              vmap.get((32, 8), {}).get("ko") == "지극히 높으신 자가 열국의 기업을 주실 때, 인종을 분정하실 때에 이스라엘 자손의 수효대로 민족들의 경계를 정하셨도다",
              str(vmap.get((32, 8), {}).get("ko"))[:60])
        x3213 = vmap.get((32, 13), {})
        check("32:13 ketiv/qere: ketiv במותי, qere בָּ֣מֳתֵי kept",
              x3213.get("ketiv") == "במותי" and x3213.get("qere") == "בָּ֣מֳתֵי", str(x3213)[:220])
        check("32:13 he carries qere reading (בָּ֣מֳתֵי) and not the ketiv",
              "בָּ֣מֳתֵי" in x3213.get("he", "") and "במותי" not in x3213.get("he", ""), x3213.get("he", ""))
        check("32:13 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x3213 and "절 번호 차이" not in x3213.get("he_note", ""), str(x3213.get("he_ref")))
        check("32:13 Korean text keeps comma (반석에서 꿀을, 굳은 반석에서 기름을 빨게 하시며)",
              x3213.get("ko") == "여호와께서 그로 땅의 높은 곳을 타고 다니게 하시며 밭의 소산을 먹게 하시며 반석에서 꿀을, 굳은 반석에서 기름을 빨게 하시며",
              str(x3213.get("ko"))[:60])
        check("32:13 WLC Hebrew text (יַרְכִּבֵ֨הוּ֙ עַל־בָּ֣מֳתֵי ... מֵחַלְמִ֥ישׁ צֽוּר׃)",
              x3213.get("he") == "יַרְכִּבֵ֨הוּ֙ עַל־בָּ֣מֳתֵי אָ֔רֶץ וַיֹּאכַ֖ל תְּנוּבֹ֣ת שָׂדָ֑י וַיֵּנִקֵ֤הֽוּ דְבַשׁ֙ מִסֶּ֔לַע וְשֶׁ֖מֶן מֵחַלְמִ֥ישׁ צֽוּר׃",
              str(x3213.get("he")))
        check("32:43 Korean text + WLC Hebrew text (하나님이 열방을 기뻐하심)",
              vmap.get((32, 43), {}).get("ko") == "너희 열방은 주의 백성과 즐거워하라 주께서 그 종들의 피를 갚으사 그 대적에게 보수하시고 자기 땅과 백성을 위하여 속죄하시리로다"
              and vmap.get((32, 43), {}).get("he") == "הַרְנִ֤ינוּ גוֹיִם֙ עַמּ֔וֹ כִּ֥י דַם־עֲבָדָ֖יו יִקּ֑וֹם וְנָקָם֙ יָשִׁ֣יב לְצָרָ֔יו וְכִפֶּ֥ר אַדְמָת֖וֹ עַמּֽוֹ׃",
              str(vmap.get((32, 43), {}).get("ko"))[:60])
        check("32:52 Korean text + WLC Hebrew text (last verse of chapter 32)",
              vmap.get((32, 52), {}).get("ko") == "내가 이스라엘 자손에게 주는 땅을 네가 바라보기는 하려니와 그리로 들어가지는 못하리라 하시니라"
              and vmap.get((32, 52), {}).get("he") == "כִּ֥י מִנֶּ֖גֶד תִּרְאֶ֣ה אֶת־הָאָ֑רֶץ וְשָׁ֨מָּה֙ לֹ֣א תָב֔וֹא אֶל־הָאָ֕רֶץ אֲשֶׁר־אֲנִ֥י נֹתֵ֖ן לִבְנֵ֥י יִשְׂרָאֵֽל׃",
              str(vmap.get((32, 52), {}).get("ko"))[:60])
        check("chapter 32 has 52 verses, aligned 1:1 (no he_ref)",
              data["chapters"][31]["verse_count"] == 52 and not any("he_ref" in vmap[(32, v)] for v in range(1, 53)),
              str(data["chapters"][31]["verse_count"]))
    if loaded_n >= 33:
        check("33:1 Korean text (하나님의 사람 모세가 죽기 전에 이스라엘 자손을 위하여 축복함이 이러하니라)",
              vmap.get((33, 1), {}).get("ko") == "하나님의 사람 모세가 죽기 전에 이스라엘 자손을 위하여 축복함이 이러하니라",
              str(vmap.get((33, 1), {}).get("ko"))[:60])
        check("33:1 WLC Hebrew text (וְזֹ֣את הַבְּרָכָ֗ה ... לִפְנֵ֖י מוֹתֽוֹ׃)",
              vmap.get((33, 1), {}).get("he") == "וְזֹ֣את הַבְּרָכָ֗ה אֲשֶׁ֨ר בֵּרַ֥ךְ מֹשֶׁ֛ה אִ֥ישׁ הָאֱלֹהִ֖ים אֶת־בְּנֵ֣י יִשְׂרָאֵ֑ל לִפְנֵ֖י מוֹתֽוֹ׃",
              str(vmap.get((33, 1), {}).get("he")))
        x332 = vmap.get((33, 2), {})
        check("33:2 ketiv/qere: ketiv אשדת, qere אֵ֥שׁ דָּ֖ת kept (two words)",
              x332.get("ketiv") == "אשדת" and x332.get("qere") == "אֵ֥שׁ דָּ֖ת", str(x332)[:240])
        check("33:2 he carries qere reading (אֵ֥שׁ דָּ֖ת) and not the ketiv",
              "אֵ֥שׁ דָּ֖ת" in x332.get("he", "") and "אשדת" not in x332.get("he", ""), x332.get("he", ""))
        check("33:2 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x332 and "절 번호 차이" not in x332.get("he_note", ""), str(x332.get("he_ref")))
        x339 = vmap.get((33, 9), {})
        check("33:9 ketiv/qere: ketiv בנו, qere בָּנָ֖יו kept",
              x339.get("ketiv") == "בנו" and x339.get("qere") == "בָּנָ֖יו", str(x339)[:220])
        check("33:9 he carries qere reading (בָּנָ֖יו) and not the ketiv",
              "בָּנָ֖יו" in x339.get("he", "") and "בנו" not in x339.get("he", ""), x339.get("he", ""))
        check("33:9 WLC Hebrew text (הָאֹמֵ֞ר לְאָבִ֤יו ... יִנְצֹֽרוּ׃)",
              x339.get("he") == "הָאֹמֵ֞ר לְאָבִ֤יו וּלְאִמּוֹ֙ לֹ֣א רְאִיתִ֔יו וְאֶת־אֶחָיו֙ לֹ֣א הִכִּ֔יר וְאֶת־בָּנָ֖יו לֹ֣א יָדָ֑ע כִּ֤י שָֽׁמְרוּ֙ אִמְרָתֶ֔ךָ וּבְרִֽיתְךָ֖ יִנְצֹֽרוּ׃",
              str(x339.get("he")))
        check("33:10 Korean text keeps comma (주의 법도를 야곱에게, 주의 율법을 이스라엘에게)",
              vmap.get((33, 10), {}).get("ko") == "주의 법도를 야곱에게, 주의 율법을 이스라엘에게 가르치며 주 앞에 분향하고 온전한 번제를 주의 단 위에 드리리로다",
              str(vmap.get((33, 10), {}).get("ko"))[:60])
        check("33:16 Korean text keeps comma (복이 요셉의 머리에, 그 형제 중 구별한 자의 정수리에)",
              "," in vmap.get((33, 16), {}).get("ko", "") and "머리에," in vmap.get((33, 16), {}).get("ko", ""),
              str(vmap.get((33, 16), {}).get("ko"))[:60])
        check("33:19 Korean text keeps comma (바다의 풍부한 것, 모래에 감춰진 보배)",
              "," in vmap.get((33, 19), {}).get("ko", "") and "풍부한 것," in vmap.get((33, 19), {}).get("ko", ""),
              str(vmap.get((33, 19), {}).get("ko"))[:60])
        check("33:29 Korean text (last verse of chapter 33)",
              vmap.get((33, 29), {}).get("ko") == "이스라엘이여 너는 행복자로다 여호와의 구원을 너 같이 얻은 백성이 누구뇨 그는 너를 돕는 방패시요 너의 영광의 칼이시로다 네 대적이 네게 복종하리니 네가 그들의 높은 곳을 밟으리로다",
              str(vmap.get((33, 29), {}).get("ko"))[:60])
        check("chapter 33 has 29 verses, aligned 1:1 (no he_ref)",
              data["chapters"][32]["verse_count"] == 29 and not any("he_ref" in vmap[(33, v)] for v in range(1, 30)),
              str(data["chapters"][32]["verse_count"]))
    if loaded_n >= 34:
        check("34:1 Korean text (모세가 모압 평지에서 느보산에 올라 ... 길르앗 온 땅을 단까지 보이시고)",
              vmap.get((34, 1), {}).get("ko") == "모세가 모압 평지에서 느보산에 올라 여리고 맞은편 비스가산 꼭대기에 이르매 여호와께서 길르앗 온 땅을 단까지 보이시고",
              str(vmap.get((34, 1), {}).get("ko"))[:60])
        check("34:1 WLC Hebrew text (וַיַּ֨עַל מֹשֶׁ֜ה ... עַד־דָּֽן׃)",
              vmap.get((34, 1), {}).get("he") == "וַיַּ֨עַל מֹשֶׁ֜ה מֵֽעַרְבֹ֤ת מוֹאָב֙ אֶל־הַ֣ר נְב֔וֹ רֹ֚אשׁ הַפִּסְגָּ֔ה אֲשֶׁ֖ר עַל־פְּנֵ֣י יְרֵח֑וֹ וַיַּרְאֵ֨הוּ יְהוָ֧ה אֶת־כָּל־הָאָ֛רֶץ אֶת־הַגִּלְעָ֖ד עַד־דָּֽן׃",
              str(vmap.get((34, 1), {}).get("he")))
        check("34:12 Korean text + WLC Hebrew text (last verse of chapter 34 / whole book)",
              vmap.get((34, 12), {}).get("ko") == "모든 큰 권능과 위엄을 행하게 하시매 온 이스라엘 목전에서 그것을 행한 자더라"
              and vmap.get((34, 12), {}).get("he") == "וּלְכֹל֙ הַיָּ֣ד הַחֲזָקָ֔ה וּלְכֹ֖ל הַמּוֹרָ֣א הַגָּד֑וֹל אֲשֶׁר֙ עָשָׂ֣ה מֹשֶׁ֔ה לְעֵינֵ֖י כָּל־יִשְׂרָאֵֽל׃",
              str(vmap.get((34, 12), {}).get("ko"))[:60])
        check("chapter 34 has 12 verses, aligned 1:1 (no he_ref)",
              data["chapters"][33]["verse_count"] == 12 and data["chapters"][33]["ko_count"] == 12
              and not any("he_ref" in vmap[(34, v)] for v in range(1, 13)),
              str(data["chapters"][33]["verse_count"]))
        check("chapters 31..34 have 30, 52, 29, 12 verse slots (123; KRV 123 · WLC 123)",
              [c["verse_count"] for c in data["chapters"][30:34]] == [30, 52, 29, 12]
              and [c["ko_count"] for c in data["chapters"][30:34]] == [30, 52, 29, 12]
              and sum(c["verse_count"] for c in data["chapters"][30:34]) == 123
              and sum(c["ko_count"] for c in data["chapters"][30:34]) == 123,
              f"{[c['verse_count'] for c in data['chapters'][30:34]]} / ko {[c['ko_count'] for c in data['chapters'][30:34]]}")
        check("chapters 31..34 aligned 1:1 with WLC (no he_ref); 74 he_ref verses in the whole book",
              not any("he_ref" in x for c in data["chapters"][30:34] for x in c["verses"])
              and len([r for r, x in vmap.items() if "he_ref" in x]) == 74,
              str(len([r for r, x in vmap.items() if "he_ref" in x])))
        check("chapters 31..34: 3 ketiv/qere verses (32:13, 33:2, 33:9); 23 ketiv/qere verses in the whole book",
              sorted(r for r, x in vmap.items() if 31 <= r[0] <= 34 and ("ketiv" in x or "qere" in x))
              == [(32, 13), (33, 2), (33, 9)]
              and len([r for r, x in vmap.items() if "ketiv" in x or "qere" in x]) == 23,
              str(sorted(r for r, x in vmap.items() if 31 <= r[0] <= 34 and ("ketiv" in x or "qere" in x))))
        check("chapters 31..34: no parenthesis, 9 comma verses (32:8·10·13·17·25·38 · 33:10·16·19), no bracket/ellipsis/낫표",
              sorted(r for r, x in vmap.items() if 31 <= r[0] <= 34 and isinstance(x.get("ko"), str) and "," in x["ko"])
              == [(32, 8), (32, 10), (32, 13), (32, 17), (32, 25), (32, 38), (33, 10), (33, 16), (33, 19)]
              and not any("(" in (x.get("ko") or "") or ")" in (x.get("ko") or "")
                          for c in data["chapters"][30:34] for x in c["verses"]),
              str(sorted(r for r, x in vmap.items() if 31 <= r[0] <= 34 and isinstance(x.get("ko"), str) and "," in x["ko"])))
        check("chapters 31..34: 123/123 verses end with sof pasuq · paseq 8 verses · maqqef 88 verses",
              sum(1 for c in data["chapters"][30:34] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 123
              and sum(1 for c in data["chapters"][30:34] for x in c["verses"] if PASEQ in x["he"]) == 8
              and sum(1 for c in data["chapters"][30:34] for x in c["verses"] if MAQQEF in x["he"]) == 88,
              f"sof {sum(1 for c in data['chapters'][30:34] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][30:34] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][30:34] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..34: 959 slots · 956 KRV rows · 959 WLC verses, ko_omitted 3 (6:19, 15:5, 30:10), is_partial false, total 34",
              loaded_n == 34 and total_slots == 959 and total_ko == 956 and total_he == 959
              and omitted_found == [(6, 19), (15, 5), (30, 10)] and data["book"]["is_partial"] is False
              and data["book"]["total_chapters"] == 34
              and data["counts"] == {"chapters": 34, "verse_slots": 959, "ko_verses": 956, "he_verses": 959,
                                    "ko_omitted": [{"chapter": 6, "verse": 19}, {"chapter": 15, "verse": 5}, {"chapter": 30, "verse": 10}]},
              f"{loaded_n} chapters, {total_slots} slots, ko {total_ko}, he {total_he}, omitted {omitted_found}, partial={data['book']['is_partial']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (2:33, 5:10, 7:9, 8:2; +13:15; +15 in 21..30; +3 in 31..34 — 23 through chapter 34)", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded Deuteronomy chapters match expected (6:19; +15:5 through chapter 20; +30:10 through chapter 34)",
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
