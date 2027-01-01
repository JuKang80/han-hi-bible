#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 1 Samuel sequential data (data/books/1sa.json).

Final (batch 3) state: chapters 1..31 complete (is_partial false, total_chapters
31, 809 slots, whole-book WLC 811 verses). The book was added in three batches
(10 · 20 · 31); this file audits the complete published state.

Checks (exit non-zero on any failure):
  1. index.json 1SA entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 31, total_chapters 31, is_partial false)
     + 1sa.json structure, chapters 1..N, contiguous verse numbers; GEN first,
     EXO second, LEV third, NUM fourth, DEU fifth, JOS sixth, JDG seventh,
     RUT eighth (unchanged), 1SA ninth (after RUT, before the New Testament)
     and the 27 NT entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 1 Samuel has no omission in 1..31 (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) except the pinned WLC 4.20
     exception 6:19 (808/809 slots in chapters 1..31; whole book 810/811).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 809 1 Samuel rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 1Sam.xml (openscriptures/morphhb, when --wlc is given) under the
     versification-aware slot → WLC mapping below. Every WLC verse 1..31 is
     used once across the 809 slots (WLC 811 verses: 20:42 and 30:30 are
     joined two-verse slots).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (1..10: 233 slots · KRV 233 · WLC 233;
     11..20: 327 · 327 · 327; 21..31: 249 slots · KRV 249 · WLC 251; whole
     book: 809 slots = KRV 809 rows, WLC 811 verses mapped exactly once).
  8. The comma verses (2:35, 12:13, 22:7, 28:6, 28:15, 30:12) and parentheses
     (6:19, 9:9, 30:5) are kept verbatim; 1 Samuel 1..31 has no square
     brackets, 낫표 or ellipsis.
  9. Ketiv/qere: chapters 1..31 have sixty-three verses (seventy pairs) —
     1..10 seventeen verses (eighteen pairs): 2:3, 2:9, 2:10 (two pairs), 2:16,
     3:2, 4:13, 5:6, 5:9, 5:12, 6:4, 6:5, 7:9, 8:3, 9:1 (ketiv phrase מבן ימין),
     9:26, 10:7, 10:21; 11..20 twenty-two verses (twenty-four pairs; 14:32 and
     19:23 two pairs each): 11:6, 11:9, 12:10, 13:8, 13:19, 14:27, 14:32, 15:16,
     17:7, 17:23, 18:1, 18:6, 18:7, 18:9, 19:18, 19:19, 19:22, 19:23, 20:1,
     20:2 (ketiv phrase לו עשה), 20:24, 20:38; 21..31 twenty-four verses
     (twenty-eight pairs; 21:11, 22:18 and 25:18 two pairs each; slot refs):
     21:11 (ketiv phrase באלפו ברבבתו — two pairs), 21:13, 22:13, 22:15, 22:17,
     22:18, 22:22, 23:5, 24:4, 24:8, 24:18, 25:3, 25:18, 25:34, 26:5, 26:7,
     26:11, 26:16, 26:22, 27:4, 27:8, 28:8, 29:5, 30:6. No qere-only verse and
     no ketiv-only verse in 1..31. `he` carries the qere reading and the verse
     keeps ketiv, qere and he_note fields.
 10. Versification (KRV slot → WLC verse(s), 40 he_ref verses in 1..31):
     - 개역한글 20:42    = WLC 20:42 + WLC 21:1    ("20:42+21:1"; batch 3
       reconciles the previously 1:1-published 20:42 — 개역한글 20:42 끝구절
       "다윗은 일어나 떠나고 요나단은 성으로 들어오니라" = WLC 21:1)
     - 개역한글 21:1..15 = WLC 21:2..16           (15 verses)
     - 개역한글 23:29    = WLC 24:1               (1 verse)
     - 개역한글 24:1..22 = WLC 24:2..23           (22 verses)
     - 개역한글 30:30    = WLC 30:30 + WLC 30:31  ("30:30+30:31")
     All other verses 1..31 are aligned 1:1 (no he_ref).
 11. Special marks (WLC 4.20 1 Samuel 1..31):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4) anywhere
       in chapters 1..31;
     - no large/small letters and no suspended letter anywhere in 1 Samuel;
     - paseq / maqqef presence by 개역한글 slot chapter as pinned (1..31, after
       the batch-3 mapping):
       paseq  2, 3, 1, 1, 2, 3, 4, 0, 5, 2, 1, 4, 2, 6, 0, 2, 5, 3, 1, 7,
              1, 3, 0, 2, 8, 5, 1, 1, 1, 2, 2   (80)
       maqqef 25, 34, 20, 18, 11, 20, 17, 21, 24, 24, 15, 22, 18, 42, 31, 20,
              51, 24, 22, 41, 14, 22, 26, 19, 40, 24, 11, 23, 11, 27, 12 (729;
              23:29=WLC 24:1 moves one maqqef verse from ch24 to ch23, and
              30:30=WLC 30:30+30:31 joins two maqqef verses into one slot);
     - no-sof-pasuq exception: 6:19 (the only one in the whole book).

Usage:
  python3 scripts/verify_1sa_data.py \\
      --data data/books/1sa.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Sam.xml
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
EXPECTED_WLC_1SA_SHA256 = "960432732c22286b82d80b6b25af8d10dc5f2e82a4e5e48b2e3a1b1eea17f3cb"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 811
EXPECTED_KRV_VERSES = 809
TOTAL_CHAPTERS = 31
BATCH_CHAPTERS = 31
BATCH_BOUNDARIES = (10, 20, 31)
# WLC 1Sam.xml chapter verse counts for all 31 chapters (811 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    16, 23, 28, 23, 44, 25, 12, 25, 11, 31, 13,
]
# KRV 1961 chapter verse counts (pinned sqlite has 809 rows; 1..20 match WLC 1:1).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13,
]

# WLC 4.20 1 Samuel: 6:19 is the single verse without sof pasuq (810/811 with).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(6, 19)]

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


# WLC verses joined into a single 개역한글 slot with another WLC verse:
#   20:42 = WLC 20:42 + WLC 21:1 (batch 3 reconciles the 1:1-published 20:42)
#   30:30 = WLC 30:30 + WLC 30:31
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (20, 42): ((20, 42), (21, 1)),
    (30, 30): ((30, 30), (30, 31)),
}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = {(21, 1), (30, 31)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..20 are aligned 1:1 with WLC except 개역한글 20:42, which absorbs
    WLC 21:1 ("20:42+21:1").
    Chapters 21..31: 21:1..15 = WLC 21:2..16; 23:29 = WLC 24:1; 24:1..22 =
    WLC 24:2..23; 30:30 = WLC 30:30 + WLC 30:31. Chapters 22, 25..29, 31 and
    30:1..29 are aligned 1:1.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]
    if ch == 21:
        return ((21, v + 1),)
    if ch == 23 and v == 29:
        return ((24, 1),)
    if ch == 24:
        return ((24, v + 1),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (1..31: 40 verses): 20:42 (WLC 20:42+21:1),
# 21:1..15 (WLC 21:2..16), 23:29 (WLC 24:1), 24:1..22 (WLC 24:2..23) and
# 30:30 (WLC 30:30+30:31).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 1 Samuel 1..31 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 63 verses / 70 pairs
# (1..10: 17/18; 11..20: 22/24; 21..31: 24/28 — slots 21:11·21:13·24:4·
# 24:8·24:18 carry WLC 21:12·21:14·24:5·24:9·24:19).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 3): [("ולא", "וְל֥וֹ")],
    (2, 9): [("חסידו", "חֲסִידָיו֙")],
    (2, 10): [("מריבו", "מְרִיבָ֗יו"), ("עלו", "עָלָיו֙")],
    (2, 16): [("לו", "לֹא֙")],
    (3, 2): [("ועינו", "וְעֵינָיו֙")],
    (4, 13): [("יך", "יַ֥ד")],
    (5, 6): [("בעפלים", "בַּטְּחֹרִ֔ים")],
    (5, 9): [("עפלים", "טְחֹרִֽים")],
    (5, 12): [("בעפלים", "בַּטְּחֹרִ֑ים")],
    (6, 4): [("עפלי", "טְחֹרֵ֣י")],
    (6, 5): [("עפליכם", "טְחֹרֵיכֶ֜ם")],
    (7, 9): [("ויעלה", "וַיַּעֲלֵ֧הוּ")],
    (8, 3): [("בדרכו", "בִּדְרָכָ֔יו")],
    (9, 1): [("מבן ימין", "מִבִּנְיָמִ֗ין")],
    (9, 26): [("הגג", "הַגָּ֣גָה")],
    (10, 7): [("תבאינה", "תָבֹ֛אנָה")],
    (10, 21): [("למשפחתו", "לְמִשְׁפְּחֹתָ֔יו")],
    # chapters 11..20: twenty-two verses, twenty-four pairs
    # (14:32 and 19:23 have two pairs each)
    (11, 6): [("בשמעו", "כְּשָׁמְע֖וֹ")],
    (11, 9): [("בחם", "כְּחֹ֣ם")],
    (12, 10): [("ויאמר", "וַיֹּאמְר֣וּ")],
    (13, 8): [("וייחל", "וַיּ֣וֹחֶל")],
    (13, 19): [("אמר", "אָמְר֣וּ")],
    (14, 27): [("ותראנה", "וַתָּאֹ֖רְנָה")],
    (14, 32): [("ויעש", "וַיַּ֤עַט"), ("שלל", "הַשָּׁלָ֔ל")],
    (15, 16): [("ויאמרו", "וַיֹּ֥אמֶר")],
    (17, 7): [("וחץ", "וְעֵ֣ץ")],
    (17, 23): [("ממערות", "מִמַּעַרְכ֣וֹת")],
    (18, 1): [("ויאהבו", "וַיֶּאֱהָבֵ֥הוּ")],
    (18, 6): [("לשור", "לָשִׁ֣יר")],
    (18, 7): [("באלפו", "בַּאֲלָפָ֔יו")],
    (18, 9): [("עון", "עוֹיֵ֣ן")],
    (19, 18): [("בנוית", "בְּנָֽיוֹת")],
    (19, 19): [("בנוית", "בְּנָי֖וֹת")],
    (19, 22): [("בנוית", "בְּנָי֥וֹת")],
    (19, 23): [("נוית", "נָי֖וֹת"), ("בנוית", "בְּנָי֥וֹת")],
    (20, 1): [("מנוות", "מִנָּי֖וֹת")],
    (20, 2): [("לו עשה", "לֹֽא־יַעֲשֶׂ֨ה")],
    (20, 24): [("על", "אֶל")],
    (20, 38): [("החצי", "הַ֣חִצִּ֔ים")],
    # chapters 21..31: twenty-four verses, twenty-eight pairs (slot refs;
    # 21:11·22:18·25:18 have two pairs each)
    (21, 11): [("באלפו", "בַּאֲלָפָ֔יו"), ("ברבבתו", "בְּרִבְבֹתָֽיו")],
    (21, 13): [("ויתו", "וַיְתָיו֙")],
    (22, 13): [("אלו", "אֵלָיו֙")],
    (22, 15): [("לשאול", "לִשְׁאָל")],
    (22, 17): [("אזנו", "אָזְנִ֑י")],
    (22, 18): [("לדויג", "לְדוֹאֵ֔ג"), ("דויג", "דּוֹאֵ֣ג")],
    (22, 22): [("דויג", "דּוֹאֵ֣ג")],
    (23, 5): [("ואנשו", "וַאֲנָשָׁ֨יו")],
    (24, 4): [("איביך", "אֹֽיִבְךָ֙")],
    (24, 8): [("מן המערה", "מֵֽהַמְּעָרָ֔ה")],
    (24, 18): [("ואת", "וְאַתָּה֙")],
    (25, 3): [("כלבו", "כָלִבִּֽי")],
    (25, 18): [("אבוגיל", "אֲבִיגַ֡יִל"), ("עשוות", "עֲשׂוּיֹת֙")],
    (25, 34): [("ותבאתי", "וַתָּבֹאת֙")],
    (26, 5): [("סביבתו", "סְבִיבֹתָֽיו")],
    (26, 7): [("מראשתו", "מְרַאֲשֹׁתָ֑יו"), ("סביבתו", "סְבִיבֹתָֽיו")],
    (26, 11): [("מראשתו", "מְרַאֲשֹׁתָ֛יו")],
    (26, 16): [("מראשתו", "מְרַאֲשֹׁתָֽיו")],
    (26, 22): [("החנית", "חֲנִ֣ית")],
    (27, 4): [("יוסף", "יָסַ֥ף")],
    (27, 8): [("והגרזי", "וְהַגִּזְרִ֖י")],
    (28, 8): [("קסומי", "קָֽסֳמִי")],
    (29, 5): [("ברבבתו", "בְּרִבְבֹתָֽיו")],
    (30, 6): [("בנו", "בָּנָ֣יו")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(6, 19), (9, 9), (30, 5)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(2, 35), (12, 13), (22, 7), (28, 6), (28, 15), (30, 12)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC 1Sam.xml, 1..31).
EXPECTED_PASEQ_BY_CHAPTER = [2, 3, 1, 1, 2, 3, 4, 0, 5, 2, 1, 4, 2, 6, 0, 2, 5, 3, 1, 7, 1, 3, 0, 2, 8, 5, 1, 1, 1, 2, 2]
EXPECTED_MAQQEF_BY_CHAPTER = [25, 34, 20, 18, 11, 20, 17, 21, 24, 24, 15, 22, 18, 42, 31, 20, 51, 24, 22, 41, 14, 22, 26, 19, 40, 24, 11, 23, 11, 27, 12]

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
    """Reading text only (qere at the ketiv slot), same rules as build_1sa_data.py."""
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
    ap.add_argument("--data", default="data/books/1sa.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/1Sam.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in 1 Samuel
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in 1 Samuel
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    sa_entries = [b for b in entries if b.get("code") == "1SA" or b.get("slug") == "1sa"]
    check("index has exactly one 1SA entry", len(sa_entries) == 1, str(len(sa_entries)))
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
        check("DEU stays the fifth entry (after NUM, before JOS/1SA/NT)",
              len(entries) > 4 and entries[4] == EXPECTED_DEU_ENTRY,
              str(entries[4] if len(entries) > 4 else None))
        check("JOS stays the sixth entry (after DEU, before 1SA/NT)",
              len(entries) > 5 and entries[5] == EXPECTED_JOS_ENTRY,
              str(entries[5] if len(entries) > 5 else None))
        check("JDG is the seventh entry (after JOS, before RUT/1SA/NT)", len(entries) > 6 and entries[6].get("slug") == "jdg",
              str(entries[6].get("slug") if len(entries) > 6 else None))
        check("RUT is the eighth entry (after JDG, before 1SA/NT) and unchanged", len(entries) > 7 and entries[7] == EXPECTED_RUT_ENTRY,
              str(entries[7] if len(entries) > 7 else None))
        check("1SA is the ninth entry (after RUT, before NT)", len(entries) > 8 and entries[8].get("slug") == "1sa",
              str(entries[8].get("slug") if len(entries) > 8 else None))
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
        check("index 1SA path", entry.get("path") == "data/books/1sa.json")
        check("index 1SA slug", entry.get("slug") == "1sa")
        check("index 1SA name", entry.get("name") == "사무엘상")
        check("index 1SA name_en", entry.get("name_en") == "1 Samuel")
        check("index 1SA testament OT", entry.get("testament") == "OT")
        check("index 1SA chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 1SA total_chapters == 31", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 1SA is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 1SA editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 1SA he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 1SA verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 1SA ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 1SA he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 1SA", data["book"]["code"] == "1SA")
    check("book slug 1sa", data["book"]["slug"] == "1sa")
    check("book name 사무엘상", data["book"]["name"] == "사무엘상")
    check("book name_en 1 Samuel", data["book"].get("name_en") == "1 Samuel")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 31", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20 partial · 31 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20, false for 31)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='1SA'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 1Sam.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_1SA_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="1Sam"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
          not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] <= 10][:5]))
    check("verse-number differences only in chapters 20, 21, 23, 24, 30",
          not any(c not in (20, 21, 23, 24, 30) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (20, 21, 23, 24, 30)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (1 Samuel: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 1 Samuel has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 1 Samuel 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 1 Samuel)",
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
        check("sqlite 1SA rows == 809", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 1Sam.xml (reading text, versification-aware mapping)", he_mismatch == 0, str(he_mismatch))
        check("1Sam.xml WLC verses == 811", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 1Sam 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 1 Samuel 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 1 Samuel 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 1 Samuel 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_1sa = json.dumps(data, ensure_ascii=False)
    check("1sa.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_1sa and '\"badge\":\"번역본\"' not in raw_1sa)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_1SA_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("1sa.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 27), (1, 28),
        (2, 1), (2, 3), (2, 10), (2, 16), (2, 35), (2, 36),
        (3, 1), (3, 2), (3, 21), (4, 1), (4, 13), (4, 22),
        (5, 6), (5, 9), (5, 12), (6, 4), (6, 5), (6, 19), (6, 21),
        (7, 9), (7, 17), (8, 3), (8, 22), (9, 1), (9, 9), (9, 26), (9, 27),
        (10, 1), (10, 7), (10, 21), (10, 27),
        (11, 1), (11, 6), (11, 9), (11, 15), (12, 1), (12, 10), (12, 13), (12, 25),
        (13, 1), (13, 8), (13, 19), (13, 23), (14, 1), (14, 27), (14, 32), (14, 52),
        (15, 1), (15, 16), (15, 35), (16, 1), (16, 23), (17, 1), (17, 7), (17, 23), (17, 58),
        (18, 1), (18, 6), (18, 7), (18, 9), (18, 30), (19, 1), (19, 18), (19, 22), (19, 23), (19, 24),
        (20, 1), (20, 2), (20, 24), (20, 38), (20, 42),
        (21, 1), (21, 11), (21, 15), (22, 1), (22, 7), (22, 18), (22, 23),
        (23, 1), (23, 5), (23, 29), (24, 1), (24, 4), (24, 8), (24, 18), (24, 22),
        (25, 1), (25, 18), (25, 44), (26, 7), (26, 25), (27, 4), (27, 12),
        (28, 8), (28, 15), (28, 25), (29, 5), (29, 11),
        (30, 5), (30, 6), (30, 12), (30, 30), (31, 1), (31, 13),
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
    check("bracketed verses in loaded 1 Samuel chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded 1 Samuel chapters match expected (6:19, 9:9)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (2:35, 12:13)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded 1 Samuel chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 1 Samuel chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse — 에브라임 산지 라마다임소빔에 …)",
              vmap.get((1, 1), {}).get("ko") == "에브라임 산지 라마다임소빔에 에브라임 사람 엘가나라 하는 자가 있으니 그는 여로함의 아들이요 엘리후의 손자요 도후의 증손이요 숩의 현손이더라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיְהִי֩ אִ֨ישׁ אֶחָ֜ד … אֶפְרָתִֽי׃)",
              vmap.get((1, 1), {}).get("he") == "וַיְהִי֩ אִ֨ישׁ אֶחָ֜ד מִן־הָרָמָתַ֛יִם צוֹפִ֖ים מֵהַ֣ר אֶפְרָ֑יִם וּשְׁמ֡וֹ אֶ֠לְקָנָה בֶּן־יְרֹחָ֧ם בֶּן־אֱלִיה֛וּא בֶּן־תֹּ֥חוּ בֶן־צ֖וּף אֶפְרָתִֽי׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (그에게 두 아내가 있으니 하나의 이름은 한나요 …)",
              vmap.get((1, 2), {}).get("ko") == "그에게 두 아내가 있으니 하나의 이름은 한나요 하나의 이름은 브닌나라 브닌나는 자식이 있고 한나는 무자하더라",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:28 Korean text (last verse of chapter 1)",
              vmap.get((1, 28), {}).get("ko") == "그러므로 나도 그를 여호와께 드리되 그의 평생을 여호와께 드리나이다 하고 그 아이는 거기서 여호와께 경배하니라",
              str(vmap.get((1, 28), {}).get("ko")))
    if loaded_n >= 2:
        check("2:1 Korean text (한나가 기도하여 가로되 내 마음이 여호와를 인하여 즐거워하며 …)",
              vmap.get((2, 1), {}).get("ko", "").startswith("한나가 기도하여 가로되 내 마음이 여호와를 인하여 즐거워하며"),
              str(vmap.get((2, 1), {}).get("ko"))[:60])
        x23 = vmap.get((2, 3), {})
        check("2:3 ketiv/qere: ketiv ולא, qere וְל֥וֹ kept",
              x23.get("ketiv") == "ולא" and x23.get("qere") == "וְל֥וֹ", str(x23)[:200])
        check("2:3 he carries qere reading (וְל֥וֹ) and not the ketiv",
              "וְל֥וֹ" in x23.get("he", "") and "ולא" not in x23.get("he", ""), x23.get("he", ""))
        x210 = vmap.get((2, 10), {})
        check("2:10 ketiv/qere two pairs: ketiv מריבו עלו · qere מְרִיבָ֗יו עָלָיו֙ kept",
              x210.get("ketiv") == "מריבו עלו" and x210.get("qere") == "מְרִיבָ֗יו עָלָיו֙", str(x210)[:300])
        check("2:10 he carries both qere readings (מְרִיבָ֗יו … עָלָיו֙) and no ketiv",
              "מְרִיבָ֗יו" in x210.get("he", "") and "עָלָיו֙" in x210.get("he", "")
              and "מריבו" not in x210.get("he", "") and "עלו" not in x210.get("he", ""), x210.get("he", ""))
        check("2:35 Korean text keeps comma (내 마음, 내 뜻대로 행할 것이라 …)",
              vmap.get((2, 35), {}).get("ko") == "내가 나를 위하여 충실한 제사장을 일으키리니 그 사람은 내 마음, 내 뜻대로 행할 것이라 내가 그를 위하여 견고한 집을 세우리니 그가 나의 기름 부음을 받은 자 앞에서 영구히 행하리라",
              str(vmap.get((2, 35), {}).get("ko")))
        check("2:36 Korean text (last verse of chapter 2)",
              vmap.get((2, 36), {}).get("ko") == "네 집에 남은 사람이 각기 와서 은 한 조각과 떡 한 덩이를 위하여 그에게 엎드려 가로되 청하노니 내게 한 제사장의 직분을 맡겨 나로 떡 조각을 먹게 하소서 하리라 하셨다 하니라",
              str(vmap.get((2, 36), {}).get("ko"))[-50:])
        check("chapter 2 has 36 verses, aligned 1:1 (no he_ref), no omission",
              data["chapters"][1]["verse_count"] == 36 and data["chapters"][1]["ko_count"] == 36
              and data["chapters"][1]["omitted_ko_verses"] == [],
              str({k: data["chapters"][1][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    if loaded_n >= 3:
        x32 = vmap.get((3, 2), {})
        check("3:2 ketiv/qere: ketiv ועינו, qere וְעֵינָיו֙ kept",
              x32.get("ketiv") == "ועינו" and x32.get("qere") == "וְעֵינָיו֙", str(x32)[:200])
        check("3:2 he carries qere reading (וְעֵינָיו֙) and not the ketiv",
              "וְעֵינָיו֙" in x32.get("he", "") and "ועינו" not in x32.get("he", ""), x32.get("he", ""))
        check("3:21 Korean text (last verse of chapter 3)",
              vmap.get((3, 21), {}).get("ko") == "여호와께서 실로에서 다시 나타나시되 여호와께서 실로에서 여호와의 말씀으로 사무엘에게 자기를 나타내시니",
              str(vmap.get((3, 21), {}).get("ko")))
        check("chapter 3 has 21 verses, aligned 1:1 (no he_ref)", data["chapters"][2]["verse_count"] == 21)
    if loaded_n >= 4:
        x413 = vmap.get((4, 13), {})
        check("4:13 ketiv/qere: ketiv יך, qere יַ֥ד kept",
              x413.get("ketiv") == "יך" and x413.get("qere") == "יַ֥ד", str(x413)[:200])
        check("4:13 he carries qere reading (יַ֥ד) and not the ketiv",
              "יַ֥ד" in x413.get("he", "") and "יך" not in x413.get("he", ""), x413.get("he", ""))
        check("4:22 Korean text (last verse of chapter 4)",
              vmap.get((4, 22), {}).get("ko") == "또 이르기를 하나님의 궤를 빼앗겼으므로 영광이 이스라엘에서 떠났다 하였더라",
              str(vmap.get((4, 22), {}).get("ko")))
        check("chapter 4 has 22 verses, aligned 1:1 (no he_ref)", data["chapters"][3]["verse_count"] == 22)
    if loaded_n >= 5:
        x56 = vmap.get((5, 6), {})
        check("5:6 ketiv/qere: ketiv בעפלים, qere בַּטְּחֹרִ֔ים kept",
              x56.get("ketiv") == "בעפלים" and x56.get("qere") == "בַּטְּחֹרִ֔ים", str(x56)[:200])
        check("5:6 he carries qere reading (בַּטְּחֹרִ֔ים) and not the ketiv",
              "בַּטְּחֹרִ֔ים" in x56.get("he", "") and "בעפלים" not in x56.get("he", ""), x56.get("he", ""))
        check("chapter 5 has 12 verses, aligned 1:1 (no he_ref)", data["chapters"][4]["verse_count"] == 12)
    if loaded_n >= 6:
        x64 = vmap.get((6, 4), {})
        check("6:4 ketiv/qere: ketiv עפלי, qere טְחֹרֵ֣י kept",
              x64.get("ketiv") == "עפלי" and x64.get("qere") == "טְחֹרֵ֣י", str(x64)[:200])
        check("6:4 he carries qere reading (טְחֹרֵ֣י) and not the ketiv",
              "טְחֹרֵ֣י" in x64.get("he", "") and "עפלי" not in x64.get("he", ""), x64.get("he", ""))
        x65 = vmap.get((6, 5), {})
        check("6:5 ketiv/qere: ketiv עפליכם, qere טְחֹרֵיכֶ֜ם kept",
              x65.get("ketiv") == "עפליכם" and x65.get("qere") == "טְחֹרֵיכֶ֜ם", str(x65)[:200])
        check("6:5 he carries qere reading (טְחֹרֵיכֶ֜ם) and not the ketiv",
              "טְחֹרֵיכֶ֜ם" in x65.get("he", "") and "עפליכם" not in x65.get("he", ""), x65.get("he", ""))
        x619 = vmap.get((6, 19), {})
        check("6:19 Korean text keeps parentheses ((오만)칠십인 …)",
              "(오만)칠십인" in x619.get("ko", "")
              and x619.get("ko", "").startswith("벧세메스 사람들이 여호와의 궤를 들여다 본고로 그들을 치사 (오만)칠십인을 죽이신지라"),
              str(x619.get("ko", ""))[:80])
        check("6:19 is the pinned WLC sof-pasuq exception (he ends with גְדוֹלָֽה, no U+05C3)",
              x619.get("he", "").endswith("גְדוֹלָֽה") and not x619.get("he", "").endswith(SOF_PASUQ),
              repr(x619.get("he", "")[-20:]))
        check("6:21 Korean text (last verse of chapter 6)",
              vmap.get((6, 21), {}).get("ko") == "사자들을 기럇여아림 거민에게 보내어 가로되 블레셋 사람이 여호와의 궤를 도로 가져왔으니 너희는 내려와서 그것을 너희에게로 옮겨가라",
              str(vmap.get((6, 21), {}).get("ko"))[-50:])
        check("chapter 6 has 21 verses, aligned 1:1 (no he_ref)", data["chapters"][5]["verse_count"] == 21)
    if loaded_n >= 7:
        x79 = vmap.get((7, 9), {})
        check("7:9 ketiv/qere: ketiv ויעלה, qere וַיַּעֲלֵ֧הוּ kept",
              x79.get("ketiv") == "ויעלה" and x79.get("qere") == "וַיַּעֲלֵ֧הוּ", str(x79)[:200])
        check("7:9 he carries qere reading (וַיַּעֲלֵ֧הוּ) and not the ketiv",
              "וַיַּעֲלֵ֧הוּ" in x79.get("he", "") and "ויעלה" not in x79.get("he", ""), x79.get("he", ""))
        check("7:17 Korean text (last verse of chapter 7)",
              vmap.get((7, 17), {}).get("ko") == "라마로 돌아왔으니 이는 거기 자기 집이 있음이라 거기서도 이스라엘을 다스렸으며 또 거기 여호와를 위하여 단을 쌓았더라",
              str(vmap.get((7, 17), {}).get("ko"))[-50:])
        check("chapter 7 has 17 verses, aligned 1:1 (no he_ref)", data["chapters"][6]["verse_count"] == 17)
    if loaded_n >= 8:
        x83 = vmap.get((8, 3), {})
        check("8:3 ketiv/qere: ketiv בדרכו, qere בִּדְרָכָ֔יו kept",
              x83.get("ketiv") == "בדרכו" and x83.get("qere") == "בִּדְרָכָ֔יו", str(x83)[:200])
        check("8:3 he carries qere reading (בִּדְרָכָ֔יו) and not the ketiv",
              "בִּדְרָכָ֔יו" in x83.get("he", "") and "בדרכו" not in x83.get("he", ""), x83.get("he", ""))
        check("8:22 Korean text (last verse of chapter 8)",
              vmap.get((8, 22), {}).get("ko") == "여호와께서 사무엘에게 이르시되 그들의 말을 들어 왕을 세우라 하시니 사무엘이 이스라엘 사람들에게 이르되 너희는 각기 성읍으로 돌아가라 하니라",
              str(vmap.get((8, 22), {}).get("ko"))[-50:])
        check("chapter 8 has 22 verses, aligned 1:1 (no he_ref)", data["chapters"][7]["verse_count"] == 22)
    if loaded_n >= 9:
        x91 = vmap.get((9, 1), {})
        check("9:1 ketiv/qere phrase: ketiv מבן ימין, qere מִבִּנְיָמִ֗ין kept",
              x91.get("ketiv") == "מבן ימין" and x91.get("qere") == "מִבִּנְיָמִ֗ין", str(x91)[:250])
        check("9:1 he carries qere reading (מִבִּנְיָמִ֗ין) and not the ketiv phrase",
              "מִבִּנְיָמִ֗ין" in x91.get("he", "") and "מבן" not in x91.get("he", ""), x91.get("he", ""))
        check("9:9 Korean text keeps parentheses ((옛적 이스라엘에 … 일컬었더라))",
              vmap.get((9, 9), {}).get("ko") == "(옛적 이스라엘에 사람이 하나님께 가서 물으려 하면 말하기를 선견자에게로 가자 하였으니 지금 선지자라 하는 자를 옛적에는 선견자라 일컬었더라)",
              str(vmap.get((9, 9), {}).get("ko"))[:60])
        x926 = vmap.get((9, 26), {})
        check("9:26 ketiv/qere: ketiv הגג, qere הַגָּ֣גָה kept",
              x926.get("ketiv") == "הגג" and x926.get("qere") == "הַגָּ֣גָה", str(x926)[:200])
        check("9:26 he carries qere reading (הַגָּ֣גָה) and not the ketiv",
              "הַגָּ֣גָה" in x926.get("he", "") and "הגג" not in x926.get("he", ""), x926.get("he", ""))
        check("chapter 9 has 27 verses, aligned 1:1 (no he_ref)", data["chapters"][8]["verse_count"] == 27)
    if loaded_n >= 10:
        x107 = vmap.get((10, 7), {})
        check("10:7 ketiv/qere: ketiv תבאינה, qere תָבֹ֛אנָה kept",
              x107.get("ketiv") == "תבאינה" and x107.get("qere") == "תָבֹ֛אנָה", str(x107)[:200])
        check("10:7 he carries qere reading (תָבֹ֛אנה) and not the ketiv",
              "תָבֹ֛אנָה" in x107.get("he", "") and "תבאינה" not in x107.get("he", ""), x107.get("he", ""))
        x1021 = vmap.get((10, 21), {})
        check("10:21 ketiv/qere: ketiv למשפחתו, qere לְמִשְׁפְּחֹתָ֔יו kept",
              x1021.get("ketiv") == "למשפחתו" and x1021.get("qere") == "לְמִשְׁפְּחֹתָ֔יו", str(x1021)[:200])
        check("10:21 he carries qere reading (לְמִשְׁפְּחֹתָ֔יו) and not the ketiv",
              "לְמִשְׁפְּחֹתָ֔יו" in x1021.get("he", "") and "למשפחתו" not in x1021.get("he", ""), x1021.get("he", ""))
        check("10:27 Korean text (last verse of batch 1 — 어떤 비류는 가로되 …)",
              vmap.get((10, 27), {}).get("ko") == "어떤 비류는 가로되 이 사람이 어떻게 우리를 구원하겠느냐 하고 멸시하며 예물을 드리지 아니하니라 그러나 그는 잠잠하였더라",
              str(vmap.get((10, 27), {}).get("ko"))[-50:])
        check("10:27 WLC Hebrew text (last verse of batch 1 — וּבְנֵ֧י בְלִיַּ֣עַל … כְּמַחֲרִֽישׁ׃)",
              vmap.get((10, 27), {}).get("he") == "וּבְנֵ֧י בְלִיַּ֣עַל אָמְר֗וּ מַה־יֹּשִׁעֵ֨נוּ֙ זֶ֔ה וַיִּבְזֻ֕הוּ וְלֹֽא־הֵבִ֥יאוּ ל֖וֹ מִנְחָ֑ה וַיְהִ֖י כְּמַחֲרִֽישׁ׃",
              str(vmap.get((10, 27), {}).get("he"))[-60:])
        check("chapters 1..10 have 28, 36, 21, 22, 12, 21, 17, 22, 27, 27 verse slots (233; KRV 233)",
              [c["verse_count"] for c in data["chapters"][:10]] == [28, 36, 21, 22, 12, 21, 17, 22, 27, 27]
              and [c["ko_count"] for c in data["chapters"][:10]] == [28, 36, 21, 22, 12, 21, 17, 22, 27, 27]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 233
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 233,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("batch 1 chapters 1..10 intact (233 slots, 233 KRV, no omission; first batch; total_chapters 31)",
              [c["verse_count"] for c in data["chapters"][:10]] == [28, 36, 21, 22, 12, 21, 17, 22, 27, 27]
              and [c["ko_count"] for c in data["chapters"][:10]] == [28, 36, 21, 22, 12, 21, 17, 22, 27, 27]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 233
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["book"]["total_chapters"] == 31,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / loaded {loaded_n}")
        check("chapters 1..10: 17 ketiv/qere verses (2:3·2:9·2:10·2:16·3:2·4:13·5:6·5:9·5:12·6:4·6:5·7:9·8:3·9:1·9:26·10:7·10:21)",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == [(2, 3), (2, 9), (2, 10), (2, 16), (3, 2), (4, 13), (5, 6), (5, 9), (5, 12), (6, 4), (6, 5), (7, 9), (8, 3), (9, 1), (9, 26), (10, 7), (10, 21)],
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 232/233 verses end with sof pasuq (6:19 exception) · paseq 23 verses · maqqef 214 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 232
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 23
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 214,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10 totals: 233 slots · 233 KRV rows · 233 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 233
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 233
              and sum(c["he_count"] for c in data["chapters"][:10]) == 233
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]}")

    if loaded_n >= 20:
        b2 = data["chapters"][10:20]
        check("chapters 11..20 have 15, 25, 23, 52, 35, 23, 58, 30, 24, 42 verse slots (327; KRV 327)",
              [c["verse_count"] for c in b2] == [15, 25, 23, 52, 35, 23, 58, 30, 24, 42]
              and [c["ko_count"] for c in b2] == [15, 25, 23, 52, 35, 23, 58, 30, 24, 42]
              and [c["he_count"] for c in b2] == [15, 25, 23, 52, 35, 23, 58, 30, 24, 42]
              and sum(c["verse_count"] for c in b2) == 327
              and sum(c["ko_count"] for c in b2) == 327
              and sum(c["he_count"] for c in b2) == 327,
              f"{[c['verse_count'] for c in b2]} / {[c['ko_count'] for c in b2]}")
        check("chapters 11..20: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b2),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b2 if c["omitted_ko_verses"]]))
        check("chapters 11..20 aligned 1:1 with WLC except 20:42 (reconciled to WLC 20:42+21:1 in batch 3)",
              sorted(r for r in he_ref_found if 11 <= r[0] <= 20) == [(20, 42)],
              str(sorted(r for r in he_ref_found if 11 <= r[0] <= 20)))
        if loaded_n == 20:
            check("cumulative 1..20 state: 20 chapters, 560 slots, 560 KRV, 560 WLC, is_partial True, total_chapters 31",
                  loaded_n == 20 and total_slots == 560 and total_ko == 560 and total_he == 560
                  and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 31,
                  f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
                  f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("chapters 11..20: 327/327 verses end with sof pasuq · paseq 31 verses · maqqef 286 verses",
              sum(1 for c in b2 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 327
              and sum(1 for c in b2 for x in c["verses"] if PASEQ in x["he"]) == 31
              and sum(1 for c in b2 for x in c["verses"] if MAQQEF in x["he"]) == 286,
              f"sof {sum(1 for c in b2 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b2 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b2 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..20: 22 ketiv/qere verses (11:6·11:9·12:10·13:8·13:19·14:27·14:32·15:16·17:7·17:23·18:1·18:6·18:7·18:9·19:18·19:19·19:22·19:23·20:1·20:2·20:24·20:38)",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))
              == [(11, 6), (11, 9), (12, 10), (13, 8), (13, 19), (14, 27), (14, 32), (15, 16), (17, 7), (17, 23),
                  (18, 1), (18, 6), (18, 7), (18, 9), (19, 18), (19, 19), (19, 22), (19, 23), (20, 1), (20, 2), (20, 24), (20, 38)],
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..20 totals: 327 slots · 327 KRV rows · 327 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in b2) == 327
              and sum(c["ko_count"] for c in b2) == 327
              and sum(c["he_count"] for c in b2) == 327
              and all(c["omitted_ko_verses"] == [] for c in b2),
              f"{[c['verse_count'] for c in b2]}")

    if loaded_n >= 20:
        check("11:1 Korean text (암몬 사람 나하스가 올라와서 길르앗 야베스를 대하여 진 치매 …)",
              vmap.get((11, 1), {}).get("ko") == "암몬 사람 나하스가 올라와서 길르앗 야베스를 대하여 진 치매 야베스 모든 사람이 나하스에게 이르되 우리와 언약하자 그리하면 우리가 너를 섬기리라",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:15 Korean text (last verse of chapter 11: 모든 백성이 길갈로 가서 …)",
              vmap.get((11, 15), {}).get("ko") == "모든 백성이 길갈로 가서 거기서 여호와 앞에 사울로 왕을 삼고 거기서 여호와 앞에 화목제를 드리고 사울과 이스라엘 모든 사람이 거기서 크게 기뻐하니라",
              str(vmap.get((11, 15), {}).get("ko")))
        check("12:1 Korean text (사무엘이 온 이스라엘에게 이르되 보라 너희가 내게 한 말을 내가 다 듣고 …)",
              vmap.get((12, 1), {}).get("ko") == "사무엘이 온 이스라엘에게 이르되 보라 너희가 내게 한 말을 내가 다 듣고 너희 위에 왕을 세웠더니",
              str(vmap.get((12, 1), {}).get("ko")))
        check("12:13 Korean text keeps comma (… 너희의 구한 왕, 너희의 택한 왕을 보라 …)",
              vmap.get((12, 13), {}).get("ko") == "이제 너희의 구한 왕, 너희의 택한 왕을 보라 여호와께서 너희 위에 왕을 세우셨느니라",
              str(vmap.get((12, 13), {}).get("ko")))
        check("12:25 Korean text (last verse of chapter 12)",
              vmap.get((12, 25), {}).get("ko") == "만일 너희가 여전히 악을 행하면 너희와 너희 왕이 다 멸망하리라",
              str(vmap.get((12, 25), {}).get("ko")))
        check("13:1 Korean text (사울이 왕이 될 때에 사십세라 …)",
              vmap.get((13, 1), {}).get("ko") == "사울이 왕이 될 때에 사십세라 그가 이스라엘을 다스린지 이년에",
              str(vmap.get((13, 1), {}).get("ko")))
        x138 = vmap.get((13, 8), {})
        check("13:8 ketiv/qere: ketiv וייחל, qere וַיּ֣וֹחֶל kept",
              x138.get("ketiv") == "וייחל" and x138.get("qere") == "וַיּ֣וֹחֶל", str(x138)[:200])
        check("13:8 he carries qere reading (וַיּ֣וֹחֶל) and not the ketiv",
              "וַיּ֣וֹחֶל" in x138.get("he", "") and "וייחל" not in x138.get("he", ""), x138.get("he", ""))
        check("13:23 Korean text (last verse of chapter 13)",
              vmap.get((13, 23), {}).get("ko") == "블레셋 사람의 부대가 나와서 믹마스 어귀에 이르렀더라",
              str(vmap.get((13, 23), {}).get("ko")))
        check("14:1 Korean text (하루는 사울의 아들 요나단이 …)",
              vmap.get((14, 1), {}).get("ko", "").startswith("하루는 사울의 아들 요나단이 자기 병기를 든 소년에게 이르되"),
              str(vmap.get((14, 1), {}).get("ko"))[:60])
        x1432 = vmap.get((14, 32), {})
        check("14:32 ketiv/qere two pairs: ketiv ויעש שלל · qere וַיַּ֤עַט הַשָּׁלָ֔ל kept",
              x1432.get("ketiv") == "ויעש שלל" and x1432.get("qere") == "וַיַּ֤עַט הַשָּׁלָ֔ל", str(x1432)[:240])
        check("14:32 he carries both qere readings and not the ketiv",
              "וַיַּ֤עַט" in x1432.get("he", "") and "הַשָּׁלָ֔ל" in x1432.get("he", "")
              and "ויעש" not in x1432.get("he", "") and "שלל" not in x1432.get("he", ""), x1432.get("he", ""))
        check("14:52 Korean text (last verse of chapter 14)",
              vmap.get((14, 52), {}).get("ko") == "사울의 사는 날 동안에 블레셋 사람과 큰 싸움이 있었으므로 사울이 힘 있는 자나 용맹 있는 자를 보면 그들을 불러 모았더라",
              str(vmap.get((14, 52), {}).get("ko")))
        check("15:16 ketiv/qere: ketiv ויאמרו, qere וַיֹּ֥אמֶר kept",
              vmap.get((15, 16), {}).get("ketiv") == "ויאמרו" and vmap.get((15, 16), {}).get("qere") == "וַיֹּ֥אמֶר",
              str(vmap.get((15, 16), {}))[:200])
        check("15:35 Korean text (last verse of chapter 15)",
              vmap.get((15, 35), {}).get("ko") == "사무엘이 죽는 날까지 사울을 다시 가서 보지 아니하였으니 이는 그가 사울을 위하여 슬퍼함이었고 여호와께서는 사울로 이스라엘 왕 삼으신 것을 후회하셨더라",
              str(vmap.get((15, 35), {}).get("ko")))
        check("16:23 Korean text (last verse of chapter 16)",
              vmap.get((16, 23), {}).get("ko") == "하나님의 부리신 악신이 사울에게 이를 때에 다윗이 수금을 취하여 손으로 탄즉 사울이 상쾌하여 낫고 악신은 그에게서 떠나더라",
              str(vmap.get((16, 23), {}).get("ko")))
        x177 = vmap.get((17, 7), {})
        check("17:7 ketiv/qere: ketiv וחץ, qere וְעֵ֣ץ kept",
              x177.get("ketiv") == "וחץ" and x177.get("qere") == "וְעֵ֣ץ", str(x177)[:200])
        check("17:7 he carries qere reading (וְעֵ֣ץ) and not the ketiv",
              "וְעֵ֣ץ" in x177.get("he", "") and "וחץ" not in x177.get("he", ""), x177.get("he", ""))
        check("17:23 ketiv/qere: ketiv ממערות, qere מִמַּעַרְכ֣וֹת kept",
              vmap.get((17, 23), {}).get("ketiv") == "ממערות" and vmap.get((17, 23), {}).get("qere") == "מִמַּעַרְכ֣וֹת",
              str(vmap.get((17, 23), {}))[:200])
        check("17:58 Korean text (last verse of chapter 17)",
              vmap.get((17, 58), {}).get("ko") == "사울이 그에게 묻되 소년이여 누구의 아들이뇨 다윗이 대답하되 나는 주의 종 베들레헴 사람 이새의 아들이니이다",
              str(vmap.get((17, 58), {}).get("ko")))
        x181 = vmap.get((18, 1), {})
        check("18:1 ketiv/qere: ketiv ויאהבו, qere וַיֶּאֱהָבֵ֥הוּ kept",
              x181.get("ketiv") == "ויאהבו" and x181.get("qere") == "וַיֶּאֱהָבֵ֥הוּ", str(x181)[:200])
        check("18:1 he carries qere reading (וַיֶּאֱהָבֵ֥הוּ) and not the ketiv",
              "וַיֶּאֱהָבֵ֥הוּ" in x181.get("he", "") and "ויאהבו" not in x181.get("he", ""), x181.get("he", ""))
        check("18:9 ketiv/qere: ketiv עון, qere עוֹיֵ֣ן kept",
              vmap.get((18, 9), {}).get("ketiv") == "עון" and vmap.get((18, 9), {}).get("qere") == "עוֹיֵ֣ן",
              str(vmap.get((18, 9), {}))[:200])
        check("18:30 Korean text (last verse of chapter 18)",
              vmap.get((18, 30), {}).get("ko") == "블레셋 사람의 방백들이 나오면 그들의 나올 때마다 다윗이 사울의 모든 신하보다 더 지혜롭게 행하매 이에 그 이름이 심히 귀중히 되니라",
              str(vmap.get((18, 30), {}).get("ko")))
        x1918 = vmap.get((19, 18), {})
        check("19:18 ketiv/qere: ketiv בנוית, qere בְּנָֽיוֹת kept",
              x1918.get("ketiv") == "בנוית" and x1918.get("qere") == "בְּנָֽיוֹת", str(x1918)[:200])
        check("19:18 he carries qere reading (בְּנָֽיוֹת) and not the ketiv",
              "בְּנָֽיוֹת" in x1918.get("he", "") and "בנוית" not in x1918.get("he", ""), x1918.get("he", ""))
        x1923 = vmap.get((19, 23), {})
        check("19:23 ketiv/qere two pairs: ketiv נוית בנוית · qere נָי֖וֹת בְּנָי֥וֹת kept",
              x1923.get("ketiv") == "נוית בנוית" and x1923.get("qere") == "נָי֖וֹת בְּנָי֥וֹת", str(x1923)[:240])
        check("19:23 he carries both qere readings and not the ketiv",
              "נָי֖וֹת" in x1923.get("he", "") and "בְּנָי֥וֹת" in x1923.get("he", "")
              and "נוית" not in x1923.get("he", "") and "בנוית" not in x1923.get("he", ""), x1923.get("he", ""))
        check("19:24 Korean text (last verse of chapter 19)",
              vmap.get((19, 24), {}).get("ko") == "그가 또 그 옷을 벗고 사무엘 앞에서 예언을 하며 종일 종야에 벌거벗은 몸으로 누웠었더라 그러므로 속담에 이르기를 사울도 선지자 중에 있느냐 하니라",
              str(vmap.get((19, 24), {}).get("ko")))
        x202 = vmap.get((20, 2), {})
        check("20:2 ketiv/qere phrase: ketiv לו עשה, qere לֹֽא־יַעֲשֶׂ֨ה kept",
              x202.get("ketiv") == "לו עשה" and x202.get("qere") == "לֹֽא־יַעֲשֶׂ֨ה", str(x202)[:240])
        check("20:2 he carries qere reading (לֹֽא־יַעֲשֶׂ֨ה) and not the ketiv phrase",
              "לֹֽא־יַעֲשֶׂ֨ה" in x202.get("he", "") and "לו" not in x202.get("he", "") and "עשה" not in x202.get("he", ""), x202.get("he", ""))
        check("20:38 ketiv/qere: ketiv החצי, qere הַ֣חִצִּ֔ים kept",
              vmap.get((20, 38), {}).get("ketiv") == "החצי" and vmap.get((20, 38), {}).get("qere") == "הַ֣חִצִּ֔ים",
              str(vmap.get((20, 38), {}))[:200])
        check("20:42 Korean text (last verse of batch 2: 요나단이 다윗에게 이르되 평안히 가라 …)",
              vmap.get((20, 42), {}).get("ko") == "요나단이 다윗에게 이르되 평안히 가라 우리 두 사람이 여호와의 이름으로 맹세하여 이르기를 여호와께서 영원히 나와 너 사이에 계시고 내 자손과 네 자손 사이에 계시리라 하였느니라 다윗은 일어나 떠나고 요나단은 성으로 들어오니라",
              str(vmap.get((20, 42), {}).get("ko"))[-60:])
        x2042 = vmap.get((20, 42), {})
        check("20:42 WLC Hebrew text = WLC 20:42 + WLC 21:1 (reconciled: … עַד־עוֹלָֽם׃ וַיָּקָם וַיֵּלֶךְ וִיהוֹנָתָן בָּא הָעִיר׃)",
              x2042.get("he") == "וַיֹּ֧אמֶר יְהוֹנָתָ֛ן לְדָוִ֖ד לֵ֣ךְ לְשָׁל֑וֹם אֲשֶׁר֩ נִשְׁבַּ֨עְנוּ שְׁנֵ֜ינוּ אֲנַ֗חְנוּ בְּשֵׁ֤ם יְהוָה֙ לֵאמֹ֔ר יְהוָ֞ה יִֽהְיֶ֣ה ׀ בֵּינִ֣י וּבֵינֶ֗ךָ וּבֵ֥ין זַרְעִ֛י וּבֵ֥ין זַרְעֲךָ֖ עַד־עוֹלָֽם׃ וַיָּ֖קָם וַיֵּלַ֑ךְ וִיהוֹנָתָ֖ן בָּ֥א הָעִֽיר׃",
              str(x2042.get("he"))[-60:])
        check("20:42 he_ref = 20:42+21:1 and he_note mentions WLC 20:42와 21:1 (이어 실었습니다)",
              x2042.get("he_ref") == "20:42+21:1"
              and "WLC 20:42+21:1" in x2042.get("he_note", "")
              and "20:42와 21:1" in x2042.get("he_note", "") and "이어 실었습니다" in x2042.get("he_note", ""),
              str(x2042.get("he_note")))

    if loaded_n >= 31:
        b3 = data["chapters"][20:31]
        check("chapters 21..31 have 15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13 verse slots (249; KRV 249)",
              [c["verse_count"] for c in b3] == [15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13]
              and [c["ko_count"] for c in b3] == [15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13]
              and [c["he_count"] for c in b3] == [15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13]
              and sum(c["verse_count"] for c in b3) == 249
              and sum(c["ko_count"] for c in b3) == 249
              and sum(c["he_count"] for c in b3) == 249,
              f"{[c['verse_count'] for c in b3]} / {[c['ko_count'] for c in b3]}")
        check("chapters 21..31: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b3),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b3 if c["omitted_ko_verses"]]))
        b3_hrefs = sorted(r for r in he_ref_found if r[0] >= 21)
        check("chapters 21..31: 39 he_ref verses (21:1..15→WLC 21:2..16 · 23:29→24:1 · 24:1..22→24:2..23 · 30:30→30:30+30:31)",
              b3_hrefs == [(21, v) for v in range(1, 16)] + [(23, 29)] + [(24, v) for v in range(1, 23)] + [(30, 30)],
              f"{len(b3_hrefs)} :: {b3_hrefs[:4]} .. {b3_hrefs[-4:]}")
        check("20:42 = WLC 20:42+21:1 reconciled; total he_ref in 1..31 = 40",
              len(he_ref_found) == 40 and (20, 42) in he_ref_found and vmap[(20, 42)].get("he_ref") == "20:42+21:1",
              f"{len(he_ref_found)}")
        check("whole book complete state: 31 chapters, 809 slots, KRV 809, he 809 slots, is_partial False, total_chapters 31",
              loaded_n == 31 and total_slots == 809 and total_ko == 809 and total_he == 809
              and data["book"]["is_partial"] is False and data["book"]["total_chapters"] == 31,
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("chapters 21..31: 249/249 slots end with sof pasuq · paseq 26 · maqqef 229",
              sum(1 for c in b3 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 249
              and sum(1 for c in b3 for x in c["verses"] if PASEQ in x["he"]) == 26
              and sum(1 for c in b3 for x in c["verses"] if MAQQEF in x["he"]) == 229,
              f"sof {sum(1 for c in b3 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b3 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b3 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 21..31: 24 ketiv/qere verses (21:11·21:13·22:13·22:15·22:17·22:18·22:22·23:5·24:4·24:8·24:18·25:3·25:18·25:34·26:5·26:7·26:11·26:16·26:22·27:4·27:8·28:8·29:5·30:6)",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 31 and ("ketiv" in x or "qere" in x))
              == [(21, 11), (21, 13), (22, 13), (22, 15), (22, 17), (22, 18), (22, 22), (23, 5),
                  (24, 4), (24, 8), (24, 18), (25, 3), (25, 18), (25, 34), (26, 5), (26, 7),
                  (26, 11), (26, 16), (26, 22), (27, 4), (27, 8), (28, 8), (29, 5), (30, 6)],
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 31 and ("ketiv" in x or "qere" in x))))
        check("21:1 Korean text (다윗이 놉에 가서 제사장 아히멜렉에게 이르니 …)",
              vmap.get((21, 1), {}).get("ko") == "다윗이 놉에 가서 제사장 아히멜렉에게 이르니 아히멜렉이 떨며 다윗을 영접하며 그에게 이르되 어찌하여 네가 홀로 있고 함께 하는 자가 아무도 없느냐",
              str(vmap.get((21, 1), {}).get("ko")))
        x2111 = vmap.get((21, 11), {})
        check("21:11 he_ref 21:12 ketiv/qere two pairs: ketiv באלפו ברבבתו · qere בַּאֲלָפָ֔יו בְּרִבְבֹתָֽיו",
              x2111.get("he_ref") == "21:12" and x2111.get("ketiv") == "באלפו ברבבתו"
              and x2111.get("qere") == "בַּאֲלָפָ֔יו בְּרִבְבֹתָֽיו", str(x2111)[:220])
        check("21:11 he carries both qere readings and not the ketiv",
              "בַּאֲלָפָ֔יו" in x2111.get("he", "") and "בְּרִבְבֹתָֽיו" in x2111.get("he", "")
              and "באלפו" not in x2111.get("he", "") and "ברבבתו" not in x2111.get("he", ""), x2111.get("he", ""))
        check("21:15 Korean text (last verse of chapter 21)",
              vmap.get((21, 15), {}).get("ko") == "내게 미치광이가 부족하여서 너희가 이 자를 데려다가 내 앞에서 미친짓을 하게 하느냐 이 자가 어찌 내 집에 들어 오겠느냐 하니라",
              str(vmap.get((21, 15), {}).get("ko")))
        check("21:15 he_ref 21:16 (last verse of chapter 21)",
              vmap.get((21, 15), {}).get("he_ref") == "21:16", str(vmap.get((21, 15), {}).get("he_ref")))
        check("22:7 Korean text keeps comma (… 오브라길로 말미암아 …)",
              "," in vmap.get((22, 7), {}).get("ko", ""), str(vmap.get((22, 7), {}).get("ko"))[:80])
        check("22:1 aligned 1:1 (no he_ref, no he_note)",
              "he_ref" not in vmap.get((22, 1), {}) and "he_note" not in vmap.get((22, 1), {}),
              str(vmap.get((22, 1), {}).get("he_ref")))
        check("22:23 Korean text (last verse of chapter 22)",
              vmap.get((22, 23), {}).get("ko") == "두려워 말고 내게 있으라 내 생명을 찾는 자가 네 생명도 찾는 자니 네가 나와 함께 있으면 보전하리라 하니라",
              str(vmap.get((22, 23), {}).get("ko"))[-50:])
        x2329 = vmap.get((23, 29), {})
        check("23:29 = WLC 24:1 (he_ref 24:1 · KO 다윗이 거기서 올라가서 엔게디 요새에 거하니라 · HE starts וַיַּ֥עַל דָּוִ֖ד מִשָּׁ֑ם)",
              x2329.get("he_ref") == "24:1"
              and x2329.get("ko") == "다윗이 거기서 올라가서 엔게디 요새에 거하니라"
              and x2329.get("he", "").startswith("וַיַּ֥עַל דָּוִ֖ד מִשָּׁ֑ם"), str(x2329)[:160])
        x241 = vmap.get((24, 1), {})
        check("24:1 = WLC 24:2 (he_ref 24:2 · KO 사울이 블레셋 사람을 따르다가 돌아오매 …)",
              x241.get("he_ref") == "24:2"
              and x241.get("ko", "").startswith("사울이 블레셋 사람을 따르다가 돌아오매")
              and x241.get("he", "").startswith("וַיְהִ֗י כַּֽאֲשֶׁר֙ שָׁ֣ב שָׁא֔וּל"), str(x241)[:160])
        x244 = vmap.get((24, 4), {})
        check("24:4 = WLC 24:5 (he_ref 24:5 · ketiv איביך · qere אֹֽיִבְךָ֙)",
              x244.get("he_ref") == "24:5" and x244.get("ketiv") == "איביך" and x244.get("qere") == "אֹֽיִבְךָ֙",
              str(x244)[:200])
        x248 = vmap.get((24, 8), {})
        check("24:8 = WLC 24:9 (he_ref 24:9 · ketiv phrase מן המערה · qere מֵֽהַמְּעָרָ֔ה)",
              x248.get("he_ref") == "24:9" and x248.get("ketiv") == "מן המערה" and x248.get("qere") == "מֵֽהַמְּעָרָ֔ה",
              str(x248)[:200])
        x2418 = vmap.get((24, 18), {})
        check("24:18 = WLC 24:19 (he_ref 24:19 · ketiv ואת · qere וְאַתָּה֙)",
              x2418.get("he_ref") == "24:19" and x2418.get("ketiv") == "ואת" and x2418.get("qere") == "וְאַתָּה֙",
              str(x2418)[:200])
        check("24:22 he_ref 24:23 (last verse of chapter 24)",
              vmap.get((24, 22), {}).get("he_ref") == "24:23", str(vmap.get((24, 22), {}).get("he_ref")))
        x2518 = vmap.get((25, 18), {})
        check("25:18 ketiv/qere two pairs: ketiv אבוגיל עשוות · qere אֲבִיגַ֡יִל עֲשׂוּיֹת֙",
              x2518.get("ketiv") == "אבוגיל עשוות" and x2518.get("qere") == "אֲבִיגַ֡יִל עֲשׂוּיֹת֙",
              str(x2518)[:220])
        check("26:7 ketiv/qere two pairs: ketiv מראשתו סביבתו · qere מְרַאֲשֹׁתָ֑יו סְבִיבֹתָֽיו",
              vmap.get((26, 7), {}).get("ketiv") == "מראשתו סביבתו"
              and vmap.get((26, 7), {}).get("qere") == "מְרַאֲשֹׁתָ֑יו סְבִיבֹתָֽיו",
              str(vmap.get((26, 7), {}))[:220])
        x305 = vmap.get((30, 5), {})
        check("30:5 Korean text keeps parentheses ((다윗의 두 아내 이스르엘 여인 아히노암과 …))",
              x305.get("ko", "").startswith("(다윗의 두 아내 이스르엘 여인 아히노암과") and x305.get("ko", "").endswith("아비가일도 사로잡혔더라)"),
              str(x305.get("ko"))[:90])
        x3030 = vmap.get((30, 30), {})
        check("30:30 = WLC 30:30+30:31 (he_ref 30:30+30:31 · he ends with … ה֥וּא וַאֲנָשָֽׁיו׃ · he_note 이어 실었습니다)",
              x3030.get("he_ref") == "30:30+30:31"
              and x3030.get("he", "").endswith("ה֥וּא וַאֲנָשָֽׁיו׃")
              and "WLC 30:30+30:31" in x3030.get("he_note", "")
              and "30:30와 30:31" in x3030.get("he_note", ""), str(x3030)[-200:])
        check("30:30 Korean text (홀마에 있는 자와 고라산에 있는 자와 … 모든 곳에 보내었더라)",
              x3030.get("ko", "").startswith("홀마에 있는 자와 고라산에 있는 자와 아닥에 있는 자와 헤브론에 있는 자에게와")
              and x3030.get("ko", "").endswith("왕래하던 모든 곳에 보내었더라"), str(x3030.get("ko"))[:90])
        check("31:13 Korean text (last verse of 1 Samuel: 그 뼈를 가져다가 … 칠일을 금식하였더라)",
              vmap.get((31, 13), {}).get("ko") == "그 뼈를 가져다가 야베스 에셀나무 아래 장사하고 칠일을 금식하였더라",
              str(vmap.get((31, 13), {}).get("ko")))
        check("31:13 WLC Hebrew text (last verse of 1 Samuel — … וַיָּצֻ֖מוּ שִׁבְעַ֥ת יָמִֽים׃)",
              vmap.get((31, 13), {}).get("he") == "וַיִּקְחוּ֙ אֶת־עַצְמֹ֣תֵיהֶ֔ם וַיִּקְבְּר֥וּ תַֽחַת־הָאֶ֖שֶׁל בְּיָבֵ֑שָׁה וַיָּצֻ֖מוּ שִׁבְעַ֥ת יָמִֽים׃",
              str(vmap.get((31, 13), {}).get("he"))[-60:])

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..10: 17/18; 11..20: 22/24; 21..31: 24/28)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    if loaded_n >= 31:
        check("whole book: 63 ketiv/qere verses (70 pairs)", len(qere_in_data) == 63, str(len(qere_in_data)))
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded 1 Samuel chapters match expected (none)",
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
