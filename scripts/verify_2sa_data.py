#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 2 Samuel sequential data (data/books/2sa.json).

Batch 3 state: chapters 1..24 — the complete book (is_partial false,
total_chapters 24, 695 slots). The book was added in three batches
(10 · 20 · 24); this file audits the complete state (chapters 1..24).

Checks (exit non-zero on any failure):
  1. index.json 2SA entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 24, is_partial false — complete) + 2sa.json
     structure, chapters 1..N, contiguous verse numbers; GEN..RUT, 1SA (ninth,
     unchanged) and 2SA (tenth, after 1SA) before the 27 NT entries
     (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 2 Samuel has no omission in 1..24 (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 2 Samuel has no
     exception (695/695 in the whole book).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 695 2 Samuel 1..24 rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 2Sam.xml (openscriptures/morphhb, when --wlc is given) — chapters
     1..17 and 20..24 are aligned 1:1 with WLC verse numbers; chapters 18..19
     shift (KRV 18:33 = WLC 19:1, KRV 19:1..43 = WLC 19:2..44; 44 he_ref verses).
     Every WLC verse 1..24 is used once (695 WLC verses in the whole book).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (2 Samuel 1..24: 695 WLC verses / 695 KRV
     rows · 695 slots, 24 chapters — complete).
  8. The comma verses (1:20, 1:22, 7:23 in 1..10 · 16:16, 18:2, 18:33 in 11..20 ·
     22:25, 23:1, 23:3 in 21..24) are kept verbatim; 2 Samuel 1..24 has no
     parentheses, square brackets, 낫표 or ellipsis.
  9. Ketiv/qere: chapters 1..24 have 76 ketiv/qere verses (87 pairs) —
     1..10: 13 verses / 15 pairs (1:8, 1:11, 1:16, 2:23, 3:2, 3:3, 3:12, 3:15,
     3:25, 5:2 (three pairs), 5:8, 5:24, 10:9) · 11..20: 38 verses / 40 pairs
     (11:24 (two pairs), 12:9, 12:20, 12:22, 12:24, 12:31, 13:8, 13:34, 13:37,
     14:7, 14:11, 14:22, 14:30, 15:8, 15:20, 15:28, 16:2, 16:8, 16:10 (two
     pairs), 16:12, 16:18, 17:12, 18:3, 18:8, 18:12, 18:13, 18:17, 18:18,
     18:20, 19:6 (= WLC 19:7), 19:18 (= WLC 19:19), 19:31 (= WLC 19:32),
     19:40 (= WLC 19:41), 20:5, 20:8, 20:14, 20:23, 20:25) · 21..24: 25 verses
     / 32 pairs (21:4, 21:6, 21:9 (three pairs), 21:12 (two pairs), 21:16,
     21:20, 21:21, 22:8, 22:15, 22:23, 22:33, 22:34, 22:51, 23:8 (two pairs),
     23:9 (three pairs), 23:13, 23:18, 23:20 (two pairs), 23:21, 23:35, 23:37,
     24:14, 24:16, 24:18, 24:22). Qere-only verses:
     8:3 (variant note reading פְּרָֽת) and 16:23 (אִ֖ישׁ), no ketiv word —
     reading text only, no ketiv/qere fields; none in 21..24. No ketiv-only verse.
     `he` carries the qere reading and ketiv/qere verses keep ketiv, qere and
     he_note fields.
 10. Versification: chapters 1..17 and 20..24 are aligned 1:1 — no he_ref;
     chapters 18..19 have 44 he_ref verses (KRV 18:33 = WLC 19:1, KRV 19:1..43
     = WLC 19:2..44) each with the 절 번호 차이 he_note (confirmed by the WLC
     KJV cross-reference notes).
 11. Special marks (WLC 4.20 2 Samuel 1..24):
     - no reversed nun (U+05C6 ׆) anywhere in 2 Samuel;
     - one puncta extraordinaria verse: slot 19:19 (= WLC 19:20, individual
       letter marks U+05C4 on יָׄצָ֥ׄאׄ) — kept verbatim; none in 1..18 or 21..24;
     - no large/small letters anywhere in 2 Samuel;
     - paseq / maqqef presence as pinned from the source (1..24: paseq 57
       verses · maqqef 601 verses);
     - no-sof-pasuq exception: none in the whole book.

Usage:
  python3 scripts/verify_2sa_data.py \\
      --data data/books/2sa.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Sam.xml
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
EXPECTED_WLC_2SA_SHA256 = "e7793e141ed94eadbd2dfb23936abbb4062e81a7dcd41114a6e36644f50b8333"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 695
EXPECTED_KRV_VERSES = 695
TOTAL_CHAPTERS = 24
BATCH_CHAPTERS = 24
BATCH_BOUNDARIES = (10, 20, 24)
# WLC 2Sam.xml chapter verse counts for all 24 chapters (695 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 32, 44, 26,
    22, 51, 39, 25,
]
# KRV 1961 chapter verse counts (pinned sqlite has 695 rows; 1..17 and 20..24
# match WLC 1:1, ch18 33 / ch19 43 differ from WLC 32 / 44 — a later batch).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 33, 43, 26,
    22, 51, 39, 25,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 33, 43, 26,
    22, 51, 39, 25,
]

# WLC 4.20 2 Samuel: every verse ends with sof pasuq (no exception, 695/695).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..17 and 20 are aligned 1:1 with WLC. Chapters 18..19 shift:
    KRV 18:33 = WLC 19:1, and KRV 19:1..43 = WLC 19:2..44 (44 he_ref verses).
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside 2 Samuel (chapters 1..{TOTAL_CHAPTERS})")
    if ch == 18 and v == 33:
        return ((19, 1),)
    if ch == 19:
        return ((19, v + 1),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (1..20: 44 verses, chapters 18..19 only):
# KRV 18:33 = WLC 19:1 and KRV 19:1..43 = WLC 19:2..44.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 2 Samuel 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 13 verses / 15 pairs (5:2 has 3).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 8): [("ויאמר", "וָאֹמַ֣ר")],
    (1, 11): [("בבגדו", "בִּבְגָדָ֖יו")],
    (1, 16): [("דמיך", "דָּמְךָ֖")],
    (2, 23): [("תחתו", "תַּחְתָּ֑יו")],
    (3, 2): [("וילדו", "וַיִּוָּלְד֧וּ")],
    (3, 3): [("לאביגל", "לַאֲֽבִיגַ֕יִל")],
    (3, 12): [("תחתו", "תַּחְתָּ֥יו")],
    (3, 15): [("לוש", "לָֽיִשׁ")],
    (3, 25): [("מבואך", "מ֣וֹבָאֶ֔ךָ")],
    (5, 2): [("הייתה", "הָיִ֛יתָ"), ("מוציא", "הַמּוֹצִ֥יא"), ("והמבי", "וְהַמֵּבִ֖יא")],
    (5, 8): [("שנאו", "שְׂנֻאֵ֖י")],
    (5, 24): [("בשמעך", "כְּֽשָׁמְעֲךָ֞")],
    (10, 9): [("בישראל", "יִשְׂרָאֵ֔ל")],
    # ── batch 2: slots 11..20 (38 verses / 40 pairs; slot 19:6 = WLC 19:7,
    # 19:18 = WLC 19:19, 19:31 = WLC 19:32, 19:40 = WLC 19:41) ──
    (11, 24): [("ויראו", "וַיֹּר֨וּ"), ("המוראים", "הַמּוֹרִ֤ים")],
    (12, 9): [("בעינו", "בְּעֵינַי֒")],
    (12, 20): [("שמלתו", "שִׂמְלֹתָ֔יו")],
    (12, 22): [("יחנני", "וְחַנַּ֥נִי")],
    (12, 24): [("ויקרא", "וַתִּקְרָ֤א")],
    (12, 31): [("במלכן", "בַּמַּלְבֵּ֔ן")],
    (13, 8): [("ותלוש", "וַתָּ֨לָשׁ֙")],
    (13, 34): [("עינו", "עֵינָ֔יו")],
    (13, 37): [("עמיחור", "עַמִּיה֖וּד")],
    (14, 7): [("שום", "שִׂים")],
    (14, 11): [("מהרבית", "מֵהַרְבַּ֞ת")],
    (14, 22): [("עבדו", "עַבְדֶּֽךָ")],
    (14, 30): [("והוצתיה", "וְהַצִּית֣וּהָ")],
    (15, 8): [("ישיב", "יָשׁ֨וֹב")],
    (15, 20): [("אנועך", "אֲנִֽיעֲךָ֤")],
    (15, 28): [("בעברות", "בְּעַֽרְב֖וֹת")],
    (16, 2): [("ולהלחם", "וְהַלֶּ֤חֶם")],
    (16, 8): [("תחתו", "תַּחְתָּ֔יו")],
    (16, 10): [("כי", "כֹּ֣ה"), ("וכי", "כִּ֤י")],
    (16, 12): [("בעוני", "בְּעֵינִ֑י")],
    (16, 18): [("לא", "ל֥וֹ")],
    (17, 12): [("באחת", "בְּאַחַ֤ד")],
    (18, 3): [("לעזיר", "לַעְזֽוֹר")],
    (18, 8): [("נפצית", "נָפֹ֖צֶת")],
    (18, 12): [("ולא", "וְל֨וּא")],
    (18, 13): [("בנפשו", "בְנַפְשִׁי֙")],
    (18, 17): [("לאהלו", "לְאֹהָלָֽיו")],
    (18, 18): [("בחיו", "בְחַיָּיו֙")],
    (18, 20): [("על", "עַל־כֵּ֥ן")],
    (19, 6): [("לא", "ל֣וּ")],          # WLC 19:7
    (19, 18): [("בעינו", "בְּעֵינָ֑יו")],  # WLC 19:19
    (19, 31): [("בירדן", "הַיַּרְדֵּֽן")],  # WLC 19:32
    (19, 40): [("ויעברו", "הֶעֱבִ֣ירוּ")],  # WLC 19:41
    (20, 5): [("וייחר", "וַיּ֕וֹחֶר")],
    (20, 8): [("ועלו", "וְעָלָ֞יו")],
    (20, 14): [("ויקלהו", "וַיִּקָּ֣הֲל֔וּ")],
    (20, 23): [("הכרי", "הַכְּרֵתִ֖י")],
    (20, 25): [("ושיא", "וּשְׁוָ֖א")],
    # ── batch 3: slots 21..24 (25 verses / 32 pairs, aligned 1:1 with WLC) ──
    (21, 4): [("לי", "לָ֜נוּ")],
    (21, 6): [("ינתן", "יֻתַּן")],
    (21, 9): [("שבעתים", "שְׁבַעְתָּ֖ם"), ("והם", "וְהֵ֨מָּה"), ("תחלת", "בִּתְחִלַּ֖ת")],
    (21, 12): [("תלום", "תְּלָא֥וּם"), ("שם הפלשתים", "שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים")],
    (21, 16): [("וישבו", "וְיִשְׁבִּ֨י")],
    (21, 20): [("מדין", "מָד֗וֹן")],
    (21, 21): [("שמעי", "שִׁמְעָ֖ה")],
    (22, 8): [("ותגעש", "וַיִּתְגָּעַ֤שׁ")],
    (22, 15): [("ויהמם", "וַיָּהֹֽם")],
    (22, 23): [("משפטו", "מִשְׁפָּטָ֖יו")],
    (22, 33): [("דרכו", "דַּרְכִּֽי")],
    (22, 34): [("רגליו", "רַגְלַ֖י")],
    (22, 51): [("מגדיל", "מִגְדּ֖וֹל")],
    (23, 8): [("העצנו", "הָֽעֶצְנִ֔י"), ("אחד", "אֶחָֽת")],
    (23, 9): [("ואחרו", "וְאַחֲרָ֛יו"), ("דדי", "דֹּד֖וֹ"), ("גברים", "הַגִּבֹּרִ֜ים")],
    (23, 13): [("שלשים", "שְׁלֹשָׁ֜ה")],
    (23, 18): [("השלשי", "הַשְּׁלֹשָׁ֔ה")],
    (23, 20): [("חי", "חַ֛יִל"), ("האריה", "הָאֲרִ֛י")],
    (23, 21): [("אשר", "אִ֣ישׁ")],
    (23, 35): [("חצרו", "חֶצְרַי֙")],
    (23, 37): [("נשאי", "נֹשֵׂ֕א")],
    (24, 14): [("רחמו", "רַֽחֲמָ֔יו")],
    (24, 16): [("האורנה", "הָאֲרַ֥וְנָה")],
    (24, 18): [("ארניה", "אֲרַ֥וְנָה")],
    (24, 22): [("בעינו", "בְּעֵינָ֑יו")],
}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {(8, 3): "פְּרָֽת", (16, 23): "אִ֖ישׁ"}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(1, 20), (1, 22), (7, 23), (16, 16), (18, 2), (18, 33), (22, 25), (23, 1), (23, 3)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC 2Sam.xml, 1..24).
EXPECTED_PASEQ_BY_CHAPTER = [3, 3, 5, 1, 0, 3, 3, 0, 0, 1, 2, 4, 3, 5, 3, 1, 2, 0, 5, 3, 2, 0, 3, 5]
EXPECTED_MAQQEF_BY_CHAPTER = [22, 28, 33, 12, 17, 21, 29, 16, 13, 16, 24, 29, 37, 31, 33, 20, 27, 29, 42, 21, 21, 29, 27, 24]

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
    ap.add_argument("--data", default="data/books/2sa.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/2Sam.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = [(19, 19)]  # slot 19:19 = WLC 19:20 (puncta U+05C4); none elsewhere in 2 Samuel
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in 2 Samuel
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    sa_entries = [b for b in entries if b.get("code") == "2SA" or b.get("slug") == "2sa"]
    check("index has exactly one 2SA entry", len(sa_entries) == 1, str(len(sa_entries)))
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
        check("1SA is the ninth entry (after RUT, before 2SA/NT) and unchanged", len(entries) > 8 and entries[8] == EXPECTED_1SA_ENTRY,
              str(entries[8] if len(entries) > 8 else None))
        check("2SA is the tenth entry (after 1SA, before NT)", len(entries) > 9 and entries[9].get("slug") == "2sa",
              str(entries[9].get("slug") if len(entries) > 9 else None))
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
        check("index 2SA path", entry.get("path") == "data/books/2sa.json")
        check("index 2SA slug", entry.get("slug") == "2sa")
        check("index 2SA name", entry.get("name") == "사무엘하")
        check("index 2SA name_en", entry.get("name_en") == "2 Samuel")
        check("index 2SA testament OT", entry.get("testament") == "OT")
        check("index 2SA chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 2SA total_chapters == 24", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 2SA is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 2SA editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 2SA he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 2SA verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 2SA ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 2SA he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 2SA", data["book"]["code"] == "2SA")
    check("book slug 2sa", data["book"]["slug"] == "2sa")
    check("book name 사무엘하", data["book"]["name"] == "사무엘하")
    check("book name_en 2 Samuel", data["book"].get("name_en") == "2 Samuel")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 24", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20 partial · 24 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20, false for 24)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='2SA'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 2Sam.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_2SA_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="2Sam"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected (1..24: 44 — 18:33 + 19:1..43)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapters 18..19",
          not any(c not in (18, 19) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (18, 19)][:5]))
    check("chapters 1..17 and 20..24 are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (18, 19) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (18, 19)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (2 Samuel: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 2 Samuel has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 2 Samuel 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (slot 19:19 = WLC 19:20, 3 marks U+05C4; none elsewhere in 2 Samuel)",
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
        check("sqlite 2SA rows == 695", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 2Sam.xml (reading text, versification-aware mapping)", he_mismatch == 0, str(he_mismatch))
        check("2Sam.xml WLC verses == 695", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 2Sam 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 2 Samuel 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 2 Samuel 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 2 Samuel 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_2sa = json.dumps(data, ensure_ascii=False)
    check("2sa.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_2sa and '\"badge\":\"번역본\"' not in raw_2sa)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_2SA_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("2sa.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 8), (1, 11), (1, 16), (1, 20), (1, 22), (1, 27),
        (2, 1), (2, 23), (2, 32),
        (3, 1), (3, 2), (3, 3), (3, 12), (3, 15), (3, 25), (3, 39),
        (4, 1), (4, 12),
        (5, 1), (5, 2), (5, 8), (5, 24), (5, 25),
        (6, 1), (6, 23),
        (7, 1), (7, 23), (7, 29),
        (8, 1), (8, 3), (8, 18),
        (9, 1), (9, 13),
        (10, 1), (10, 9), (10, 19),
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
    check("bracketed verses in loaded 2 Samuel chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded 2 Samuel chapters: none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:20, 1:22, 7:23, 16:16, 18:2, 18:33, 22:25, 23:1, 23:3)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded 2 Samuel chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 2 Samuel chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse — 사울의 죽은 후라 다윗이 아말렉 사람을 도륙하고 …)",
              vmap.get((1, 1), {}).get("ko") == "사울의 죽은 후라 다윗이 아말렉 사람을 도륙하고 돌아와서 시글락에서 이틀을 유하더니",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיְהִ֗י אַֽחֲרֵי֙ מ֣וֹת שָׁא֔וּל … יָמִ֥ים שְׁנָֽיִם׃)",
              vmap.get((1, 1), {}).get("he") == "וַיְהִ֗י אַֽחֲרֵי֙ מ֣וֹת שָׁא֔וּל וְדָוִ֣ד שָׁ֔ב מֵהַכּ֖וֹת אֶת־הָעֲמָלֵ֑ק וַיֵּ֧שֶׁב דָּוִ֛ד בְּצִקְלָ֖ג יָמִ֥ים שְׁנָֽיִם׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (제 삼일에 한 사람이 사울의 진에서 나왔는데 …)",
              vmap.get((1, 2), {}).get("ko") == "제 삼일에 한 사람이 사울의 진에서 나왔는데 그 옷은 찢어졌고 머리에는 흙이 있더라 저가 다윗에게 나아와 땅에 엎드려 절하매",
              str(vmap.get((1, 2), {}).get("ko")))
        for ref, ket, qer in [((1, 8), "ויאמר", "וָאֹמַ֣ר"), ((1, 11), "בבגדו", "בִּבְגָדָ֖יו"), ((1, 16), "דמיך", "דָּמְךָ֖")]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  qer in x.get("he", "") and ket not in x.get("he", ""), x.get("he", ""))
        check("1:20 Korean text keeps comma (즐거워할까, 할례 받지 못한 자의 딸들이 …)",
              vmap.get((1, 20), {}).get("ko") == "이 일을 가드에도 고하지 말며 아스글론 거리에도 전파하지 말찌어다 블레셋 사람의 딸들이 즐거워할까, 할례 받지 못한 자의 딸들이 개가를 부를까 염려로다",
              str(vmap.get((1, 20), {}).get("ko")))
        check("1:22 Korean text keeps comma (죽은 자의 피에서, 용사의 기름에서 …)",
              vmap.get((1, 22), {}).get("ko") == "죽은 자의 피에서, 용사의 기름에서 요나단의 활이 물러가지 아니하였으며 사울의 칼이 헛되이 돌아오지 아니하였도다",
              str(vmap.get((1, 22), {}).get("ko")))
        check("1:27 Korean text (last verse of chapter 1)",
              vmap.get((1, 27), {}).get("ko") == "오호라 두 용사가 엎드러졌으며 싸우는 병기가 망하였도다 하였더라",
              str(vmap.get((1, 27), {}).get("ko")))
        check("1:27 WLC Hebrew text (last verse of chapter 1 — אֵ֚יךְ נָפְל֣וּ גִבּוֹרִ֔ים … כְּלֵ֥י מִלְחָמָֽה׃)",
              vmap.get((1, 27), {}).get("he") == "אֵ֚יךְ נָפְל֣וּ גִבּוֹרִ֔ים וַיֹּאבְד֖וּ כְּלֵ֥י מִלְחָמָֽה׃",
              str(vmap.get((1, 27), {}).get("he"))[-60:])
        check("chapter 1 has 27 verses, aligned 1:1 (no he_ref), no omission",
              data["chapters"][0]["verse_count"] == 27 and data["chapters"][0]["ko_count"] == 27
              and data["chapters"][0]["omitted_ko_verses"] == [],
              str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    if loaded_n >= 2:
        check("2:1 Korean text (그 후에 다윗이 여호와께 물어 가로되 … 헤브론으로 갈찌니라)",
              vmap.get((2, 1), {}).get("ko") == "그 후에 다윗이 여호와께 물어 가로되 내가 유다 한 성으로 올라가리이까 여호와께서 가라사대 올라가라 다윗이 가로되 어디로 가리이까 가라사대 헤브론으로 갈찌니라",
              str(vmap.get((2, 1), {}).get("ko")))
        x223 = vmap.get((2, 23), {})
        check("2:23 ketiv/qere: ketiv תחתו, qere תַּחְתָּ֑יו kept",
              x223.get("ketiv") == "תחתו" and x223.get("qere") == "תַּחְתָּ֑יו", str(x223)[:200])
        check("2:23 he carries qere reading (תַּחְתָּ֑יו) and not the ketiv",
              "תַּחְתָּ֑יו" in x223.get("he", "") and "תחתו" not in x223.get("he", ""), x223.get("he", ""))
        check("2:32 Korean text (last verse of chapter 2)",
              vmap.get((2, 32), {}).get("ko") == "무리가 아사헬을 베들레헴에 있는 그 아비 묘에 장사하고 요압과 그 종자들이 밤새도록 행하여 헤브론에 이를 때에 날이 밝았더라",
              str(vmap.get((2, 32), {}).get("ko"))[-50:])
        check("chapter 2 has 32 verses, aligned 1:1 (no he_ref)", data["chapters"][1]["verse_count"] == 32)
    if loaded_n >= 3:
        check("3:1 Korean text (사울의 집과 다윗의 집 사이에 전쟁이 오래매 …)",
              vmap.get((3, 1), {}).get("ko") == "사울의 집과 다윗의 집 사이에 전쟁이 오래매 다윗은 점점 강하여가고 사울의 집은 점점 약하여 가니라",
              str(vmap.get((3, 1), {}).get("ko")))
        for ref, ket, qer in [((3, 2), "וילדו", "וַיִּוָּלְד֧וּ"), ((3, 3), "לאביגל", "לַאֲֽבִיגַ֕יִל"),
                              ((3, 12), "תחתו", "תַּחְתָּ֥יו"), ((3, 15), "לוש", "לָֽיִשׁ"),
                              ((3, 25), "מבואך", "מ֣וֹבָאֶ֔ךָ")]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  qer in x.get("he", "") and ket not in x.get("he", ""), x.get("he", ""))
        check("3:39 Korean text (last verse of chapter 3)",
              vmap.get((3, 39), {}).get("ko") == "내가 기름 부음을 받은 왕이 되었으나 오늘날 약하여서 스루야의 아들인 이 사람들을 제어하기가 너무 어려우니 여호와는 악행한 자에게 그 악한대로 갚으실찌로다 하니라",
              str(vmap.get((3, 39), {}).get("ko"))[-50:])
        check("chapter 3 has 39 verses, aligned 1:1 (no he_ref)", data["chapters"][2]["verse_count"] == 39)
    if loaded_n >= 4:
        check("4:1 Korean text (사울의 아들 이스보셋이 아브넬의 헤브론에서 죽었다 함을 듣고 …)",
              vmap.get((4, 1), {}).get("ko") == "사울의 아들 이스보셋이 아브넬의 헤브론에서 죽었다 함을 듣고 손맥이 풀렸고 온 이스라엘이 놀라니라",
              str(vmap.get((4, 1), {}).get("ko")))
        check("4:12 Korean text (last verse of chapter 4)",
              vmap.get((4, 12), {}).get("ko") == "소년들을 명하매 곧 저희를 죽이고 수족을 베어 헤브론 못가에 매어달고 이스보셋의 머리를 가져다가 헤브론에서 아브넬의 무덤에 장사하였더라",
              str(vmap.get((4, 12), {}).get("ko"))[-50:])
        check("chapter 4 has 12 verses, aligned 1:1 (no he_ref)", data["chapters"][3]["verse_count"] == 12)
    if loaded_n >= 5:
        check("5:1 Korean text (이스라엘 모든 지파가 헤브론에 이르러 다윗에게 나아와 …)",
              vmap.get((5, 1), {}).get("ko") == "이스라엘 모든 지파가 헤브론에 이르러 다윗에게 나아와 말하여 가로되 보소서 우리는 왕의 골육이니이다",
              str(vmap.get((5, 1), {}).get("ko")))
        x52 = vmap.get((5, 2), {})
        check("5:2 ketiv/qere three pairs: ketiv הייתה מוציא והמבי · qere הָיִ֛יתָ הַמּוֹצִ֥יא וְהַמֵּבִ֖יא kept",
              x52.get("ketiv") == "הייתה מוציא והמבי" and x52.get("qere") == "הָיִ֛יתָ הַמּוֹצִ֥יא וְהַמֵּבִ֖יא", str(x52)[:300])
        check("5:2 he carries all three qere readings and no ketiv",
              "הָיִ֛יתָ" in x52.get("he", "") and "הַמּוֹצִ֥יא" in x52.get("he", "") and "וְהַמֵּבִ֖יא" in x52.get("he", "")
              and "הייתה" not in x52.get("he", "") and "מוציא" not in x52.get("he", "") and "והמבי" not in x52.get("he", ""), x52.get("he", ""))
        for ref, ket, qer in [((5, 8), "שנאו", "שְׂנֻאֵ֖י"), ((5, 24), "בשמעך", "כְּֽשָׁמְעֲךָ֞")]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  qer in x.get("he", "") and ket not in x.get("he", ""), x.get("he", ""))
        check("5:25 Korean text (last verse of chapter 5)",
              vmap.get((5, 25), {}).get("ko") == "이에 다윗이 여호와의 명대로 행하여 블레셋 사람을 쳐서 게바에서 게셀까지 이르니라",
              str(vmap.get((5, 25), {}).get("ko"))[-50:])
        check("5:25 WLC Hebrew text (last verse of chapter 5 — וַיַּ֤עַשׂ דָּוִד֙ כֵּ֔ן … גָֽזֶר׃)",
              vmap.get((5, 25), {}).get("he") == "וַיַּ֤עַשׂ דָּוִד֙ כֵּ֔ן כַּאֲשֶׁ֥ר צִוָּ֖הוּ יְהוָ֑ה וַיַּךְ֙ אֶת־פְּלִשְׁתִּ֔ים מִגֶּ֖בַע עַד־בֹּאֲךָ֥ גָֽזֶר׃",
              str(vmap.get((5, 25), {}).get("he"))[-60:])
        check("chapter 5 has 25 verses, aligned 1:1 (no he_ref)", data["chapters"][4]["verse_count"] == 25)
    if loaded_n >= 6:
        check("6:1 Korean text (다윗이 이스라엘에서 뺀 무리 삼만을 다시 모으고)",
              vmap.get((6, 1), {}).get("ko") == "다윗이 이스라엘에서 뺀 무리 삼만을 다시 모으고",
              str(vmap.get((6, 1), {}).get("ko")))
        check("6:23 Korean text (last verse of chapter 6)",
              vmap.get((6, 23), {}).get("ko") == "그러므로 사울의 딸 미갈이 죽는 날까지 자식이 없으니라",
              str(vmap.get((6, 23), {}).get("ko"))[-50:])
        check("chapter 6 has 23 verses, aligned 1:1 (no he_ref)", data["chapters"][5]["verse_count"] == 23)
    if loaded_n >= 7:
        check("7:1 Korean text (여호와께서 사방의 모든 대적을 파하사 왕으로 궁에 평안히 거하게 하신 때에)",
              vmap.get((7, 1), {}).get("ko") == "여호와께서 사방의 모든 대적을 파하사 왕으로 궁에 평안히 거하게 하신 때에",
              str(vmap.get((7, 1), {}).get("ko")))
        check("7:23 Korean text keeps comma (저희를 위하여 큰 일을, 주의 땅을 위하여 두려운 일을 …)",
              "저희를 위하여 큰 일을, 주의 땅을 위하여 두려운 일을" in vmap.get((7, 23), {}).get("ko", ""),
              str(vmap.get((7, 23), {}).get("ko"))[:60])
        check("7:29 Korean text (last verse of chapter 7)",
              vmap.get((7, 29), {}).get("ko") == "이제 청컨대 종의 집에 복을 주사 주 앞에 영원히 있게 하옵소서 주 여호와께서 말씀하셨사오니 주의 은혜로 종의 집이 영원히 복을 받게 하옵소서 하니라",
              str(vmap.get((7, 29), {}).get("ko"))[-50:])
        check("chapter 7 has 29 verses, aligned 1:1 (no he_ref)", data["chapters"][6]["verse_count"] == 29)
    if loaded_n >= 8:
        check("8:1 Korean text (이 후에 다윗이 블레셋 사람을 쳐서 항복 받고 …)",
              vmap.get((8, 1), {}).get("ko") == "이 후에 다윗이 블레셋 사람을 쳐서 항복 받고 블레셋 사람의 손에서 메덱암마를 빼앗으니라",
              str(vmap.get((8, 1), {}).get("ko")))
        x83 = vmap.get((8, 3), {})
        check("8:3 qere-only verse: he carries פְּרָֽת (בִּנְהַר־פְּרָֽת) and has no ketiv/qere/he_note fields",
              "פְּרָֽת" in x83.get("he", "") and "בִּֽנְהַר־פְּרָֽת׃" in x83.get("he", "")
              and "ketiv" not in x83 and "qere" not in x83 and "he_note" not in x83,
              str(x83)[:300])
        check("8:18 Korean text (last verse of chapter 8)",
              vmap.get((8, 18), {}).get("ko") == "여호야다의 아들 브나야는 그렛 사람과 블렛 사람을 관할하고 다윗의 아들들은 대신이 되니라",
              str(vmap.get((8, 18), {}).get("ko"))[-50:])
        check("chapter 8 has 18 verses, aligned 1:1 (no he_ref)", data["chapters"][7]["verse_count"] == 18)
    if loaded_n >= 9:
        check("9:1 Korean text (다윗이 가로되 사울의 집에 오히려 남은 사람이 있느냐 …)",
              vmap.get((9, 1), {}).get("ko") == "다윗이 가로되 사울의 집에 오히려 남은 사람이 있느냐 내가 요나단을 인하여 그 사람에게 은총을 베풀리라 하니라",
              str(vmap.get((9, 1), {}).get("ko")))
        check("9:13 Korean text (last verse of chapter 9)",
              vmap.get((9, 13), {}).get("ko") == "므비보셋이 항상 왕의 상에서 먹으므로 예루살렘에 거하니라 그는 두 발이 다 절뚝이더라",
              str(vmap.get((9, 13), {}).get("ko"))[-50:])
        check("chapter 9 has 13 verses, aligned 1:1 (no he_ref)", data["chapters"][8]["verse_count"] == 13)
    if loaded_n >= 10:
        check("10:1 Korean text (그 후에 암몬 자손의 왕이 죽고 그 아들 하눈이 대신하여 왕이 되니)",
              vmap.get((10, 1), {}).get("ko") == "그 후에 암몬 자손의 왕이 죽고 그 아들 하눈이 대신하여 왕이 되니",
              str(vmap.get((10, 1), {}).get("ko")))
        x109 = vmap.get((10, 9), {})
        check("10:9 ketiv/qere: ketiv בישראל, qere יִשְׂרָאֵ֔ל kept",
              x109.get("ketiv") == "בישראל" and x109.get("qere") == "יִשְׂרָאֵ֔ל", str(x109)[:200])
        check("10:9 he carries qere reading (יִשְׂרָאֵ֔ל) and not the ketiv",
              "יִשְׂרָאֵ֔ל" in x109.get("he", "") and "בישראל" not in x109.get("he", ""), x109.get("he", ""))
        check("10:19 Korean text (last verse of chapter 10 — 하닷에셀에게 속한 왕들이 …)",
              vmap.get((10, 19), {}).get("ko") == "하닷에셀에게 속한 왕들이 자기가 이스라엘 앞에서 패함을 보고 이스라엘과 화친하고 섬기니 이러므로 아람 사람들이 두려워하여 다시는 암몬 자손을 돕지 아니하니라",
              str(vmap.get((10, 19), {}).get("ko"))[-50:])
        check("10:19 WLC Hebrew text (last verse of batch 1 — וַיִּרְא֨וּ כָֽל־הַמְּלָכִ֜ים … בְּנֵ֥י עַמּֽוֹן׃)",
              vmap.get((10, 19), {}).get("he") == "וַיִּרְא֨וּ כָֽל־הַמְּלָכִ֜ים עַבְדֵ֣י הֲדַדְעֶ֗זֶר כִּ֤י נִגְּפוּ֙ לִפְנֵ֣י יִשְׂרָאֵ֔ל וַיַּשְׁלִ֥מוּ אֶת־יִשְׂרָאֵ֖ל וַיַּֽעַבְד֑וּם וַיִּֽרְא֣וּ אֲרָ֔ם לְהוֹשִׁ֥יעַ ע֖וֹד אֶת־בְּנֵ֥י עַמּֽוֹן׃",
              str(vmap.get((10, 19), {}).get("he"))[-60:])
        check("chapters 1..10 have 27, 32, 39, 12, 25, 23, 29, 18, 13, 19 verse slots (237; KRV 237)",
              [c["verse_count"] for c in data["chapters"][:10]] == [27, 32, 39, 12, 25, 23, 29, 18, 13, 19]
              and [c["ko_count"] for c in data["chapters"][:10]] == [27, 32, 39, 12, 25, 23, 29, 18, 13, 19]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 237
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 237,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("batch 1 chapters 1..10 intact (237 slots, 237 KRV, no omission; total_chapters 24)",
              [c["verse_count"] for c in data["chapters"][:10]] == [27, 32, 39, 12, 25, 23, 29, 18, 13, 19]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 237
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["book"]["total_chapters"] == 24,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / loaded {loaded_n}")
        check("chapters 1..10: 13 ketiv/qere verses (1:8·1:11·1:16·2:23·3:2·3:3·3:12·3:15·3:25·5:2·5:8·5:24·10:9)",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == [(1, 8), (1, 11), (1, 16), (2, 23), (3, 2), (3, 3), (3, 12), (3, 15), (3, 25), (5, 2), (5, 8), (5, 24), (10, 9)],
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 1 qere-only verse (8:3) · ketiv-only 0",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and r in EXPECTED_QERE_ONLY) == [(8, 3)]
              and sum(1 for x in vmap.values() if "ketiv" in x and "qere" not in x) == 0)
        check("chapters 1..10: 237/237 verses end with sof pasuq · paseq 19 verses · maqqef 207 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 237
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 19
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 207,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10 totals: 237 slots · 237 KRV rows · 237 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 237
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 237
              and sum(c["he_count"] for c in data["chapters"][:10]) == 237
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]}")


    if loaded_n >= 20:
        b2 = data["chapters"][10:20]
        check("chapters 11..20 have 27, 31, 39, 33, 37, 23, 29, 33, 43, 26 verse slots (321; KRV 321; WLC 321)",
              [c["verse_count"] for c in b2] == [27, 31, 39, 33, 37, 23, 29, 33, 43, 26]
              and [c["ko_count"] for c in b2] == [27, 31, 39, 33, 37, 23, 29, 33, 43, 26]
              and [c["he_count"] for c in b2] == [27, 31, 39, 33, 37, 23, 29, 33, 43, 26]
              and sum(c["verse_count"] for c in b2) == 321
              and sum(c["ko_count"] for c in b2) == 321,
              f"{[c['verse_count'] for c in b2]} / {[c['ko_count'] for c in b2]}")
        check("chapters 11..20: no 개역한글 omission (omitted_ko_verses empty in every chapter)",
              all(c["omitted_ko_verses"] == [] for c in b2),
              str([(c["chapter"], c["omitted_ko_verses"]) for c in b2 if c["omitted_ko_verses"]]))
        check("chapters 18..19: 44 he_ref verses (18:33 = WLC 19:1 · 19:1..43 = WLC 19:2..44)",
              sorted(r for r in he_ref_found if r[0] in (18, 19))
              == [(18, 33)] + [(19, v) for v in range(1, 44)]
              and vmap.get((18, 33), {}).get("he_ref") == "19:1"
              and vmap.get((19, 1), {}).get("he_ref") == "19:2"
              and vmap.get((19, 43), {}).get("he_ref") == "19:44",
              f"{len([r for r in he_ref_found if r[0] in (18, 19)])} / "
              f"{vmap.get((18, 33), {}).get('he_ref')} {vmap.get((19, 1), {}).get('he_ref')} {vmap.get((19, 43), {}).get('he_ref')}")
        if loaded_n == 20:
            check("cumulative 1..20 state: 20 chapters, 558 slots, 558 KRV, 558 WLC, is_partial True, total_chapters 24",
                  loaded_n == 20 and total_slots == 558 and total_ko == 558 and total_he == 558
                  and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 24,
                  f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
                  f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        check("chapters 11..20: 321/321 verses end with sof pasuq · paseq 28 verses · maqqef 293 verses",
              sum(1 for c in b2 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 321
              and sum(1 for c in b2 for x in c["verses"] if PASEQ in x["he"]) == 28
              and sum(1 for c in b2 for x in c["verses"] if MAQQEF in x["he"]) == 293,
              f"sof {sum(1 for c in b2 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in b2 for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in b2 for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..20: 38 ketiv/qere verses (11:24·12:9·12:20·12:22·12:24·12:31·13:8·13:34·13:37·14:7·14:11·14:22·14:30·15:8·15:20·15:28·16:2·16:8·16:10·16:12·16:18·17:12·18:3·18:8·18:12·18:13·18:17·18:18·18:20·19:6·19:18·19:31·19:40·20:5·20:8·20:14·20:23·20:25)",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))
              == [(11, 24), (12, 9), (12, 20), (12, 22), (12, 24), (12, 31), (13, 8), (13, 34), (13, 37),
                  (14, 7), (14, 11), (14, 22), (14, 30), (15, 8), (15, 20), (15, 28), (16, 2), (16, 8),
                  (16, 10), (16, 12), (16, 18), (17, 12), (18, 3), (18, 8), (18, 12), (18, 13), (18, 17),
                  (18, 18), (18, 20), (19, 6), (19, 18), (19, 31), (19, 40), (20, 5), (20, 8), (20, 14),
                  (20, 23), (20, 25)],
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..20: 1 qere-only verse (16:23) · ketiv-only 0",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and r in EXPECTED_QERE_ONLY) == [(16, 23)]
              and sum(1 for x in vmap.values() if "ketiv" in x and "qere" not in x) == 0)
        check("chapters 11..20: 1 puncta verse (slot 19:19 = WLC 19:20, 3 × U+05C4 in יָׄצָ֥ׄאׄ) · reversed nun 0 · large letters 0",
              sum(1 for r, x in vmap.items() if 11 <= r[0] <= 20 and "\u05C4" in x.get("he", "")) == 1
              and vmap.get((19, 19), {}).get("he", "").count("\u05C4") == 3
              and "יָׄצָ֥ׄאׄ" in vmap.get((19, 19), {}).get("he", "")
              and sum(1 for x in vmap.values() if "\u05C6" in x.get("he", "")) == 0)
        check("chapters 11..20 totals: 321 slots · 321 KRV rows · 321 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in b2) == 321
              and sum(c["ko_count"] for c in b2) == 321
              and sum(c["he_count"] for c in b2) == 321
              and all(c["omitted_ko_verses"] == [] for c in b2),
              f"{[c['verse_count'] for c in b2]}")
        check("16:16 Korean text keeps comma (왕이여 만세, 왕이여 만세 하니)",
              vmap.get((16, 16), {}).get("ko") == "다윗의 친구 아렉 사람 후새가 압살롬에게 나아올 때에 저에게 말하기를 왕이여 만세, 왕이여 만세 하니",
              str(vmap.get((16, 16), {}).get("ko")))
        check("18:2 Korean text keeps comma (… 요압의 수하에, 삼분지 일은 … 아비새의 수하에 붙이고 …)",
              "요압의 수하에, 삼분지 일은 스루야의 아들 요압의 동생 아비새의 수하에 붙이고" in vmap.get((18, 2), {}).get("ko", ""),
              str(vmap.get((18, 2), {}).get("ko"))[:80])
    if loaded_n >= 20:
        check("11:1 Korean text (해가 돌아와서 왕들의 출전할 때가 되매 다윗이 요압과 그 신복과 온 이스라엘 군대를 보내니 …)",
              vmap.get((11, 1), {}).get("ko") == "해가 돌아와서 왕들의 출전할 때가 되매 다윗이 요압과 그 신복과 온 이스라엘 군대를 보내니 저희가 암몬 자손을 멸하고 랍바를 에워쌌고 다윗은 예루살렘에 그대로 있으니라",
              str(vmap.get((11, 1), {}).get("ko")))
        x1124 = vmap.get((11, 24), {})
        check("11:24 ketiv/qere two pairs: ketiv ויראו המוראים · qere וַיֹּר֨וּ הַמּוֹרִ֤ים kept",
              x1124.get("ketiv") == "ויראו המוראים" and x1124.get("qere") == "וַיֹּר֨וּ הַמּוֹרִ֤ים", str(x1124)[:250])
        check("11:27 Korean text (last verse of chapter 11 — … 다윗의 소위가 여호와 보시기에 악하였더라)",
              vmap.get((11, 27), {}).get("ko") == "그 장사를 마치매 다윗이 보내어 저를 궁으로 데려 오니 저가 그 처가 되어 아들을 낳으니라 다윗의 소위가 여호와 보시기에 악하였더라",
              str(vmap.get((11, 27), {}).get("ko"))[-50:])
        for ref, ket, qer in [((12, 9), "בעינו", "בְּעֵינַי֒"), ((12, 31), "במלכן", "בַּמַּלְבֵּ֔ן"),
                              ((16, 10), "כי וכי", "כֹּ֣ה כִּ֤י"), ((20, 25), "ושיא", "וּשְׁוָ֖א")]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  all(q in x.get("he", "") for q in qer.split()) and ket not in x.get("he", ""), x.get("he", ""))
        x1623 = vmap.get((16, 23), {})
        check("16:23 qere-only verse: he carries אִ֖ישׁ (כַּאֲשֶׁר יִשְׁאַל־אִ֖ישׁ) and has no ketiv/qere/he_note fields",
              "יִשְׁאַל־אִ֖ישׁ" in x1623.get("he", "")
              and "ketiv" not in x1623 and "qere" not in x1623 and "he_note" not in x1623,
              str(x1623)[:300])
        check("18:32 aligned 1:1 (last verse before the shift: no he_ref, no he_note)",
              "he_ref" not in vmap.get((18, 32), {}) and "he_note" not in vmap.get((18, 32), {}),
              str(vmap.get((18, 32), {}).get("he_ref")))
        x1833 = vmap.get((18, 33), {})
        check("18:33 = WLC 19:1 (he_ref 19:1 · KO 왕의 마음이 심히 아파 문루로 올라가서 우니라 … · HE starts וַיִּרְגַּ֣ז הַמֶּ֗לֶךְ)",
              x1833.get("he_ref") == "19:1" and x1833.get("he", "").startswith("וַיִּרְגַּ֣ז הַמֶּ֗לֶךְ")
              and "개역한글 18:33 = 히브리어 WLC 19:1" in x1833.get("he_note", "")
              and x1833.get("ko", "").startswith("왕의 마음이 심히 아파 문루로 올라가서 우니라"),
              str(x1833)[:250])
        check("18:33 Korean text keeps comma (… 내가 너를 대신하여 죽었더면, 압살롬 내 아들아 내 아들아 …)",
              "내가 너를 대신하여 죽었더면, 압살롬 내 아들아 내 아들아" in x1833.get("ko", ""),
              str(x1833.get("ko"))[:120])
        x191 = vmap.get((19, 1), {})
        check("19:1 = WLC 19:2 (he_ref 19:2 · KO 혹이 요압에게 고하되 왕이 압살롬을 위하여 울며 슬퍼하시나이다 하니)",
              x191.get("he_ref") == "19:2" and x191.get("ko") == "혹이 요압에게 고하되 왕이 압살롬을 위하여 울며 슬퍼하시나이다 하니"
              and "개역한글 19:1 = 히브리어 WLC 19:2" in x191.get("he_note", ""),
              str(x191)[:250])
        check("19:43 = WLC 19:44 (he_ref 19:44 · last verse of chapter 19 aligned to the last WLC verse)",
              vmap.get((19, 43), {}).get("he_ref") == "19:44"
              and vmap.get((19, 43), {}).get("he", "").startswith("וַיַּ֣עַן אִֽישׁ־יִשְׂרָאֵל֩"),
              str(vmap.get((19, 43), {}).get("he_ref")))
        x196, x1918, x1931, x1940 = vmap.get((19, 6), {}), vmap.get((19, 18), {}), vmap.get((19, 31), {}), vmap.get((19, 40), {})
        check("19:6 = WLC 19:7 ketiv/qere (ketiv לא · qere ל֣וּ) + he_ref 19:7",
              x196.get("he_ref") == "19:7" and x196.get("ketiv") == "לא" and x196.get("qere") == "ל֣וּ",
              str(x196)[:200])
        check("19:18 = WLC 19:19 ketiv/qere (ketiv בעינו · qere בְּעֵינָ֑יו) + he_ref 19:19",
              x1918.get("he_ref") == "19:19" and x1918.get("ketiv") == "בעינו" and x1918.get("qere") == "בְּעֵינָ֑יו",
              str(x1918)[:200])
        x1919 = vmap.get((19, 19), {})
        check("19:19 = WLC 19:20: he_ref 19:20 · puncta extraordinaria 3 × U+05C4 (יָׄצָ֥ׄאׄ) kept verbatim · no ketiv/qere",
              x1919.get("he_ref") == "19:20" and x1919.get("he", "").count("\u05C4") == 3
              and "יָׄצָ֥ׄאׄ" in x1919.get("he", "")
              and "ketiv" not in x1919 and "qere" not in x1919,
              f"{x1919.get('he_ref')} · {x1919.get('he', '').count(chr(0x5C4))} × U+05C4")
        check("19:31 = WLC 19:32 ketiv/qere (ketiv בירדן · qere הַיַּרְדֵּֽן) + he_ref 19:32",
              x1931.get("he_ref") == "19:32" and x1931.get("ketiv") == "בירדן" and x1931.get("qere") == "הַיַּרְדֵּֽן",
              str(x1931)[:200])
        check("19:40 = WLC 19:41 ketiv/qere (ketiv ויעברו · qere הֶעֱבִ֣ירוּ) + he_ref 19:41",
              x1940.get("he_ref") == "19:41" and x1940.get("ketiv") == "ויעברו" and x1940.get("qere") == "הֶעֱבִ֣ירוּ",
              str(x1940)[:200])
        check("20:1 Korean text (마침 거기 난류 하나가 있으니 베냐민 사람 비그리의 아들 세바라 하는 자라 …)",
              vmap.get((20, 1), {}).get("ko", "").startswith("마침 거기 난류 하나가 있으니 베냐민 사람 비그리의 아들 세바라 하는 자라"),
              str(vmap.get((20, 1), {}).get("ko"))[:60])
        check("20:26 Korean text (last verse of batch 2: 야일 사람 이라는 다윗의 대신이 되니라)",
              vmap.get((20, 26), {}).get("ko") == "야일 사람 이라는 다윗의 대신이 되니라",
              str(vmap.get((20, 26), {}).get("ko")))
        check("20:26 WLC Hebrew text (last verse of batch 2 — וְגַ֗ם עִירָא֙ הַיָּ֣אִרִ֔י הָיָ֥ה כֹהֵ֖ן לְדָוִֽד׃)",
              vmap.get((20, 26), {}).get("he") == "וְגַ֗ם עִירָא֙ הַיָּ֣אִרִ֔י הָיָ֥ה כֹהֵ֖ן לְדָוִֽד׃",
              str(vmap.get((20, 26), {}).get("he")))
        check("chapters 20 aligned 1:1 (no he_ref in chapter 20)",
              not any(r[0] == 20 for r in he_ref_found), str([r for r in he_ref_found if r[0] == 20][:5]))

    if loaded_n >= 24:
        b3 = data["chapters"][20:24]
        check("chapters 21..24 have 22, 51, 39, 25 verse slots (137; KRV 137; WLC 137 — aligned 1:1)",
              [c["verse_count"] for c in b3] == [22, 51, 39, 25]
              and [c["ko_count"] for c in b3] == [22, 51, 39, 25]
              and [c["he_count"] for c in b3] == [22, 51, 39, 25]
              and sum(c["verse_count"] for c in b3) == 137
              and sum(c["ko_count"] for c in b3) == 137,
              f"{[c['verse_count'] for c in b3]} / {[c['ko_count'] for c in b3]}")
        check("chapters 21..24: no individual he_ref (WLC chapter·verse 1:1) and no 개역한글 omission",
              not any(r[0] >= 21 for r in he_ref_found)
              and all(c["omitted_ko_verses"] == [] for c in b3)
              and not any("he_ref" in x or "he_note" not in x and "ketiv" in x for c in b3 for x in c["verses"] if "ketiv" not in x),
              f"he_ref {[r for r in he_ref_found if r[0] >= 21]} / omitted {[(c['chapter'], c['omitted_ko_verses']) for c in b3 if c['omitted_ko_verses']]}")
        check("chapters 21..24: 137/137 verses end with sof pasuq · paseq 10 verses (2, 0, 3, 5) · maqqef 101 verses (21, 29, 27, 24)",
              sum(1 for c in b3 for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 137
              and [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in b3] == [2, 0, 3, 5]
              and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in b3] == [21, 29, 27, 24],
              f"sof {sum(1 for c in b3 for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in b3]} · maqqef {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in b3]}")
        check("chapters 21..24: 25 ketiv/qere verses (32 pairs), aligned 1:1 with WLC",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and ("ketiv" in x or "qere" in x))
              == [(21, 4), (21, 6), (21, 9), (21, 12), (21, 16), (21, 20), (21, 21), (22, 8), (22, 15),
                  (22, 23), (22, 33), (22, 34), (22, 51), (23, 8), (23, 9), (23, 13), (23, 18),
                  (23, 20), (23, 21), (23, 35), (23, 37), (24, 14), (24, 16), (24, 18), (24, 22)],
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 24 and ("ketiv" in x or "qere" in x))))
        check("chapters 21..24: 0 qere-only verses · ketiv-only 0 · no puncta · no reversed nun · no large letters",
              not any(r in EXPECTED_QERE_ONLY for r in vmap if 21 <= r[0] <= 24)
              and sum(1 for r, x in vmap.items() if 21 <= r[0] <= 24 and ("\u05C4" in x.get("he", "") or "\u05C5" in x.get("he", ""))) == 0
              and sum(1 for r, x in vmap.items() if 21 <= r[0] <= 24 and "\u05C6" in x.get("he", "")) == 0)
        x2112 = vmap.get((21, 12), {})
        check("21:12 ketiv/qere two pairs: ketiv תלום שם הפלשתים · qere תְּלָא֥וּם שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים kept (ketiv phrase joined)",
              x2112.get("ketiv") == "תלום שם הפלשתים" and x2112.get("qere") == "תְּלָא֥וּם שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים"
              and "תְּלָא֥וּם" in x2112.get("he", "") and "שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים" in x2112.get("he", "")
              and "תלום" not in x2112.get("he", ""),
              str(x2112)[:260])
        x219 = vmap.get((21, 9), {})
        check("21:9 ketiv/qere three pairs: ketiv שבעתים והם תחלת · qere שְׁבַעְתָּ֖ם וְהֵ֨מָּה בִּתְחִלַּ֖ת kept",
              x219.get("ketiv") == "שבעתים והם תחלת" and x219.get("qere") == "שְׁבַעְתָּ֖ם וְהֵ֨מָּה בִּתְחִלַּ֖ת",
              str(x219)[:260])
        x239 = vmap.get((23, 9), {})
        check("23:9 ketiv/qere three pairs: ketiv ואחרו דדי גברים · qere וְאַחֲרָ֛יו דֹּד֖וֹ הַגִּבֹּרִ֜ים kept",
              x239.get("ketiv") == "ואחרו דדי גברים" and x239.get("qere") == "וְאַחֲרָ֛יו דֹּד֖וֹ הַגִּבֹּרִ֜ים",
              str(x239)[:260])
        for ref, ket, qer in [((21, 4), "לי", "לָ֜נוּ"), ((22, 15), "ויהמם", "וַיָּהֹֽם"),
                              ((22, 34), "רגליו", "רַגְלַ֖י"), ((23, 8), "העצנו אחד", "הָֽעֶצְנִ֔י אֶחָֽת"),
                              ((23, 20), "חי האריה", "חַ֛יִל הָאֲרִ֛י"), ((24, 16), "האורנה", "הָאֲרַ֥וְנָה"),
                              ((24, 22), "בעינו", "בְּעֵינָ֑יו")]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries qere reading ({qer}) and not the ketiv",
                  all(q in x.get("he", "") for q in qer.split()) and ket not in x.get("he", ""), x.get("he", ""))
        for ref, frag in [((21, 1), "년부년 삼년 기근"), ((22, 25), "내 의대로,"), ((23, 1), "높이 올리운 자,"),
                          ((23, 3), "다스리는 자,"), ((24, 1), "다시 이스라엘을 향하여 진노하사")]:
            check(f"{ref[0]}:{ref[1]} Korean text carries {frag!r}",
                  frag in vmap.get(ref, {}).get("ko", ""), str(vmap.get(ref, {}).get("ko"))[:80])
        check("24:25 Korean text (last verse of 2 Samuel — … 이스라엘에게 내리는 재앙이 그쳤더라)",
              vmap.get((24, 25), {}).get("ko") == "그곳에서 여호와를 위하여 단을 쌓고 번제와 화목제를 드렸더니 이에 여호와께서 그 땅을 위하여 기도를 들으시매 이스라엘에게 내리는 재앙이 그쳤더라",
              str(vmap.get((24, 25), {}).get("ko")))
        check("24:25 WLC Hebrew text (last verse of 2 Samuel — … וַתֵּעָצַ֥ר הַמַּגֵּפָ֖ה מֵעַ֥ל יִשְׂרָאֵֽל׃)",
              vmap.get((24, 25), {}).get("he") == "וַיִּבֶן֩ שָׁ֨ם דָּוִ֤ד מִזְבֵּ֨חַ֙ לַֽיהוָ֔ה וַיַּ֥עַל עֹל֖וֹת וּשְׁלָמִ֑ים וַיֵּעָתֵ֤ר יְהוָה֙ לָאָ֔רֶץ וַתֵּעָצַ֥ר הַמַּגֵּפָ֖ה מֵעַ֥ל יִשְׂרָאֵֽל׃",
              str(vmap.get((24, 25), {}).get("he"))[-60:])
        check("final state: 24 chapters, 695 slots, 695 KRV, 695 WLC, is_partial False, total_chapters 24 — 2 Samuel complete",
              loaded_n == 24 and total_slots == 695 and total_ko == 695 and total_he == 695
              and data["book"]["is_partial"] is False and data["book"]["total_chapters"] == 24
              and data["counts"]["ko_omitted"] == [],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..24: 76 verses / 87 pairs — 1..10 13/15 · 11..20 38/40 · 21..24 25/32)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters: 8:3 and 16:23 only, carry the qere reading, no ketiv/qere/he_note fields",
          qere_only_refs == [(8, 3), (16, 23)] and all(
              EXPECTED_QERE_ONLY[r] in vmap[r]["he"] and "ketiv" not in vmap[r]
              and "qere" not in vmap[r] and "he_note" not in vmap[r]
              for r in qere_only_refs),
          str(qere_only_refs))

    check("ko_omitted verses in loaded 2 Samuel chapters match expected (none)",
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
