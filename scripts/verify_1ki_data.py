#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 1 Kings sequential data (data/books/1ki.json).

Batch 3 state: chapters 1..22 — complete book (is_partial false, total_chapters
22, 816 slots, 817 WLC verses). The book was added in three batches
(10 · 20 · 22); this file audits the loaded batch-3 state (chapters 1..22)
and stays valid on the batch boundaries 10, 20 and 22.

Checks (exit non-zero on any failure):
  1. index.json 1KI entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 22, is_partial false at loaded 22)
     + 1ki.json structure, chapters 1..N, contiguous verse numbers; GEN..2SA
     (first ten OT books unchanged, 2SA tenth) and 1KI (eleventh, after 2SA)
     before the 27 NT entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 1 Kings has no omission in 1..22 (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 1 Kings has no
     exception (817/817 WLC verses in the whole book; 816/816 slots in 1..22).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 816 1 Kings rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 1Kgs.xml (openscriptures/morphhb, when --wlc is given) under the
     versification-aware slot → WLC mapping below. Every WLC verse 1..22 is
     used once across the 816 slots (WLC 817 verses: 22:43 joins WLC
     22:43+22:44).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (1 Kings 1..22: 816 slots / 816 KRV rows /
     817 WLC verses, 22 chapters — complete). Whole book: KRV 816, WLC 817.
  8. The bracket verses 10:11 ([오빌에서부터 … 오매) and 10:12 (… 보지
     못하였더라]), the comma verses 6:25, 8:51, 17:6, 20:25, 22:36 and the
     five-dot ellipsis 18:27 (.....하매) are kept verbatim; 1 Kings 1..22 has
     no parentheses or 낫표 (1961).
  9. Ketiv/qere: chapters 1..10 have 21 ketiv/qere verses (21 pairs, one pair
     each; slot refs): 1:27, 1:37, 1:47, 2:24, 4:7, 5:3 (= WLC 5:17), 6:5,
     6:6, 6:10, 6:16, 6:21, 6:38, 7:20, 7:23, 7:36, 7:45, 8:26, 8:48, 9:9,
     9:18, 10:5; chapters 11..20 have 18 ketiv/qere verses (18 pairs, one pair
     each): 12:3, 12:7, 12:12, 12:21, 12:33, 14:2, 14:25, 15:15, 15:18, 16:19,
     16:26, 16:34, 17:14, 17:15, 18:36, 18:42, 19:4, 20:41; chapters 21..22 have
     5 ketiv/qere verses (6 pairs): 21:8, 21:21, 21:29, 22:13, 22:48 (slot =
     WLC 22:49, two pairs) (total 44 verses / 45 pairs in 1..22).
     No qere-only verse and no ketiv-only verse in 1..22. `he` carries the
     qere reading and ketiv/qere verses keep ketiv, qere and he_note fields.
 10. Versification: chapters 1..3, 6..21 are aligned 1:1 — no he_ref;
     chapters 4..5 have 32 he_ref verses (KRV 4:21..34 = WLC 5:1..14,
     KRV 5:1..18 = WLC 5:15..32) and chapter 22 has 11 he_ref verses
     (KRV 22:43 = WLC 22:43+22:44 joined · KRV 22:44..53 = WLC 22:45..54)
     each with the 절 번호 차이 he_note (confirmed by the WLC KJV
     cross-reference notes 22:44 → KJV 22:43!b … 22:54 → KJV 22:53).
     Total he_ref in 1..22 = 43 verses.
 11. Special marks (WLC 4.20 1 Kings 1..22):
     - no reversed nun (U+05C6 ׆) anywhere in 1 Kings;
     - no puncta extraordinaria (U+05C4/U+05C5) anywhere in 1 Kings;
     - no large/small letters and no suspended letter anywhere in 1 Kings;
     - paseq / maqqef presence as pinned from the source (1..10: paseq 39
       verses · maqqef 347 verses; 11..20: paseq 40 · maqqef 303; 21..22:
       paseq 5 · maqqef 72 slot verses — 22:44 joined into slot 22:43;
       1..22: paseq 84 verses · maqqef 722 verses);
     - no-sof-pasuq exception: none in the whole book.

Usage:
  python3 scripts/verify_1ki_data.py \\
      --data data/books/1ki.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Kgs.xml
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
EXPECTED_WLC_1KI_SHA256 = "832ba10f605dce34c4888ee0a795d91edc2b293391d6ae9c36c36c6350761a3e"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 817
EXPECTED_KRV_VERSES = 816
TOTAL_CHAPTERS = 22
BATCH_CHAPTERS = 22
BATCH_BOUNDARIES = (10, 20, 22)
# WLC 1Kgs.xml chapter verse counts for all 22 chapters (817 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 20, 32, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 54,
]
# KRV 1961 chapter verse counts (pinned sqlite has 816 rows; ch4 34 / ch5 18
# differ from WLC 20 / 32 and ch22 53 differs from WLC 54 — both mapped below).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 34, 18, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 53,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 34, 18, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 53,
]

# WLC 4.20 1 Kings: every verse ends with sof pasuq (no exception, 817/817).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


# WLC verses joined into a single 개역한글 slot with another WLC verse:
#   개역한글 22:43 = WLC 22:43 + WLC 22:44 (개역한글 22:43 끝구절 "… 분향하였더라"
#                   = WLC 22:44 / KJV 22:43b).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (22, 43): ((22, 43), (22, 44)),
}
MERGED_WLC_ONLY: set[tuple[int, int]] = {(22, 44)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..3 and 6..21 are aligned 1:1 with WLC. Chapters 4..5 shift:
    KRV 4:21..34 = WLC 5:1..14 and KRV 5:1..18 = WLC 5:15..32 (32 he_ref
    verses). Chapter 22 shifts: KRV 22:1..42 = WLC 22:1..42, KRV 22:43 =
    WLC 22:43 + WLC 22:44 (joined) and KRV 22:44..53 = WLC 22:45..54
    (11 he_ref verses).
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside 1 Kings (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]
    if ch == 4 and v >= 21:
        return ((5, v - 20),)
    if ch == 5:
        return ((5, v + 14),)
    if ch == 22 and v >= 44:
        return ((22, v + 1),)      # 개역한글 22:44..53 = WLC 22:45..54
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (1..22: 43 verses): chapters 4..5 (32 verses —
# KRV 4:21..34 = WLC 5:1..14 and KRV 5:1..18 = WLC 5:15..32) and chapter 22
# (11 verses — KRV 22:43 = WLC 22:43+22:44 and KRV 22:44..53 = WLC 22:45..54).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 1 Kings 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 21 verses / 21 pairs (one pair each).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 27): [("עבדיך", "עַבְדְּךָ֔")],
    (1, 37): [("יהי", "יִֽהְיֶ֣ה")],
    (1, 47): [("אלהיך", "אֱלֹהִ֜ים")],
    (2, 24): [("ויושיביני", "וַיּֽוֹשִׁיבַ֨נִי֙")],
    (4, 7): [("אחד", "הָאֶחָ֖ד")],
    (5, 3): [("רגלו", "רַגְלָֽי")],  # slot 5:3 = WLC 5:17 (ch4..5 shift)
    (6, 5): [("יצוע", "יָצִ֨יעַ֙")],
    (6, 6): [("היצוע", "הַיָּצִ֨יעַ")],
    (6, 10): [("היצוע", "הַיָּצִ֨יעַ֙")],
    (6, 16): [("מירכותי", "מִֽיַּרְכְּתֵ֤י")],
    (6, 21): [("ברתיקות", "בְּרַתּוּק֤וֹת")],
    (6, 38): [("משפטו", "מִשְׁפָּטָ֑יו")],
    (7, 20): [("שבכה", "הַשְּׂבָכָ֑ה")],
    (7, 23): [("וקוה", "וְקָו֙")],
    (7, 36): [("ומסגרתיה", "מִסְגְּרֹתֶ֔יהָ")],
    (7, 45): [("האהל", "הָאֵ֔לֶּה")],
    (8, 26): [("דבריך", "דְּבָ֣רְךָ֔")],
    (8, 48): [("בנית", "בָּנִ֥יתִי")],
    (9, 9): [("וישתחו", "וַיִּשְׁתַּחֲו֥וּ")],
    (9, 18): [("תמר", "תַּדְמֹ֥ר")],
    (10, 5): [("משרתו", "מְשָׁרְתָ֜יו")],
    # chapters 11..20 (18 verses / 18 pairs; slot = WLC verse, aligned 1:1):
    (12, 3): [("ויבאו", "וַיָּבֹ֥א")],
    (12, 7): [("וידבר", "וַיְדַבְּר֨וּ")],
    (12, 12): [("ויבו", "וַיָּב֨וֹא")],
    (12, 21): [("ויבאו", "וַיָּבֹ֣א")],
    (12, 33): [("מלבד", "מִלִּבּ֑וֹ")],
    (14, 2): [("אתי", "אַ֖תְּ")],
    (14, 25): [("שושק", "שִׁישַׁ֥ק")],
    (15, 15): [("וקדשו", "וְקָדְשֵׁ֖י")],
    (15, 18): [("מלך", "הַמֶּ֔לֶךְ")],
    (16, 19): [("חטאתו", "חַטֹּאתָיו֙")],
    (16, 26): [("ובחטאתיו", "וּבְחַטָּאת֔וֹ")],
    (16, 34): [("ובשגיב", "וּבִשְׂג֤וּב")],
    (17, 14): [("תתן", "תֵּת")],
    (17, 15): [("הוא והיא", "הִֽיא־וָה֛וּא")],
    (18, 36): [("ובדבריך", "וּבִדְבָרְךָ֣")],
    (18, 42): [("ברכו", "בִּרְכָּֽיו")],
    (19, 4): [("אחת", "אֶחָ֑ד")],
    (20, 41): [("מעל", "מֵעֲלֵ֖י")],
    # chapters 21..22 (5 verses / 6 pairs; slot = 개역한글 verse):
    # 21:8, 21:21, 21:29, 22:13, 22:48 (slot 22:48 = WLC 22:49, two pairs).
    (21, 8): [("הספרים", "סְפָרִ֗ים")],
    (21, 21): [("מבי", "מֵבִ֤יא")],
    (21, 29): [("אבי", "אָבִ֤יא")],
    (22, 13): [("דבריך", "דְבָרְךָ֗")],
    (22, 48): [("עשר", "עָשָׂה֩"), ("נשברה", "נִשְׁבְּר֥וּ")],
}
# No qere-only verse in 1 Kings 1..22 (and no ketiv-only verse).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = [(10, 11), (10, 12)]
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(6, 25), (8, 51), (17, 6), (20, 25), (22, 36)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = [(18, 27)]

# Per-chapter verse counts carrying paseq / maqqef (WLC 1Kgs.xml, slot chapters 1..22).
EXPECTED_PASEQ_BY_CHAPTER = [4, 4, 4, 2, 2, 2, 8, 8, 3, 2, 5, 5, 5, 1, 2, 2, 1, 7, 6, 6, 2, 3]
EXPECTED_MAQQEF_BY_CHAPTER = [48, 43, 25, 32, 14, 31, 40, 61, 27, 26, 35, 29, 30, 28, 31, 30, 22, 40, 16, 42, 24, 48]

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
    """Reading text only (qere at the ketiv slot), same rules as build_2sa_data.py."""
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
                append_word(out, "".join(rdg.itertext()).strip().replace("/", ""), after_maqqef)
                after_maqqef = False
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/1ki.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/1Kgs.xml")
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
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    sa_entries = [b for b in entries if b.get("code") == "1KI" or b.get("slug") == "1ki"]
    check("index has exactly one 1KI entry", len(sa_entries) == 1, str(len(sa_entries)))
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
        check("1KI is the eleventh entry (after 2SA, before NT)", len(entries) > 10 and entries[10].get("slug") == "1ki",
              str(entries[10].get("slug") if len(entries) > 10 else None))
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
        check("index 1KI path", entry.get("path") == "data/books/1ki.json")
        check("index 1KI slug", entry.get("slug") == "1ki")
        check("index 1KI name", entry.get("name") == "열왕기상")
        check("index 1KI name_en", entry.get("name_en") == "1 Kings")
        check("index 1KI testament OT", entry.get("testament") == "OT")
        check("index 1KI chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 1KI total_chapters == 22", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 1KI is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 1KI editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 1KI he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 1KI verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 1KI ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 1KI he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 1KI", data["book"]["code"] == "1KI")
    check("book slug 1ki", data["book"]["slug"] == "1ki")
    check("book name 열왕기상", data["book"]["name"] == "열왕기상")
    check("book name_en 1 Kings", data["book"].get("name_en") == "1 Kings")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 22", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20 partial · 22 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20, false for 22)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='1KI'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 1Kgs.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_1KI_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="1Kgs"]', OSIS_NS)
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
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            # verse-number difference note (KRV ref vs WLC ref)
            if expected_ref_str is not None:
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
            elif "he_note" in x and expected_q is None and ref not in EXPECTED_QERE_ONLY:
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
    check("verse-number difference verses (he_ref + he_note) match expected (1..22: 43 — 4:21..34 = WLC 5:1..14 · 5:1..18 = WLC 5:15..32 · 22:43 = WLC 22:43+22:44 · 22:44..53 = WLC 22:45..54)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapters 4..5 and 22",
          not any(c not in (4, 5, 22) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (4, 5, 22)][:5]))
    check("chapters 1..3 and 6..21 are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (4, 5, 22) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (4, 5, 22)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (1 Kings: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 1 Kings has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 1 Kings 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 1 Kings 1..22)",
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
        check("sqlite 1KI rows == 816", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 1Kgs.xml (reading text, versification-aware mapping)", he_mismatch == 0, str(he_mismatch))
        check("1Kgs.xml WLC verses == 817", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 1Kgs 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 1 Kings 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 1 Kings 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 1 Kings 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_1ki = json.dumps(data, ensure_ascii=False)
    check("1ki.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_1ki and '\"badge\":\"번역본\"' not in raw_1ki)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_1KI_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("1ki.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 27), (1, 37), (1, 47), (1, 53),
        (2, 1), (2, 24), (2, 46),
        (3, 1), (3, 28),
        (4, 1), (4, 7), (4, 20), (4, 21), (4, 34),
        (5, 1), (5, 3), (5, 17), (5, 18),
        (6, 1), (6, 5), (6, 6), (6, 10), (6, 16), (6, 21), (6, 25), (6, 38),
        (7, 1), (7, 20), (7, 23), (7, 36), (7, 45), (7, 51),
        (8, 1), (8, 26), (8, 48), (8, 51), (8, 66),
        (9, 1), (9, 9), (9, 18), (9, 28),
        (10, 1), (10, 5), (10, 11), (10, 12), (10, 29),
        (11, 1), (11, 43),
        (12, 1), (12, 3), (12, 33),
        (13, 1), (13, 34),
        (14, 2), (14, 25), (14, 31),
        (15, 15), (15, 18), (15, 34),
        (16, 19), (16, 26), (16, 34),
        (17, 6), (17, 14), (17, 15),
        (18, 27), (18, 36), (18, 42),
        (19, 4), (19, 21),
        (20, 25), (20, 41), (20, 43),
        (21, 1), (21, 8), (21, 21), (21, 29),
        (22, 1), (22, 13), (22, 21), (22, 22), (22, 36), (22, 42), (22, 43), (22, 44), (22, 48), (22, 53),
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
    check("bracketed verses match expected (10:11, 10:12)", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded 1 Kings chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (6:25, 8:51, 17:6, 20:25)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses match expected (18:27 five-dot ellipsis)", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 1 Kings chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        x11 = vmap.get((1, 1), {})
        check("1:1 Korean text (opening verse — 다윗왕이 나이 많아 늙으니 …)",
              x11.get("ko") == "다윗왕이 나이 많아 늙으니 이불을 덮어도 따뜻하지 아니한지라",
              str(x11.get("ko")))
        check("1:1 WLC Hebrew text (וְהַמֶּ֤לֶךְ דָּוִד֙ זָקֵ֔ן … לֽוֹ׃)",
              x11.get("he") == "וְהַמֶּ֤לֶךְ דָּוִד֙ זָקֵ֔ן בָּ֖א בַּיָּמִ֑ים וַיְכַסֻּ֨הוּ֙ בַּבְּגָדִ֔ים וְלֹ֥א יִחַ֖ם לֽוֹ׃",
              str(x11.get("he")))
        check("1:53 Korean text (last verse of chapter 1 — … 네 집으로 가라 하였더라)",
              vmap.get((1, 53), {}).get("ko") == "사람을 보내어 저를 제단에서 이끌어 내리니 저가 와서 솔로몬왕께 절하매 솔로몬이 이르기를 네 집으로 가라 하였더라",
              str(vmap.get((1, 53), {}).get("ko"))[-50:])
        for ref, ket, qer in [
            ((1, 27), "עבדיך", "עַבְדְּךָ֔"), ((1, 37), "יהי", "יִֽהְיֶ֣ה"), ((1, 47), "אלהיך", "אֱלֹהִ֜ים"),
            ((2, 24), "ויושיביני", "וַיּֽוֹשִׁיבַ֨נִי֙"), ((4, 7), "אחד", "הָאֶחָ֖ד"), ((5, 3), "רגלו", "רַגְלָֽי"),
            ((6, 5), "יצוע", "יָצִ֨יעַ֙"), ((6, 6), "היצוע", "הַיָּצִ֨יעַ"), ((6, 10), "היצוע", "הַיָּצִ֨יעַ֙"),
            ((6, 16), "מירכותי", "מִֽיַּרְכְּתֵ֤י"), ((6, 21), "ברתיקות", "בְּרַתּוּק֤וֹת"), ((6, 38), "משפטו", "מִשְׁפָּטָ֑יו"),
            ((7, 20), "שבכה", "הַשְּׂבָכָ֑ה"), ((7, 23), "וקוה", "וְקָו֙"), ((7, 36), "ומסגרתיה", "מִסְגְּרֹתֶ֔יהָ"),
            ((7, 45), "האהל", "הָאֵ֔לֶּה"), ((8, 26), "דבריך", "דְּבָ֣רְךָ֔"), ((8, 48), "בנית", "בָּנִ֥יתִי"),
            ((9, 9), "וישתחו", "וַיִּשְׁתַּחֲו֥וּ"), ((9, 18), "תמר", "תַּדְמֹ֥ר"), ((10, 5), "משרתו", "מְשָׁרְתָ֜יו"),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  qer in x.get("he", "") and ket not in x.get("he", ""), x.get("he", ""))

        check("4:20 aligned 1:1 (last verse before the shift: no he_ref, no he_note)",
              "he_ref" not in vmap.get((4, 20), {}) and "he_note" not in vmap.get((4, 20), {}),
              str(vmap.get((4, 20), {}).get("he_ref")))
        x421 = vmap.get((4, 21), {})
        check("4:21 = WLC 5:1 (he_ref 5:1 · HE starts וּשְׁלֹמֹ֗ה · KO 솔로몬이 하수에서부터 …)",
              x421.get("he_ref") == "5:1" and x421.get("he", "").startswith("וּשְׁלֹמֹ֗ה הָיָ֤ה מוֹשֵׁל֙")
              and "개역한글 4:21 = 히브리어 WLC 5:1" in x421.get("he_note", "")
              and x421.get("ko", "").startswith("솔로몬이 하수에서부터 블레셋 사람의 땅에 이르기까지와"),
              str(x421)[:250])
        x434 = vmap.get((4, 34), {})
        check("4:34 = WLC 5:14 (he_ref 5:14 · KO 모든 민족 중에서 … 왔더라)",
              x434.get("he_ref") == "5:14" and x434.get("he", "").startswith("וַיָּבֹ֨אוּ֙ מִכָּל־הָ֣עַמִּ֔ים")
              and "개역한글 4:34 = 히브리어 WLC 5:14" in x434.get("he_note", ""),
              str(x434)[:250])
        x51 = vmap.get((5, 1), {})
        check("5:1 = WLC 5:15 (he_ref 5:15 · KO 솔로몬이 기름 부음을 받고 … · HE starts וַ֠יִּשְׁלַח חִירָ֨ם)",
              x51.get("he_ref") == "5:15" and x51.get("he", "").startswith("וַ֠יִּשְׁלַח חִירָ֨ם מֶֽלֶךְ־צ֤וֹר")
              and "개역한글 5:1 = 히브리어 WLC 5:15" in x51.get("he_note", "")
              and x51.get("ko", "").startswith("솔로몬이 기름 부음을 받고 그 부친을 이어 왕이 되었다 함을"),
              str(x51)[:250])
        x518 = vmap.get((5, 18), {})
        check("5:18 = WLC 5:32 (he_ref 5:32 · last verse of chapter 5 aligned to the last WLC verse)",
              x518.get("he_ref") == "5:32" and x518.get("he", "").startswith("וַֽיִּפְסְל֞וּ בֹּנֵ֧י שְׁלֹמֹ֛ה")
              and "개역한글 5:18 = 히브리어 WLC 5:32" in x518.get("he_note", ""),
              str(x518)[:250])
        check("4:21..34 (14) + 5:1..18 (18) = 32 he_ref verses in chapters 4..5",
              sorted(r for r in he_ref_found if r[0] in (4, 5)) == [(4, v) for v in range(21, 35)] + [(5, v) for v in range(1, 19)],
              str(he_ref_found[:3]) + " … " + str(he_ref_found[-3:]))

        check("chapters 1..10 have 53, 46, 28, 34, 18, 38, 51, 66, 28, 29 verse slots (391; KRV 391; WLC 391)",
              [c["verse_count"] for c in data["chapters"][:10]] == [53, 46, 28, 34, 18, 38, 51, 66, 28, 29]
              and [c["ko_count"] for c in data["chapters"][:10]] == [53, 46, 28, 34, 18, 38, 51, 66, 28, 29]
              and [c["he_count"] for c in data["chapters"][:10]] == [53, 46, 28, 34, 18, 38, 51, 66, 28, 29]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 391
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 391
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10: 21 ketiv/qere verses (21 pairs, one each)",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == [(1, 27), (1, 37), (1, 47), (2, 24), (4, 7), (5, 3), (6, 5), (6, 6), (6, 10), (6, 16),
                  (6, 21), (6, 38), (7, 20), (7, 23), (7, 36), (7, 45), (8, 26), (8, 48), (9, 9),
                  (9, 18), (10, 5)],
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 0 qere-only verses · ketiv-only 0",
              not any(r in EXPECTED_QERE_ONLY for r in vmap if 1 <= r[0] <= 10)
              and sum(1 for x in vmap.values() if "ketiv" in x and "qere" not in x) == 0)
        check("chapters 1..10: 391/391 verses end with sof pasuq · paseq 39 verses · maqqef 347 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 391
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 39
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 347,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05BE" not in x["he"] and "x-large" in x["he"]) == 0)
        check("6:25 Korean text keeps comma (다른 그룹도 십 규빗이니 그 두 그룹은 한 척수, 한 모양이요)",
              vmap.get((6, 25), {}).get("ko") == "다른 그룹도 십 규빗이니 그 두 그룹은 한 척수, 한 모양이요",
              str(vmap.get((6, 25), {}).get("ko")))
        check("8:51 Korean text keeps comma (… 주의 백성, 주의 산업이 됨이니이다)",
              vmap.get((8, 51), {}).get("ko") == "저희는 주께서 철 풀무 같은 애굽에서 인도하여 내신 주의 백성, 주의 산업이 됨이니이다",
              str(vmap.get((8, 51), {}).get("ko")))
        check("10:11 Korean text opens square bracket ([오빌에서부터 … 오매)",
              vmap.get((10, 11), {}).get("ko") == "[오빌에서부터 금을 실어온 히람의 배들이 오빌에서 많은 백단목과 보석을 운반하여 오매",
              str(vmap.get((10, 11), {}).get("ko")))
        check("10:12 Korean text closes square bracket (… 오늘까지도 보지 못하였더라])",
              vmap.get((10, 12), {}).get("ko") == "왕이 백단목으로 여호와의 전과 왕궁의 난간을 만들고 또 노래하는 자를 위하여 수금과 비파를 만들었으니 이같은 백단목은 전에도 온 일이 없었고 오늘까지도 보지 못하였더라]",
              str(vmap.get((10, 12), {}).get("ko")))
        check("10:29 Korean text (last verse of chapter 10 — … 그 손으로 내어왔더라)",
              vmap.get((10, 29), {}).get("ko") == "애굽에서 내어올린 병거는 하나에 은 육백 세겔이요 말은 일백 오십 세겔이라 이와 같이 헷 사람의 모든 왕과 아람 왕들을 위하여도 그 손으로 내어왔더라",
              str(vmap.get((10, 29), {}).get("ko"))[-50:])
        check("10:29 WLC Hebrew text (last verse of batch 1 — … בְּיָדָ֥ם יֹצִֽאוּ׃)",
              vmap.get((10, 29), {}).get("he", "").endswith("בְּיָדָ֥ם יֹצִֽאוּ׃"),
              str(vmap.get((10, 29), {}).get("he"))[-40:])
        check("batch 1 chapters 1..10 intact: 391 slots, 391 KRV, 391 WLC, no omission, total_chapters 22",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 391
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 391
              and sum(c["he_count"] for c in data["chapters"][:10]) == 391
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 22
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["counts"]["ko_omitted"] == [],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    if loaded_n >= 20:
        b2 = data["chapters"][10:20]
        check("chapters 11..20 have 43, 33, 34, 31, 34, 34, 24, 46, 21, 43 verse slots (343; KRV 343)",
              [c["verse_count"] for c in b2] == [43, 33, 34, 31, 34, 34, 24, 46, 21, 43]
              and [c["ko_count"] for c in b2] == [43, 33, 34, 31, 34, 34, 24, 46, 21, 43]
              and [c["he_count"] for c in b2] == [43, 33, 34, 31, 34, 34, 24, 46, 21, 43]
              and sum(c["verse_count"] for c in b2) == 343
              and sum(c["ko_count"] for c in b2) == 343
              and sum(c["he_count"] for c in b2) == 343,
              f"{[c['verse_count'] for c in b2]} / {[c['ko_count'] for c in b2]}")
        check("chapters 11..20: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b2),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b2 if c["omitted_ko_verses"]]))
        check("chapters 11..20 aligned 1:1 with WLC (no he_ref in 11..20; KJV cross-ref notes 18:34 · 20:3 confirm)",
              sorted(r for r in he_ref_found if 11 <= r[0] <= 20) == [],
              str(sorted(r for r in he_ref_found if 11 <= r[0] <= 20)))
        if loaded_n == 20:
            check("cumulative 1..20 state: 20 chapters, 734 slots, 734 KRV, 734 WLC, is_partial True, total_chapters 22",
                  loaded_n == 20 and total_slots == 734 and total_ko == 734 and total_he == 734
                  and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 22
                  and data["counts"]["ko_omitted"] == [],
                  f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
                  f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("chapters 11..20: 343/343 verses end with sof pasuq · paseq 40 verses · maqqef 303 verses",
              sum(1 for c in b2 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 343
              and sum(1 for c in b2 for x in c["verses"] if PASEQ in x["he"]) == 40
              and sum(1 for c in b2 for x in c["verses"] if MAQQEF in x["he"]) == 303,
              f"sof {sum(1 for c in b2 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b2 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b2 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..20: 734/734 verses end with sof pasuq · paseq 79 verses · maqqef 650 verses",
              sum(1 for c in data["chapters"][:20] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 734
              and sum(1 for c in data["chapters"][:20] for x in c["verses"] if PASEQ in x["he"]) == 79
              and sum(1 for c in data["chapters"][:20] for x in c["verses"] if MAQQEF in x["he"]) == 650,
              f"sof {sum(1 for c in data['chapters'][:20] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:20] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:20] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..20: 18 ketiv/qere verses (12:3·12:7·12:12·12:21·12:33·14:2·14:25·15:15·15:18·16:19·16:26·16:34·17:14·17:15·18:36·18:42·19:4·20:41)",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))
              == [(12, 3), (12, 7), (12, 12), (12, 21), (12, 33), (14, 2), (14, 25), (15, 15), (15, 18), (16, 19),
                  (16, 26), (16, 34), (17, 14), (17, 15), (18, 36), (18, 42), (19, 4), (20, 41)],
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..20: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in b2 for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in b2 for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in b2 for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapters 11..20 totals: 343 slots · 343 KRV rows · 343 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in b2) == 343
              and sum(c["ko_count"] for c in b2) == 343
              and sum(c["he_count"] for c in b2) == 343
              and all(c["omitted_ko_verses"] == [] for c in b2),
              f"{[c['verse_count'] for c in b2]}")
        check("11:1 Korean text (솔로몬왕이 바로의 딸 외에 이방의 많은 여인을 사랑하였으니 …)",
              vmap.get((11, 1), {}).get("ko") == "솔로몬왕이 바로의 딸 외에 이방의 많은 여인을 사랑하였으니 곧 모압과 암몬과 에돔과 시돈과 헷 여인이라",
              str(vmap.get((11, 1), {}).get("ko")))
        check("11:1 WLC Hebrew text (וְהַמֶּ֣לֶךְ שְׁלֹמֹ֗ה אָהַ֞ב … חִתִּיֹּֽת׃)",
              vmap.get((11, 1), {}).get("he") == "וְהַמֶּ֣לֶךְ שְׁלֹמֹ֗ה אָהַ֞ב נָשִׁ֧ים נָכְרִיּ֛וֹת רַבּ֖וֹת וְאֶת־בַּת־פַּרְעֹ֑ה מוֹאֲבִיּ֤וֹת עַמֳּנִיּוֹת֙ אֲדֹ֣מִיֹּ֔ת צֵדְנִיֹּ֖ת חִתִּיֹּֽת׃",
              str(vmap.get((11, 1), {}).get("he")))
        check("11:43 Korean text (last verse of chapter 11 — 솔로몬이 그 열조와 함께 자매 …)",
              vmap.get((11, 43), {}).get("ko") == "솔로몬이 그 열조와 함께 자매 그 부친 다윗의 성에 장사되고 그 아들 르호보암이 대신하여 왕이 되니라",
              str(vmap.get((11, 43), {}).get("ko")))
        check("11:43 WLC Hebrew text (last verse of chapter 11 — … רְחַבְעָ֥ם בְּנ֖וֹ תַּחְתָּֽיו׃)",
              vmap.get((11, 43), {}).get("he", "").endswith("רְחַבְעָ֥ם בְּנ֖וֹ תַּחְתָּֽיו׃"),
              str(vmap.get((11, 43), {}).get("he"))[-40:])
        check("12:1 Korean text (르호보암이 세겜으로 갔으니 …)",
              vmap.get((12, 1), {}).get("ko") == "르호보암이 세겜으로 갔으니 이는 온 이스라엘이 저로 왕을 삼고자 하여 세겜에 이르렀음이더라",
              str(vmap.get((12, 1), {}).get("ko")))
        x123 = vmap.get((12, 3), {})
        check("12:3 ketiv/qere: ketiv ויבאו, qere וַיָּבֹ֥א kept",
              x123.get("ketiv") == "ויבאו" and x123.get("qere") == "וַיָּבֹ֥א", str(x123)[:200])
        check("12:3 he carries qere reading (וַיָּבֹ֥א) and not the ketiv",
              "וַיָּבֹ֥א" in x123.get("he", "") and "ויבאו" not in x123.get("he", ""), x123.get("he", ""))
        x1233 = vmap.get((12, 33), {})
        check("12:33 ketiv/qere: ketiv מלבד, qere מִלִּבּ֑וֹ kept",
              x1233.get("ketiv") == "מלבד" and x1233.get("qere") == "מִלִּבּ֑וֹ", str(x1233)[:200])
        check("12:33 he carries qere reading (מִלִּבּ֑וֹ) and not the ketiv",
              "מִלִּבּ֑וֹ" in x1233.get("he", "") and "מלבד" not in x1233.get("he", ""), x1233.get("he", ""))
        check("12:33 Korean text (last verse of chapter 12 — … 벧엘에 쌓은 단에 올라가서 분향하였더라)",
              vmap.get((12, 33), {}).get("ko") == "저가 자기 마음대로 정한 달 곧 팔월 십오일로 이스라엘 자손을 위하여 절기로 정하고 벧엘에 쌓은 단에 올라가서 분향하였더라",
              str(vmap.get((12, 33), {}).get("ko")))
        check("13:34 Korean text (last verse of chapter 13 — 이 일이 여로보암 집에 죄가 되어 …)",
              vmap.get((13, 34), {}).get("ko") == "이 일이 여로보암 집에 죄가 되어 그 집이 지면에서 끊어져 멸망케 되니라",
              str(vmap.get((13, 34), {}).get("ko")))
        x142 = vmap.get((14, 2), {})
        check("14:2 ketiv/qere: ketiv אתי, qere אַ֖תְּ kept",
              x142.get("ketiv") == "אתי" and x142.get("qere") == "אַ֖תְּ", str(x142)[:200])
        check("14:31 Korean text (last verse of chapter 14 — … 그 아들 아비얌이 대신하여 왕이 되니라)",
              vmap.get((14, 31), {}).get("ko") == "르호보암이 그 열조와 함께 자니 그 열조와 함께 다윗성에 장사되니라 그 모친의 이름은 나아마라 암몬 사람이더라 그 아들 아비얌이 대신하여 왕이 되니라",
              str(vmap.get((14, 31), {}).get("ko")))
        x1425 = vmap.get((14, 25), {})
        check("14:25 ketiv/qere: ketiv שושק, qere שִׁישַׁ֥ק kept",
              x1425.get("ketiv") == "שושק" and x1425.get("qere") == "שִׁישַׁ֥ק", str(x1425)[:200])
        x1515 = vmap.get((15, 15), {})
        check("15:15 ketiv/qere: ketiv וקדשו, qere וְקָדְשֵׁ֖י kept",
              x1515.get("ketiv") == "וקדשו" and x1515.get("qere") == "וְקָדְשֵׁ֖י", str(x1515)[:200])
        check("15:34 Korean text (last verse of chapter 15 — 바아사가 여호와 보시기에 악을 행하되 …)",
              vmap.get((15, 34), {}).get("ko") == "바아사가 여호와 보시기에 악을 행하되 여로보암의 길로 행하며 그가 이스라엘로 범하게 한 그 죄 중에 행하였더라",
              str(vmap.get((15, 34), {}).get("ko")))
        x1619 = vmap.get((16, 19), {})
        check("16:19 ketiv/qere: ketiv חטאתו, qere חַטֹּאתָיו֙ kept",
              x1619.get("ketiv") == "חטאתו" and x1619.get("qere") == "חַטֹּאתָיו֙", str(x1619)[:200])
        check("16:34 ketiv/qere: ketiv ובשגיב, qere וּבִשְׂג֤וּב kept",
              vmap.get((16, 34), {}).get("ketiv") == "ובשגיב" and vmap.get((16, 34), {}).get("qere") == "וּבִשְׂג֤וּב",
              str(vmap.get((16, 34), {}))[:200])
        check("16:34 Korean text (last verse of chapter 16 — … 여호와께서 눈의 아들 여호수아로 하신 말씀과 같이 되었더라)",
              vmap.get((16, 34), {}).get("ko") == "그 시대에 벧엘 사람 히엘이 여리고를 건축하였는데 저가 그 터를 쌓을 때에 맏아들 아비람을 잃었고 그 문을 세울 때에 말째 아들 스굽을 잃었으니 여호와께서 눈의 아들 여호수아로 하신 말씀과 같이 되었더라",
              str(vmap.get((16, 34), {}).get("ko")))
        check("17:6 Korean text keeps comma (까마귀들이 아침에도 떡과 고기를, 저녁에도 떡과 고기를 가져왔고 …)",
              vmap.get((17, 6), {}).get("ko") == "까마귀들이 아침에도 떡과 고기를, 저녁에도 떡과 고기를 가져왔고 저가 시내를 마셨더니",
              str(vmap.get((17, 6), {}).get("ko")))
        x1715 = vmap.get((17, 15), {})
        check("17:15 ketiv/qere: ketiv 'הוא והיא', qere הִֽיא־וָה֛וּא kept",
              x1715.get("ketiv") == "הוא והיא" and x1715.get("qere") == "הִֽיא־וָה֛וּא", str(x1715)[:220])
        check("17:15 he carries the qere reading with a space before הִיא (ketiv maqqef belongs to the ketiv: וַתֹּ֧אכַל הִֽיא־וָה֛וּא)",
              "וַתֹּ֧אכַל הִֽיא־וָה֛וּא" in x1715.get("he", "") and "וַתֹּ֧אכַל־הִֽיא" not in x1715.get("he", "")
              and "הוא" not in x1715.get("he", ""), x1715.get("he", ""))
        check("18:27 Korean text keeps five-dot ellipsis (… 깨워야 할 것인지.....하매)",
              vmap.get((18, 27), {}).get("ko") == "오정에 이르러는 엘리야가 저희를 조롱하여 가로되 큰 소리로 부르라 저는 신인즉 묵상하고 있는지 혹 잠간 나갔는지 혹 길을 행하는지 혹 잠이 들어서 깨워야 할 것인지.....하매",
              str(vmap.get((18, 27), {}).get("ko")))
        x1836 = vmap.get((18, 36), {})
        check("18:36 ketiv/qere: ketiv ובדבריך, qere וּבִדְבָרְךָ֣ kept",
              x1836.get("ketiv") == "ובדבריך" and x1836.get("qere") == "וּבִדְבָרְךָ֣", str(x1836)[:200])
        check("18:42 ketiv/qere: ketiv ברכו, qere בִּרְכָּֽיו kept",
              vmap.get((18, 42), {}).get("ketiv") == "ברכו" and vmap.get((18, 42), {}).get("qere") == "בִּרְכָּֽיו",
              str(vmap.get((18, 42), {}))[:200])
        check("19:4 ketiv/qere: ketiv אחת, qere אֶחָ֑ד kept",
              vmap.get((19, 4), {}).get("ketiv") == "אחת" and vmap.get((19, 4), {}).get("qere") == "אֶחָ֑ד",
              str(vmap.get((19, 4), {}))[:200])
        check("19:4 he carries qere reading (אֶחָ֑ד) and not the ketiv",
              "אֶחָ֑ד" in vmap.get((19, 4), {}).get("he", "") and "אחת" not in vmap.get((19, 4), {}).get("he", ""),
              vmap.get((19, 4), {}).get("he", ""))
        check("19:21 Korean text (last verse of chapter 19 — … 엘리야를 좇으며 수종 들었더라)",
              vmap.get((19, 21), {}).get("ko") == "엘리사가 저를 떠나 돌아가서 소 한 겨리를 취하여 잡고 소의 기구를 불살라 그 고기를 삶아 백성에게 주어 먹게 하고 일어나 가서 엘리야를 좇으며 수종 들었더라",
              str(vmap.get((19, 21), {}).get("ko")))
        check("20:25 Korean text keeps comma (… 말도 말대로, 병거도 병거대로 충수하고 …)",
              vmap.get((20, 25), {}).get("ko") == "또 왕의 잃어버린 군대와 같은 군대를 왕을 위하여 충수하고 말도 말대로, 병거도 병거대로 충수하고 우리가 평지에서 저희와 싸우면 정녕 저희보다 강하리이다 왕이 그 말을 듣고 그리하니라",
              str(vmap.get((20, 25), {}).get("ko")))
        x2041 = vmap.get((20, 41), {})
        check("20:41 ketiv/qere: ketiv מעל, qere מֵעֲלֵ֖י kept",
              x2041.get("ketiv") == "מעל" and x2041.get("qere") == "מֵעֲלֵ֖י", str(x2041)[:200])
        check("20:41 he carries qere reading (מֵעֲלֵ֖י) and not the ketiv",
              "מֵעֲלֵ֖י" in x2041.get("he", "") and "מעל" not in x2041.get("he", ""), x2041.get("he", ""))
        check("20:43 Korean text (last verse of batch 2 — 이스라엘 왕이 근심하고 답답하여 … 사마리아에 이르니라)",
              vmap.get((20, 43), {}).get("ko") == "이스라엘 왕이 근심하고 답답하여 그 궁으로 돌아가려고 사마리아에 이르니라",
              str(vmap.get((20, 43), {}).get("ko"))[-50:])
        check("20:43 WLC Hebrew text (last verse of batch 2 — … סַ֣ר וְזָעֵ֑ף וַיָּבֹ֖א שֹׁמְרֽוֹנָה׃)",
              vmap.get((20, 43), {}).get("he", "").endswith("סַ֣ר וְזָעֵ֑ף וַיָּבֹ֖א שֹׁמְרֽוֹנָה׃"),
              str(vmap.get((20, 43), {}).get("he"))[-40:])

    if loaded_n >= 22:
        b3 = data["chapters"][20:22]
        check("chapters 21..22 have 29, 53 verse slots (82; KRV 82; WLC 83)",
              [c["verse_count"] for c in b3] == [29, 53]
              and [c["ko_count"] for c in b3] == [29, 53]
              and [c["he_count"] for c in b3] == [29, 53]
              and sum(c["verse_count"] for c in b3) == 82
              and sum(c["ko_count"] for c in b3) == 82
              and sum(c["he_count"] for c in b3) == 82,
              f"{[c['verse_count'] for c in b3]} / {[c['ko_count'] for c in b3]}")
        check("chapters 21..22: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b3),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b3 if c["omitted_ko_verses"]]))
        check("chapter 21 aligned 1:1 with WLC (no he_ref; 29 slots = WLC 29 verses)",
              sorted(r for r in he_ref_found if r[0] == 21) == [],
              str(sorted(r for r in he_ref_found if r[0] == 21)))
        check("chapter 22: 22:1..42 aligned 1:1; 22:43..53 = 11 he_ref verses (22:43 = WLC 22:43+22:44 joined · 22:44..53 = WLC 22:45..54)",
              sorted(r for r in he_ref_found if r[0] == 22) == [(22, v) for v in range(43, 54)]
              and vmap[(22, 43)].get("he_ref") == "22:43+22:44"
              and all(vmap[(22, v)].get("he_ref") == f"22:{v + 1}" for v in range(44, 54))
              and "he_ref" not in vmap[(22, 42)] and "he_ref" not in vmap[(22, 1)],
              str(sorted(r for r in he_ref_found if r[0] == 22)))
        check("chapters 21..22: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in b3 for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in b3 for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in b3 for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapters 21..22: 82/82 slots end with sof pasuq · paseq 5 verses · maqqef 72 slot verses (22:44 joined into 22:43)",
              sum(1 for c in b3 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 82
              and sum(1 for c in b3 for x in c["verses"] if PASEQ in x["he"]) == 5
              and sum(1 for c in b3 for x in c["verses"] if MAQQEF in x["he"]) == 72,
              f"sof {sum(1 for c in b3 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b3 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b3 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..22: 816/816 slots end with sof pasuq · paseq 84 verses · maqqef 722 verses",
              sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 816
              and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 84
              and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 722,
              f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 21..22: 5 ketiv/qere verses / 6 pairs (21:8·21:21·21:29·22:13·22:48 two pairs = WLC 22:49)",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 22 and ("ketiv" in x or "qere" in x))
              == [(21, 8), (21, 21), (21, 29), (22, 13), (22, 48)],
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 22 and ("ketiv" in x or "qere" in x))))
        x2248 = vmap.get((22, 48), {})
        check("22:48 ketiv/qere two pairs: ketiv עשר נשברה, qere עָשָׂה֩ נִשְׁבְּר֥וּ kept (WLC 22:49)",
              x2248.get("ketiv") == "עשר נשברה" and x2248.get("qere") == "עָשָׂה֩ נִשְׁבְּר֥וּ"
              and "עָשָׂה֩" in x2248.get("he", "") and "נִשְׁבְּר֥וּ" in x2248.get("he", "")
              and "עשר" not in x2248.get("he", "").replace("עָשָׂה֩", "")
              and "נשברה" not in x2248.get("he", ""), str(x2248)[:260])
        check("21:1 Korean text (그 후에 이 일이 있으니라 이스르엘 사람 나봇이 …)",
              vmap.get((21, 1), {}).get("ko") == "그 후에 이 일이 있으니라 이스르엘 사람 나봇이 이스르엘에 포도원이 있어 사마리아 왕 아합의 궁에서 가깝더니",
              str(vmap.get((21, 1), {}).get("ko")))
        check("21:1 WLC Hebrew text (וַיְהִ֗י אַחַר֙ הַדְּבָרִ֣ים הָאֵ֔לֶּה … מֶ֖לֶךְ שֹׁמְרֽוֹן׃)",
              vmap.get((21, 1), {}).get("he", "").startswith("וַיְהִ֗י אַחַר֙ הַדְּבָרִ֣ים הָאֵ֔לֶּה כֶּ֧רֶם הָיָ֛ה לְנָב֥וֹת")
              and vmap.get((21, 1), {}).get("he", "").endswith("מֶ֖לֶךְ שֹׁמְרֽוֹן׃"),
              str(vmap.get((21, 1), {}).get("he"))[:80])
        x218 = vmap.get((21, 8), {})
        check("21:8 ketiv/qere: ketiv הספרים, qere סְפָרִ֗ים kept",
              x218.get("ketiv") == "הספרים" and x218.get("qere") == "סְפָרִ֗ים", str(x218)[:200])
        x2121 = vmap.get((21, 21), {})
        check("21:21 ketiv/qere: ketiv מבי, qere מֵבִ֤יא kept",
              x2121.get("ketiv") == "מבי" and x2121.get("qere") == "מֵבִ֤יא", str(x2121)[:200])
        x2129 = vmap.get((21, 29), {})
        check("21:29 ketiv/qere: ketiv אבי, qere אָבִ֤יא kept; he carries qere and not ketiv",
              x2129.get("ketiv") == "אבי" and x2129.get("qere") == "אָבִ֤יא"
              and "אָבִ֤יא" in x2129.get("he", "") and "אבי" not in x2129.get("he", ""), str(x2129)[:200])
        check("21:29 Korean text (last verse of chapter 21 — … 그 집에 재앙을 내리리라 하셨더라)",
              vmap.get((21, 29), {}).get("ko") == "아합이 내 앞에서 겸비함을 네가 보느냐 저가 내 앞에서 겸비함을 인하여 내가 재앙을 저의 시대에 내리지 아니하고 그 아들의 시대에야 그 집에 재앙을 내리리라 하셨더라",
              str(vmap.get((21, 29), {}).get("ko")))
        check("22:1 Korean text (아람과 이스라엘 사이에 전쟁이 없이 삼년을 지내었더라)",
              vmap.get((22, 1), {}).get("ko") == "아람과 이스라엘 사이에 전쟁이 없이 삼년을 지내었더라",
              str(vmap.get((22, 1), {}).get("ko")))
        x2213 = vmap.get((22, 13), {})
        check("22:13 ketiv/qere: ketiv דבריך, qere דְבָרְךָ֗ kept",
              x2213.get("ketiv") == "דבריך" and x2213.get("qere") == "דְבָרְךָ֗", str(x2213)[:200])
        check("22:21 and 22:22 stay 1:1 with WLC (no he_ref) — WLC 22:21 carries the mid-verse KJV 22:22 note (clause וַיֹּ֧אמֶר יְהוָ֛ה אֵלָ֖יו בַּמָּֽה׃ at its end)",
              "he_ref" not in vmap.get((22, 21), {}) and "he_ref" not in vmap.get((22, 22), {})
              and vmap.get((22, 21), {}).get("he", "").endswith("וַיֹּ֧אמֶר יְהוָ֛ה אֵלָ֖יו בַּמָּֽה׃")
              and vmap.get((22, 22), {}).get("he", "").startswith("וַיֹּ֗אמֶר אֵצֵא֙"),
              str(vmap.get((22, 21), {}).get("he"))[-60:])
        check("22:36 Korean text keeps comma (… 각기 성읍으로, 각기 본향으로 하더라)",
              vmap.get((22, 36), {}).get("ko") == "해가 질 즈음에 군중에서 외치는 소리 있어 가로되 각기 성읍으로, 각기 본향으로 하더라",
              str(vmap.get((22, 36), {}).get("ko")))
        check("22:42 Korean text (22:43 바로 앞 절 — 여호사밧이 왕이 될 때에 나이 삼십 오세라 …)",
              vmap.get((22, 42), {}).get("ko") == "여호사밧이 왕이 될 때에 나이 삼십 오세라 예루살렘에서 이십 오년을 치리하니라 그 모친의 이름은 아수바라 실히의 딸이더라"
              and "he_ref" not in vmap.get((22, 42), {}),
              str(vmap.get((22, 42), {}).get("ko"))[:50])
        x2243 = vmap.get((22, 43), {})
        check("22:43 = WLC 22:43+22:44 joined (he_ref 22:43+22:44 · he starts וַיֵּ֗לֶךְ and ends … בַּבָּמֽוֹת׃ · he_note 이어 실었습니다)",
              x2243.get("he_ref") == "22:43+22:44"
              and x2243.get("he", "").startswith("וַיֵּ֗לֶךְ בְּכָל־דֶּ֛רֶךְ אָסָ֥א אָבִ֖יו")
              and x2243.get("he", "").endswith("וּֽמְקַטְּרִ֖ים בַּבָּמֽוֹת׃")
              and "WLC 22:43+22:44" in x2243.get("he_note", "")
              and "22:43와 22:44" in x2243.get("he_note", "") and "이어 실었습니다" in x2243.get("he_note", ""),
              str(x2243)[:260])
        check("22:43 Korean text (… 산당은 폐하지 아니하였으므로 백성이 오히려 산당에서 제사를 드리며 분향하였더라)",
              x2243.get("ko") == "여호사밧이 그 부친 아사의 모든 길로 행하며 돌이켜 떠나지 아니하고 여호와 보시기에 정직히 행하였으나 산당은 폐하지 아니하였으므로 백성이 오히려 산당에서 제사를 드리며 분향하였더라",
              str(x2243.get("ko"))[-60:])
        x2244 = vmap.get((22, 44), {})
        check("22:44 = WLC 22:45 (he_ref 22:45 · KO 여호사밧이 이스라엘 왕으로 더불어 평화하니라 · HE וַיַּשְׁלֵ֥ם יְהוֹשָׁפָ֖ט עִם־מֶ֥לֶךְ יִשְׂרָאֵֽל׃)",
              x2244.get("he_ref") == "22:45"
              and x2244.get("ko") == "여호사밧이 이스라엘 왕으로 더불어 평화하니라"
              and x2244.get("he") == "וַיַּשְׁלֵ֥ם יְהוֹשָׁפָ֖ט עִם־מֶ֥לֶךְ יִשְׂרָאֵֽל׃"
              and "개역한글 22:44 = 히브리어 WLC 22:45" in x2244.get("he_note", ""),
              str(x2244)[:240])
        x2253 = vmap.get((22, 53), {})
        check("22:53 Korean text (last verse of 1 Kings — 바알을 섬겨 숭배하여 … 그 아비의 온갖 행위 같이 하였더라)",
              x2253.get("ko") == "바알을 섬겨 숭배하여 이스라엘 하나님 여호와의 노를 격동하기를 그 아비의 온갖 행위 같이 하였더라"
              and x2253.get("he_ref") == "22:54"
              and x2253.get("he", "").endswith("כְּכֹ֥ל אֲשֶׁר־עָשָׂ֖ה אָבִֽיו׃"),
              str(x2253)[:240])
        if loaded_n == 22:
            check("complete 1..22 state: 22 chapters, 816 slots, 816 KRV, 817 WLC verses mapped, is_partial False, total_chapters 22",
                  loaded_n == 22 and total_slots == 816 and total_ko == 816 and total_he == 816
                  and data["book"]["is_partial"] is False and data["book"]["total_chapters"] == 22
                  and data["counts"] == {"chapters": 22, "verse_slots": 816, "ko_verses": 816,
                                         "he_verses": 816, "ko_omitted": []}
                  and len(set(wlc_used)) == 817
                  and sum(c["verse_count"] for c in data["chapters"][:20]) == 734,
                  f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
                  f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..10: 21 verses / 21 pairs; 1..20: 39 verses / 39 pairs; 1..22: 44 verses / 45 pairs)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters: none in 1 Kings 1..22",
          qere_only_refs == [], str(qere_only_refs))

    check("ko_omitted verses in loaded 1 Kings chapters match expected (none)",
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
