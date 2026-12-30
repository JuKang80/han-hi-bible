#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Job sequential data (data/books/job.json).

Loaded state: chapters 1..30 — batch 2 of 3 (is_partial true, total_chapters
42, 719 slots, 719 WLC verses, 719 KRV rows). Batch 1 was 1..15, the final
batch 3 will be 1..42. This file audits the loaded 1..N state (currently N = 30).

Checks (exit non-zero on any failure):
  1. index.json JOB entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 42, is_partial true at loaded 30)
     + job.json structure, chapters 1..N, contiguous verse numbers;
     GEN..EST (first seventeen OT books unchanged, EST seventeenth) + JOB
     (eighteenth, after EST) before the 27 NT entries (MAT .. REV) present,
     in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — Job 1..30 has no omission (ko_omitted: none;
     all 30 chapters contiguous, 719 sqlite rows).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 Job has no exception
     (1070/1070 WLC verses in the whole book; 719/719 in 1..30).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 1068 Job rows; in the 719 slots of chapters 1..30
     all 719 KRV rows are present.
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Job.xml (openscriptures/morphhb, when --wlc is given). Chapters 1..30
     are aligned 1:1 with WLC (same chapter verse counts 22, 13, 26, 21, 27, 30,
     21, 22, 35, 22, 20, 25, 28, 22, 35, 22, 16, 21, 29, 29, 34, 30, 17, 25, 6,
     14, 23, 28, 25, 31 — 719 verses); every WLC verse 1..30 is used once across
     the 719 slots — no he_ref.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Job 1..30: 719 slots / 719 KRV rows / 719
     WLC verses, 30 of 42 chapters — batch 2, is_partial true).
  8. The comma verses 1..15 (3:3..3:9, 5:15, 5:20, 6:14, 6:25, 7:4, 8:21, 9:10,
     15:3, 15:28 — 16 verses, 27 commas) and 16..30 (17:11, 17:14, 19:23, 19:26,
     21:5, 21:18, 25:6, 27:2, 27:13 — 9 verses, 12 commas) = 25 verses / 39
     commas, plus the parenthesis verses 8:9 and 27:3 (opening and closing in
     the same verse) are kept verbatim; Job 1..30 has no period `.`, no square
     bracket, no ellipsis and no 낫표 (1961).
  9. Ketiv/qere: chapters 1..15 have 18 ketiv/qere verses (19 pairs; 10:20 two
     pairs) and 16..30 have 12 verses (13 pairs; 26:14 two pairs) = 30 verses /
     32 pairs: 1:4, 1:10, 1:21, 2:7, 5:18, 6:2, 6:21, 6:29, 7:1, 7:5, 9:13,
     9:30, 10:20 (two), 13:15, 14:5, 15:15, 15:22, 15:31, 16:16, 19:29, 20:11,
     21:13, 21:20, 24:1, 24:6, 26:12, 26:14 (two), 27:15, 30:11, 30:22. No
     ketiv-only (empty qere) verse and no qere-only verse anywhere in Job.
     `he` carries the qere reading and ketiv/qere verses keep ketiv, qere and
     he_note fields.
 10. Versification: chapters 1..30 are aligned 1:1 with WLC — no he_ref, no
     verse-number difference (WLC Job.xml has no KJV cross-reference note in
     1..30; the plain <note> KJV notes appear only at WLC 40:25..41:26, final
     batch). Final-batch source counts differ at ch31 (WLC 40 / KRV 39), ch35
     (WLC 16 / KRV 15) and the ch40..41 boundary (WLC 40:25..32 = KJV 41:1..8) —
     not part of this batch.
 11. Special marks (WLC 4.20 Job 1..30):
     - no reversed nun (U+05C6 ׆) anywhere in 1..30;
     - no puncta extraordinaria (U+05C4/U+05C5) anywhere in 1..30;
     - no large/small letters and no suspended letter in 1..30 (x-suspended
       appears at WLC 38:13 · 38:15, final batch);
     - paseq / maqqef presence as pinned from the source (cumulative 1..30: paseq
       63 verses · maqqef 471 verses; by chapter 1..30: paseq 4, 1, 2, 3, 3, 1,
       2, 0, 1, 3, 2, 3, 2, 3, 4, 5, 0, 1, 3, 3, 2, 0, 0, 8, 0, 1, 2, 3, 0, 1 ·
       maqqef 17, 12, 16, 8, 20, 21, 15, 20, 30, 16, 14, 11, 23, 18, 26, 14, 9,
       11, 18, 15, 18, 23, 11, 17, 4, 8, 13, 17, 9, 17);
     - no-sof-pasuq exception: none in the whole book (1070/1070).

Usage:
  python3 scripts/verify_job_data.py \\
      --data data/books/job.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Job.xml
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import unicodedata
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
EXPECTED_WLC_JOB_SHA256 = "7db3311184122f37a8fd52f3c7c0c4a6d2da7b77ee82f4fdb26bcba9171d297f"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1070
EXPECTED_KRV_VERSES = 1068
TOTAL_CHAPTERS = 42
BATCH_CHAPTERS = 30
BATCH_BOUNDARIES = (15, 30, 42)
# WLC Job.xml chapter verse counts for all 42 chapters (1070 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    40, 22, 33, 37, 16, 33, 24, 41, 30, 32,
    26, 17,
]
# KRV 1961 chapter verse counts (pinned sqlite has 1068 rows, 42 contiguous
# chapters; ch31 39 vs WLC 40, ch35 15 vs WLC 16 and ch40 24 / ch41 34 vs WLC
# 40 32 / 41 26 differ — later batches, not mapped yet).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    39, 22, 33, 37, 15, 33, 24, 41, 30, 24,
    34, 17,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
# Chapters 1..30 are aligned 1:1 with WLC (719 slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    39, 22, 33, 37, 15, 33, 24, 41, 30, 24,
    34, 17,
]

# WLC 4.20 Job: every verse has an x-sof-pasuq element (1070/1070 whole book;
# 719/719 in chapters 1..30) — no exception.
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Job 1..30 has no joined slot (no slot carries two WLC verses) and no
# versification shift — every chapter 1..30 is aligned 1:1 with WLC.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..30 are aligned 1:1 with WLC Job.xml (same chapter verse counts;
    no KJV cross-reference note in 1..30, no omitted verse on either side), so
    every slot maps to the same WLC verse (no he_ref).
    Final-batch chapters (31..42) are not mapped yet.
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside Job (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (chapters 1..30): none — all aligned 1:1 with WLC.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Job 1..30 (slot = 개역한글 chapter:verse; slot = WLC verse,
# all 1:1): (chapter, verse) -> [(ketiv, qere), ...].
# 1..15: 18 verses / 19 pairs (10:20 has two pairs) — 1:4, 1:10, 1:21, 2:7,
# 5:18, 6:2, 6:21, 6:29, 7:1, 7:5, 9:13, 9:30, 10:20 (two), 13:15, 14:5,
# 15:15, 15:22, 15:31.
# 16..30: 12 verses / 13 pairs (26:14 has two pairs) — 16:16, 19:29, 20:11,
# 21:13, 21:20, 24:1, 24:6, 26:12, 26:14 (two), 27:15, 30:11, 30:22.
# Cumulative 1..30: 30 verses / 32 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 4): [("אחיתיהם", "אַחְיֽוֹתֵיהֶ֔ם")],
    (1, 10): [("את", "אַ֠תָּה")],
    (1, 21): [("יצתי", "יָצָ֜אתִי")],
    (2, 7): [("עד", "וְעַ֥ד")],
    (5, 18): [("וידו", "וְיָדָ֥יו")],
    (6, 2): [("והיתי", "וְ֝הַוָּתִ֗י")],
    (6, 21): [("לא", "ל֑וֹ")],
    (6, 29): [("ושבי", "וְשׁ֥וּבוּ")],
    (7, 1): [("על", "עֲלֵי")],
    (7, 5): [("וגיש", "וְג֣וּשׁ")],
    (9, 13): [("תחתו", "תַּחְתָּ֥יו")],
    (9, 30): [("במו", "בְמֵי")],
    (10, 20): [("יחדל", "וַחֲדָ֑ל"), ("ישית", "וְשִׁ֥ית")],
    (13, 15): [("לא", "ל֣וֹ")],
    (14, 5): [("חקו", "חֻקָּ֥יו")],
    (15, 15): [("בקדשו", "בִּ֭קְדֹשָׁיו")],
    (15, 22): [("וצפו", "וְצָפ֖וּי")],
    (15, 31): [("בשו", "בַּשָּׁ֣יו")],
    (16, 16): [("חמרמרה", "חֳ֭מַרְמְרוּ")],
    (19, 29): [("שדין", "שַׁדּֽוּן")],
    (20, 11): [("עלומו", "עֲלוּמָ֑יו")],
    (21, 13): [("יבלו", "יְכַלּ֣וּ")],
    (21, 20): [("עינו", "עֵינָ֣יו")],
    (24, 1): [("וידעו", "וְ֝יֹדְעָ֗יו")],
    (24, 6): [("יקצירו", "יִקְצ֑וֹרוּ")],
    (26, 12): [("ובתובנתו", "וּ֝בִתְבוּנָת֗וֹ")],
    (26, 14): [("דרכו", "דְּרָכָ֗יו"), ("גבורתו", "גְּ֝בוּרוֹתָ֗יו")],
    (27, 15): [("שרידו", "שְׂ֭רִידָיו")],
    (30, 11): [("יתרו", "יִתְרִ֣י")],
    (30, 22): [("תשוה", "תּוּשִׁיָּֽה")],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# none anywhere in Job 1..30 (or anywhere in Job).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Qere-only verses in Job 1..30 (variant note with a qere reading and no
# ketiv word): none anywhere in Job 1..30 (or anywhere in Job).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
# Parentheses printed in the 1961 text: 8:9 and 27:3 (opening and closing in the same verse).
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(8, 9), (27, 3)]
# Commas printed in the 1961 text: 25 verses (39 commas total).
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (3, 3), (3, 4), (3, 5), (3, 6), (3, 7), (3, 8), (3, 9), (5, 15),
    (5, 20), (6, 14), (6, 25), (7, 4), (8, 21), (9, 10), (15, 3), (15, 28),
    (17, 11), (17, 14), (19, 23), (19, 26), (21, 5), (21, 18), (25, 6),
    (27, 2), (27, 13),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
# Period `.` printed in the 1961 text: none in Job 1..30.
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Job.xml, slot chapters 1..30).
EXPECTED_PASEQ_BY_CHAPTER = [4, 1, 2, 3, 3, 1, 2, 0, 1, 3, 2, 3, 2, 3, 4,
                             5, 0, 1, 3, 3, 2, 0, 0, 8, 0, 1, 2, 3, 0, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [17, 12, 16, 8, 20, 21, 15, 20, 30, 16, 14, 11, 23, 18, 26,
                              14, 9, 11, 18, 15, 18, 23, 11, 17, 4, 8, 13, 17, 9, 17]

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
EXPECTED_JDG_ENTRY = {
    "code": "JDG", "slug": "jdg", "name": "사사기", "name_en": "Judges", "testament": "OT",
    "chapters": 21, "total_chapters": 21, "is_partial": False, "verse_slots": 618,
    "ko_verses": 618, "he_verses": 618, "path": "data/books/jdg.json",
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
EXPECTED_2KI_ENTRY = {
    "code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT",
    "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719,
    "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_1CH_ENTRY = {
    "code": "1CH", "slug": "1ch", "name": "역대상", "name_en": "1 Chronicles", "testament": "OT",
    "chapters": 29, "total_chapters": 29, "is_partial": False, "verse_slots": 942,
    "ko_verses": 941, "he_verses": 942, "path": "data/books/1ch.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_2CH_ENTRY = {
    "code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT",
    "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822,
    "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_EZR_ENTRY = {
    "code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT",
    "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280,
    "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_NEH_ENTRY = {
    "code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT",
    "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406,
    "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_EST_ENTRY = {
    "code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT",
    "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167,
    "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json",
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


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def parse_wlc_verse(v_el) -> str:
    """Reading text only (qere at the ketiv slot), same rules as build_job_data.py."""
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
    ap.add_argument("--data", default="data/books/job.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Job.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Job 1..30
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Job 1..30
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 45 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + 27 NT)", len(entries) == 45, str(len(entries)))
    ch_entries = [b for b in entries if b.get("code") == "JOB" or b.get("slug") == "job"]
    check("index has exactly one JOB entry", len(ch_entries) == 1, str(len(ch_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 18 OT entries before the NT entries (GEN .. JOB)", ot_count == 18, str(ot_count))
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
        check("JDG is the seventh entry (after JOS, before RUT/1SA/2SA/NT) and unchanged",
              len(entries) > 6 and entries[6] == EXPECTED_JDG_ENTRY,
              str(entries[6] if len(entries) > 6 else None))
        check("RUT is the eighth entry (after JDG, before 1SA/2SA/NT) and unchanged", len(entries) > 7 and entries[7] == EXPECTED_RUT_ENTRY,
              str(entries[7] if len(entries) > 7 else None))
        check("1SA is the ninth entry (after RUT, before 2SA/1KI/NT) and unchanged", len(entries) > 8 and entries[8] == EXPECTED_1SA_ENTRY,
              str(entries[8] if len(entries) > 8 else None))
        check("2SA is the tenth entry (after 1SA, before 1KI/NT) and unchanged", len(entries) > 9 and entries[9] == EXPECTED_2SA_ENTRY,
              str(entries[9] if len(entries) > 9 else None))
        check("1KI is the eleventh entry (after 2SA, before 2KI/NT) and unchanged", len(entries) > 10 and entries[10] == EXPECTED_1KI_ENTRY,
              str(entries[10] if len(entries) > 10 else None))
        check("2KI is the twelfth entry (after 1KI, before 1CH/NT) and unchanged", len(entries) > 11 and entries[11] == EXPECTED_2KI_ENTRY,
              str(entries[11] if len(entries) > 11 else None))
        check("1CH is the thirteenth entry (after 2KI, before 2CH/NT) and unchanged (complete 29 chapters)",
              len(entries) > 12 and entries[12] == EXPECTED_1CH_ENTRY,
              str(entries[12] if len(entries) > 12 else None))
        check("2CH is the fourteenth entry (after 1CH, before EZR/NEH/NT) and unchanged (complete 36 chapters)",
              len(entries) > 13 and entries[13] == EXPECTED_2CH_ENTRY,
              str(entries[13] if len(entries) > 13 else None))
        check("EZR is the fifteenth entry (after 2CH, before NEH/NT) and unchanged (complete 10 chapters)",
              len(entries) > 14 and entries[14] == EXPECTED_EZR_ENTRY,
              str(entries[14] if len(entries) > 14 else None))
        check("NEH is the sixteenth entry (after EZR, before EST/NT) and unchanged (complete 13 chapters)",
              len(entries) > 15 and entries[15] == EXPECTED_NEH_ENTRY,
              str(entries[15] if len(entries) > 15 else None))
        check("EST is the seventeenth entry (after NEH, before JOB/NT) and unchanged (complete 10 chapters)",
              len(entries) > 16 and entries[16] == EXPECTED_EST_ENTRY,
              str(entries[16] if len(entries) > 16 else None))
        check("JOB is the eighteenth entry (after EST, before NT)", len(entries) > 17 and entries[17].get("slug") == "job",
              str(entries[17].get("slug") if len(entries) > 17 else None))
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
    if ch_entries:
        entry = ch_entries[0]
        check("index JOB path", entry.get("path") == "data/books/job.json")
        check("index JOB slug", entry.get("slug") == "job")
        check("index JOB name", entry.get("name") == "욥기")
        check("index JOB name_en", entry.get("name_en") == "Job")
        check("index JOB testament OT", entry.get("testament") == "OT")
        check("index JOB chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index JOB total_chapters == 42", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index JOB is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index JOB editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index JOB he_is_translation = false", entry.get("he_is_translation") is False)
        check("index JOB verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index JOB ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index JOB he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code JOB", data["book"]["code"] == "JOB")
    check("book slug job", data["book"]["slug"] == "job")
    check("book name 욥기", data["book"]["name"] == "욥기")
    check("book name_en Job", data["book"].get("name_en") == "Job")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 42", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (15·30 partial · 42 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 15·30, false for 42)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='JOB'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Job.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_JOB_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Job"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected (Job 1..loaded: none — aligned 1:1 with WLC)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("Job 1..30 has no verse-number difference (no he_ref; WLC Job.xml has no KJV cross-reference note in 1..30)",
          he_ref_found == [], str(he_ref_found[:5]))
    check("chapters 1..loaded are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]),
          str([(c["chapter"], x["v"]) for c in data["chapters"] for x in c["verses"] if "he_ref" in x][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Job: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 Job has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Job 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Job 1..30)",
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
        check("sqlite JOB rows == 1068", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Job.xml (reading text, qere at the ketiv slot)", he_mismatch == 0, str(he_mismatch))
        check("Job.xml WLC verses == 1070 (whole book; 719 in 1..30 used)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Job 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Job 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Job 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Job 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_job = json.dumps(data, ensure_ascii=False)
    check("job.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_job and '"badge":"번역본"' not in raw_job)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_JOB_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("job.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 4), (1, 10), (1, 21), (1, 22),
        (2, 1), (2, 7), (2, 10), (2, 13),
        (3, 1), (3, 3), (3, 4), (3, 9), (3, 26),
        (4, 1), (4, 21),
        (5, 1), (5, 15), (5, 18), (5, 20), (5, 27),
        (6, 1), (6, 2), (6, 14), (6, 21), (6, 25), (6, 29), (6, 30),
        (7, 1), (7, 4), (7, 5), (7, 21),
        (8, 1), (8, 9), (8, 21), (8, 22),
        (9, 1), (9, 10), (9, 13), (9, 30), (9, 35),
        (10, 1), (10, 20), (10, 22),
        (11, 1), (11, 20),
        (12, 1), (12, 25),
        (13, 1), (13, 15), (13, 28),
        (14, 1), (14, 5), (14, 22),
        (15, 1), (15, 3), (15, 15), (15, 22), (15, 28), (15, 31), (15, 35),
        (16, 1), (16, 16), (17, 4), (17, 11), (17, 14), (17, 16),
        (18, 21), (19, 23), (19, 26), (19, 29),
        (20, 11), (20, 23), (21, 5), (21, 13), (21, 20), (21, 34),
        (24, 1), (24, 6), (24, 25), (25, 6),
        (26, 12), (26, 14), (27, 2), (27, 3), (27, 13), (27, 15),
        (28, 11), (28, 26), (28, 28), (30, 11), (30, 22), (30, 30),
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
    period_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("." in x["ko"] or "。" in x["ko"])
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    expected_periods = [(c, v) for (c, v) in EXPECTED_PERIOD_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Job chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (8:9 and 27:3 opening and closing in the same verse)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1..15: 3:3~3:9, 5:15, 5:20, 6:14, 6:25, 7:4, 8:21, 9:10, 15:3, 15:28 · 16..30: 17:11, 17:14, 19:23, 19:26, 21:5, 21:18, 25:6, 27:2, 27:13 — 25 verses)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Job chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Job chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period (`.`) verses in loaded Job chapters (1961): none, matches expected", period_found == expected_periods,
          f"{period_found} vs {expected_periods}")

    if loaded_n >= 15:
        x11 = vmap.get((1, 1), {})
        check("1:1 Korean text (우스 땅에 욥이라 이름하는 사람이 있었는데 … 악에서 떠난 자더라)",
              x11.get("ko") == "우스 땅에 욥이라 이름하는 사람이 있었는데 그 사람은 순전하고 정직하여 하나님을 경외하며 악에서 떠난 자더라",
              str(x11.get("ko")))
        check("1:1 WLC Hebrew text (אִישׁ הָיָה בְאֶרֶץ־עוּץ אִיּוֹב שְׁמוֹ …)",
              x11.get("he") == "אִ֛ישׁ הָיָ֥ה בְאֶֽרֶץ־ע֖וּץ אִיּ֣וֹב שְׁמ֑וֹ וְהָיָ֣ה ׀ הָאִ֣ישׁ הַה֗וּא תָּ֧ם וְיָשָׁ֛ר וִירֵ֥א אֱלֹהִ֖ים וְסָ֥ר מֵרָֽע׃",
              str(x11.get("he")))
        check("1:1 aligned 1:1 (no he_ref, no he_note)", "he_ref" not in x11 and "he_note" not in x11, str(x11)[:120])
        x121 = vmap.get((1, 21), {})
        check("1:21 ketiv/qere (יצתי + יָצָ֜אתִי · KO 가로되 내가 모태에서 적신이 나왔사온즉 …)",
              x121.get("ketiv") == "יצתי" and x121.get("qere") == "יָצָ֜אתִי"
              and "יָצָ֜אתִי" in x121.get("he", "")
              and x121.get("ko", "").startswith("가로되 내가 모태에서 적신이 나왔사온즉")
              and "케티브" in x121.get("he_note", ""),
              str(x121)[:220])
        check("1:22 Korean/Hebrew text (last verse of chapter 1 — 이 모든 일에 욥이 범죄하지 아니하고 …)",
              vmap.get((1, 22), {}).get("ko") == "이 모든 일에 욥이 범죄하지 아니하고 하나님을 향하여 어리석게 원망하지 아니하니라"
              and nfc(vmap.get((1, 22), {}).get("he", "")) == nfc("בְּכָל־זֹ֖את לֹא־חָטָ֣א אִיּ֑וֹב וְלֹא־נָתַ֥ן תִּפְלָ֖ה לֵאלֹהִֽים׃"),
              str(vmap.get((1, 22), {}))[:200])
        x33 = vmap.get((3, 3), {})
        check("3:3 Korean text keeps commas (나의 난 날이 멸망하였었더라면, 남아를 배었다 하던 그 밤도 그러하였었더라면,)",
              x33.get("ko") == "나의 난 날이 멸망하였었더라면, 남아를 배었다 하던 그 밤도 그러하였었더라면,",
              str(x33.get("ko")))
        x89 = vmap.get((8, 9), {})
        check("8:9 Korean text keeps parentheses ((우리는 어제부터 있었을 뿐이라 … 그림자와 같으니라))",
              x89.get("ko") == "(우리는 어제부터 있었을 뿐이라 지식이 망매하니 세상에 있는 날이 그림자와 같으니라)",
              str(x89.get("ko")))
        x1020 = vmap.get((10, 20), {})
        check("10:20 ketiv/qere two pairs (יחדל + וַחֲדָ֑ל · ישית + וְשִׁ֥ית · ketiv 'יחדל ישית' · qere 'וַחֲדָ֑ל וְשִׁ֥ית')",
              x1020.get("ketiv") == "יחדל ישית" and x1020.get("qere") == "וַחֲדָ֑ל וְשִׁ֥ית"
              and "וַחֲדָ֑ל" in x1020.get("he", "") and "וְשִׁ֥ית" in x1020.get("he", "")
              and "케티브" in x1020.get("he_note", ""),
              str(x1020)[:220])
        x1315 = vmap.get((13, 15), {})
        check("13:15 ketiv/qere (לא + ל֣וֹ · KO 그가 나를 죽이시리니 내가 소망이 없노라 … · he carries the qere ל֣וֹ)",
              x1315.get("ketiv") == "לא" and x1315.get("qere") == "ל֣וֹ"
              and "ל֣וֹ אֲיַחֵ֑ל" in x1315.get("he", "")
              and x1315.get("ko") == "그가 나를 죽이시리니 내가 소망이 없노라 그러나 그의 앞에서 내 행위를 변백하리라",
              str(x1315)[:220])
        x1531 = vmap.get((15, 31), {})
        check("15:31 ketiv/qere (בשו + בַּשָּׁ֣יו)",
              x1531.get("ketiv") == "בשו" and x1531.get("qere") == "בַּשָּׁ֣יו"
              and "בַּשָּׁ֣יו" in x1531.get("he", ""),
              str(x1531)[:220])
        check("15:35 Korean/Hebrew text (last verse of batch 1 — 그들은 악한 생각을 배고 … 마음에 궤휼을 예비한다 하였느니라)",
              vmap.get((15, 35), {}).get("ko") == "그들은 악한 생각을 배고 불의를 낳으며 마음에 궤휼을 예비한다 하였느니라"
              and nfc(vmap.get((15, 35), {}).get("he", "")) == nfc("הָרֹ֣ה עָ֭מָל וְיָ֣לֹד אָ֑וֶן וּ֝בִטְנָ֗ם תָּכִ֥ין מִרְמָֽה׃")
              and "he_ref" not in vmap.get((15, 35), {}),
              str(vmap.get((15, 35), {}))[:200])
        check("chapters 1..15 have 22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35 verse slots (369; KRV 369; WLC 369)",
              [c["verse_count"] for c in data["chapters"][:15]] == [22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35]
              and [c["ko_count"] for c in data["chapters"][:15]] == [22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35]
              and [c["he_count"] for c in data["chapters"][:15]] == [22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35]
              and sum(c["verse_count"] for c in data["chapters"][:15]) == 369
              and sum(c["ko_count"] for c in data["chapters"][:15]) == 369
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:15]),
              f"{[c['verse_count'] for c in data['chapters'][:15]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..15: 18 ketiv/qere verses (19 pairs; 10:20 two pairs); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 15 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 1 <= r[0] <= 15)
              and len([r for r in EXPECTED_QERE if 1 <= r[0] <= 15]) == 18
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 1 <= r[0] <= 15) == 19
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 15 and ("ketiv" in x or "qere" in x))))
        for ref, ket, qer in [
            ((1, 4), 'אחיתיהם', 'אַחְיֽוֹתֵיהֶ֔ם'),
            ((1, 10), 'את', 'אַ֠תָּה'),
            ((1, 21), 'יצתי', 'יָצָ֜אתִי'),
            ((2, 7), 'עד', 'וְעַ֥ד'),
            ((5, 18), 'וידו', 'וְיָדָ֥יו'),
            ((6, 2), 'והיתי', 'וְ֝הַוָּתִ֗י'),
            ((6, 21), 'לא', 'ל֑וֹ'),
            ((6, 29), 'ושבי', 'וְשׁ֥וּבוּ'),
            ((7, 1), 'על', 'עֲלֵי'),
            ((7, 5), 'וגיש', 'וְג֣וּשׁ'),
            ((9, 13), 'תחתו', 'תַּחְתָּ֥יו'),
            ((9, 30), 'במו', 'בְמֵי'),
            ((13, 15), 'לא', 'ל֣וֹ'),
            ((14, 5), 'חקו', 'חֻקָּ֥יו'),
            ((15, 15), 'בקדשו', 'בִּ֭קְדֹשָׁיו'),
            ((15, 22), 'וצפו', 'וְצָפ֖וּי'),
            ((15, 31), 'בשו', 'בַּשָּׁ֣יו'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("chapters 1..15: 369/369 verses end with sof pasuq · paseq 34 verses · maqqef 267 verses",
              sum(1 for c in data["chapters"][:15] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 369
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if PASEQ in x["he"]) == 34
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if MAQQEF in x["he"]) == 267,
              f"sof {sum(1 for c in data['chapters'][:15] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:15] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:15] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..15: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][:15] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapters 1..15: 16 comma verses (27 commas) · 1 parenthesis verse (8:9) · no bracket/ellipsis/quote/period",
              sum(1 for c in data["chapters"][:15] for x in c["verses"] if x["ko"] is not None and "," in x["ko"]) == 16
              and sum(x["ko"].count(",") for c in data["chapters"][:15] for x in c["verses"] if x["ko"] is not None) == 27
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if x["ko"] is not None and "(" in x["ko"]) == 1
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if x["ko"] is not None and ")" in x["ko"]) == 1
              and all(not any(ch in x["ko"] for ch in ["[", "]", "「", "」", ".", "…"]) for c in data["chapters"][:15] for x in c["verses"] if x["ko"] is not None))
        check("chapters 1..15: all aligned 1:1 with WLC (no he_ref; 0 verse-number differences)",
              sum(1 for c in data["chapters"][:15] for x in c["verses"] if "he_ref" in x) == 0
              and sum(1 for c in data["chapters"][:15] for x in c["verses"] if "절 번호 차이" in x.get("he_note", "")) == 0)
        check("batch 1 chapters 1..15 intact: 369 slots, 369 KRV, 369 WLC, no omission, total_chapters 42, is_partial true at 15",
              sum(c["verse_count"] for c in data["chapters"][:15]) == 369
              and sum(c["ko_count"] for c in data["chapters"][:15]) == 369
              and sum(c["he_count"] for c in data["chapters"][:15]) == 369
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 42
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:15])
              and data["counts"]["ko_omitted"] == [],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    if loaded_n >= 30:
        x1616 = vmap.get((16, 16), {})
        check("16:16 ketiv/qere (חמרמרה + חֳ֭מַרְמְרוּ · KO 내 얼굴은 울음으로 붉었고 …)",
              x1616.get("ketiv") == "חמרמרה" and x1616.get("qere") == "חֳ֭מַרְמְרוּ"
              and "חֳ֭מַרְמְרוּ" in x1616.get("he", "")
              and x1616.get("ko") == "내 얼굴은 울음으로 붉었고 내 눈꺼풀에는 죽음의 그늘이 있구나"
              and "케티브" in x1616.get("he_note", ""),
              str(x1616)[:220])
        x2614 = vmap.get((26, 14), {})
        check("26:14 ketiv/qere two pairs (דרכו + דְּרָכָ֗יו · גבורתו + גְּ֝בוּרוֹתָ֗יו · ketiv 'דרכו גבורתו' · qere 'דְּרָכָ֗יו גְּ֝בוּרוֹתָ֗יו')",
              x2614.get("ketiv") == "דרכו גבורתו" and x2614.get("qere") == "דְּרָכָ֗יו גְּ֝בוּרוֹתָ֗יו"
              and "דְּרָכָ֗יו" in x2614.get("he", "") and "גְּ֝בוּרוֹתָ֗יו" in x2614.get("he", "")
              and "케티브" in x2614.get("he_note", ""),
              str(x2614)[:220])
        x273 = vmap.get((27, 3), {})
        check("27:3 Korean text keeps parentheses ((나의 생명이 아직 내 속에 완전히 있고 … 내 코에 있느니라))",
              x273.get("ko") == "(나의 생명이 아직 내 속에 완전히 있고 하나님의 기운이 오히려 내 코에 있느니라)",
              str(x273.get("ko")))
        x1711 = vmap.get((17, 11), {})
        check("17:11 Korean text keeps the comma (나의 날이 지나갔고 내 경영, 내 마음의 사모하는바가 다 끊어졌구나)",
              x1711.get("ko") == "나의 날이 지나갔고 내 경영, 내 마음의 사모하는바가 다 끊어졌구나",
              str(x1711.get("ko")))
        x3030 = vmap.get((30, 30), {})
        check("30:30 Korean/Hebrew text (last verse of batch 2 — 내 가죽은 검어져서 떨어졌고 내 뼈는 열기로하여 탔구나)",
              x3030.get("ko") == "내 가죽은 검어져서 떨어졌고 내 뼈는 열기로하여 탔구나"
              and nfc(x3030.get("he", "")) == nfc("ע֭וֹרִי שָׁחַ֣ר מֵעָלָ֑י וְעַצְמִי־חָ֝֗רָה מִנִּי־חֹֽרֶב׃")
              and "he_ref" not in x3030,
              str(x3030)[:200])
        check("chapters 16..30 have 22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31 verse slots (350; KRV 350; WLC 350)",
              [c["verse_count"] for c in data["chapters"][15:30]] == [22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31]
              and [c["ko_count"] for c in data["chapters"][15:30]] == [22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31]
              and [c["he_count"] for c in data["chapters"][15:30]] == [22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31]
              and sum(c["verse_count"] for c in data["chapters"][15:30]) == 350
              and sum(c["ko_count"] for c in data["chapters"][15:30]) == 350
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][15:30]),
              f"{[c['verse_count'] for c in data['chapters'][15:30]]}")
        check("chapters 16..30: 12 ketiv/qere verses (13 pairs; 26:14 two pairs); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 16 <= r[0] <= 30 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 16 <= r[0] <= 30)
              and len([r for r in EXPECTED_QERE if 16 <= r[0] <= 30]) == 12
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 16 <= r[0] <= 30) == 13
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 16 <= r[0] <= 30 and ("ketiv" in x or "qere" in x))))
        for ref, ket, qer in [
            ((16, 16), 'חמרמרה', 'חֳ֭מַרְמְרוּ'),
            ((19, 29), 'שדין', 'שַׁדּֽוּן'),
            ((20, 11), 'עלומו', 'עֲלוּמָ֑יו'),
            ((21, 13), 'יבלו', 'יְכַלּ֣וּ'),
            ((21, 20), 'עינו', 'עֵינָ֣יו'),
            ((24, 1), 'וידעו', 'וְ֝יֹדְעָ֗יו'),
            ((24, 6), 'יקצירו', 'יִקְצ֑וֹרוּ'),
            ((26, 12), 'ובתובנתו', 'וּ֝בִתְבוּנָת֗וֹ'),
            ((27, 15), 'שרידו', 'שְׂ֭רִידָיו'),
            ((30, 11), 'יתרו', 'יִתְרִ֣י'),
            ((30, 22), 'תשוה', 'תּוּשִׁיָּֽה'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("chapters 16..30: 350/350 verses end with sof pasuq · paseq 29 verses (31 marks) · maqqef 204 verses",
              sum(1 for c in data["chapters"][15:30] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 350
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if PASEQ in x["he"]) == 29
              and sum(x["he"].count(PASEQ) for c in data["chapters"][15:30] for x in c["verses"]) == 31
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if MAQQEF in x["he"]) == 204,
              f"sof {sum(1 for c in data['chapters'][15:30] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][15:30] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][15:30] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 16..30: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][15:30] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapters 16..30: 9 comma verses (12 commas) · 1 parenthesis verse (27:3) · no bracket/ellipsis/quote/period",
              sum(1 for c in data["chapters"][15:30] for x in c["verses"] if x["ko"] is not None and "," in x["ko"]) == 9
              and sum(x["ko"].count(",") for c in data["chapters"][15:30] for x in c["verses"] if x["ko"] is not None) == 12
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if x["ko"] is not None and "(" in x["ko"]) == 1
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if x["ko"] is not None and ")" in x["ko"]) == 1
              and all(not any(ch in x["ko"] for ch in ["[", "]", "「", "」", ".", "…"]) for c in data["chapters"][15:30] for x in c["verses"] if x["ko"] is not None))
        check("chapters 16..30: all aligned 1:1 with WLC (no he_ref; 0 verse-number differences)",
              sum(1 for c in data["chapters"][15:30] for x in c["verses"] if "he_ref" in x) == 0
              and sum(1 for c in data["chapters"][15:30] for x in c["verses"] if "절 번호 차이" in x.get("he_note", "")) == 0)
        check("batch 2 chapters 16..30 added: 350 slots, 350 KRV, 350 WLC, cumulative 719 slots (1..30), no omission, is_partial true at 30",
              sum(c["verse_count"] for c in data["chapters"][:30]) == 719
              and sum(c["ko_count"] for c in data["chapters"][:30]) == 719
              and sum(c["he_count"] for c in data["chapters"][:30]) == 719
              and loaded_n == 30 and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 42
              and data["counts"]["ko_omitted"] == [])

    qere_in_data = sorted(ref for ref, x in vmap.items() if "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (Job 1..30: 30 verses / 32 pairs; 10:20 and 26:14 two pairs each)",
          qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    ketiv_only_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x)
    expected_ketiv_only_refs = sorted(ref for ref in EXPECTED_KETIV_ONLY if ref[0] <= loaded_n)
    check("ketiv-only (empty qere) verses in loaded chapters match expected (none in Job 1..30)",
          ketiv_only_in_data == expected_ketiv_only_refs,
          f"{ketiv_only_in_data} vs {expected_ketiv_only_refs}")
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    expected_qere_only_refs = sorted(ref for ref in EXPECTED_QERE_ONLY if ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters match expected (none in Job 1..30)",
          qere_only_refs == expected_qere_only_refs, f"{qere_only_refs} vs {expected_qere_only_refs}")
    for ref in expected_qere_only_refs:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} qere-only verse: he carries {EXPECTED_QERE_ONLY[ref]} and has no ketiv/qere/he_note fields",
              EXPECTED_QERE_ONLY[ref] in x.get("he", "") and "ketiv" not in x and "qere" not in x and "he_note" not in x,
              str(x)[:200])

    check("ko_omitted verses in loaded Job chapters match expected (none)",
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
