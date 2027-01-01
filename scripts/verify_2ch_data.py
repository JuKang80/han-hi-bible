#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 2 Chronicles sequential data (data/books/2ch.json).

Complete state: chapters 1..36 — the whole book (batch 4 of 4 — is_partial
false, total_chapters 36, 822 slots, 822 WLC verses, 822 KRV rows). Batch 1
was 1..10 (220 slots), batch 2 was 1..20 (430 slots), batch 3 was 1..30 (660
slots). This file audits the loaded 1..N state (currently N = 36).

Checks (exit non-zero on any failure):
  1. index.json 2CH entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 36, is_partial false at loaded 36)
     + 2ch.json structure, chapters 1..N, contiguous verse numbers;
     GEN..2KI (first twelve OT books unchanged, 2KI twelfth) + 1CH (thirteenth,
     complete 29 chapters) and 2CH (fourteenth, after 1CH) before the 27 NT
     entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 2 Chronicles has no omission anywhere
     (ko_omitted: none; all 36 chapters contiguous, 822 sqlite rows).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 2 Chronicles has no
     exception (822/822 WLC verses in the whole book).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 822 2 Chronicles rows; in the 822 slots of
     chapters 1..36 all 822 KRV rows are present.
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 2Chr.xml (openscriptures/morphhb, when --wlc is given) under the
     versification-aware slot → WLC mapping below. Every WLC verse 1..36 is
     used once across the 822 slots (chapters 1 and 3..13 aligned 1:1; chapter
     2 mapped: KRV 2:1 = WLC 1:18, KRV 2:2..18 = WLC 2:1..17; chapter 14
     mapped: KRV 14:1 = WLC 13:23, KRV 14:2..15 = WLC 14:1..14; chapters
     15..36 aligned 1:1).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (2 Chronicles 1..36: 822 slots / 822 KRV
     rows / 822 WLC verses, 36 of 36 chapters — complete; batch 1: 220; batch
     2: 210; batch 3: 230; batch 4: 162; whole book 822/822/822).
  8. The comma verses 2:7, 2:14, 9:7, 24:14 and the parenthesis verses 9:10
     (opening) and 9:11 (closing) are kept verbatim; 2 Chronicles 1..36 has no
     period `.`, no square bracket, no ellipsis and no 낫표 (1961). Chapters
     11..20 add no punctuation; 21..30 add only the comma at 24:14 (chapters
     31..36 add nothing).
  9. Ketiv/qere: chapters 1..10 have 9 ketiv/qere verses (9 pairs, slot = WLC
     verse — all in chapters 3..9): 3:17, 4:11, 5:12, 5:13, 7:6, 8:10, 8:18,
     9:10, 9:29. Chapters 11..20 add 6 verses / 6 pairs (slot = WLC verse; none
     in the shifted chapter 14): 11:18, 13:14, 13:19, 17:8, 18:8, 18:33.
     Chapters 21..30 add 11 verses / 11 pairs (all 1:1): 24:25, 24:27, 25:17,
     26:3, 26:7, 26:11, 26:21, 29:8, 29:13, 29:14, 29:28. Chapters 31..36 add
     12 verses / 12 pairs (all 1:1): 31:12, 31:13, 32:21, 33:16, 34:5, 34:6,
     34:9, 34:22, 34:25, 35:3, 35:9, 36:17 — cumulative 1..36: 38 verses / 38
     pairs. No ketiv-only (empty qere) verse and no qere-only verse anywhere in
     2 Chronicles. `he` carries the qere reading and ketiv/qere verses keep
     ketiv, qere and he_note fields.
 10. Versification: chapter 1 (1:1..17) and chapters 3..10 are aligned 1:1 with
     WLC — no he_ref. Chapter 2 shifts at its first verse — 개역한글 2:1 = WLC
     1:18 (1 verse) and 개역한글 2:2..18 = WLC 2:1..17 (17 verses) — 18 he_ref
     verses in chapter 2, confirmed by the WLC KJV cross-reference notes
     (WLC 1:18 → KJV 2Chr.2.1, WLC 2:1 → KJV 2Chr.2.2 … WLC 2:17 → KJV
     2Chr.2.18) and the matching content (WLC 1:18 וַיֹּאמֶר שְׁלֹמֹה לִבְנוֹת
     בַּיִת = KRV 2:1 솔로몬이 여호와의 이름을 위하여 전을 건축하고 …; WLC 2:1
     וַיִּסְפֹּר שְׁלֹמֹה שִׁבְעִים אֶלֶף אִישׁ סַבָּל = KRV 2:2 솔로몬이
     이에 담군 칠만 …). Chapters 11..13:1..22 and 15..36 are aligned 1:1 with
     WLC — no he_ref. Chapter 14 shifts — 개역한글 14:1 = WLC 13:23 (1 verse)
     and 개역한글 14:2..15 = WLC 14:1..14 (14 verses) — 15 he_ref verses in
     chapter 14, confirmed by the WLC KJV cross-reference notes (WLC 13:23 →
     KJV 2Chr.14.1, WLC 14:1 → KJV 2Chr.14.2 … WLC 14:14 → KJV 2Chr.14.15)
     and the matching content. Cumulative 1..36: 33 he_ref verses (18 in ch2
     + 15 in ch14; 21..36 add none).
 11. Special marks (WLC 4.20 2 Chronicles 1..36):
     - no reversed nun (U+05C6 ׆) anywhere in 2 Chronicles;
     - no puncta extraordinaria (U+05C4/U+05C5) anywhere in 2 Chronicles;
     - no large/small letters and no suspended letter anywhere in 2 Chronicles;
     - paseq / maqqef presence as pinned from the source (1..10: paseq 24
       verses · maqqef 190 verses, by 개역한글 slot chapter: paseq
       2, 2, 1, 3, 1, 6, 3, 2, 3, 1 · maqqef 16, 14, 12, 16, 13, 38, 20, 16,
       30, 15; 11..20: paseq 18 verses · maqqef 184 verses, by slot chapter:
       paseq 0, 3, 3, 1, 2, 1, 1, 2, 1, 4 · maqqef 22, 16, 18, 13, 17, 14,
       15, 28, 10, 31; 21..30: paseq 22 verses · maqqef 215 verses, by slot
       chapter: paseq 5, 0, 3, 5, 1, 3, 0, 1, 0, 4 · maqqef 20, 12, 20, 25,
       26, 22, 8, 24, 33, 25; 31..36: paseq 16 verses · maqqef 139 verses, by
       slot chapter: paseq 2, 2, 2, 6, 3, 1 · maqqef 17, 32, 20, 31, 20, 19;
       cumulative 1..36: paseq 80 · maqqef 728);
     - no-sof-pasuq exception: none in the whole book (822/822).

Usage:
  python3 scripts/verify_2ch_data.py \\
      --data data/books/2ch.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Chr.xml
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
EXPECTED_WLC_2CH_SHA256 = "507294e8ca0fcf31ec25fe62fa24a7f2581f53116519bf08cfe96ff85e9c99fb"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 822
EXPECTED_KRV_VERSES = 822
TOTAL_CHAPTERS = 36
BATCH_CHAPTERS = 36
BATCH_BOUNDARIES = (10, 20, 30, 36)
# WLC 2Chr.xml chapter verse counts for all 36 chapters (822 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    18, 17, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 23, 14, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]
# KRV 1961 chapter verse counts (pinned sqlite has 822 rows, 36 contiguous
# chapters; ch1 17 vs WLC 18 and ch2 18 vs WLC 17 differ — mapped; ch13 22
# vs WLC 23 and ch14 15 vs WLC 14 differ too — mapped in wlc_refs_for below).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    17, 18, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 22, 15, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
# Chapter 1 has 17 slots (WLC 1:1..17), chapter 2 has 18 slots (slot 2:1 =
# WLC 1:18, slots 2:2..18 = WLC 2:1..17); ch3..13 are 1:1 (chapter 13 has
# 22 slots = WLC 13:1..22); chapter 14 has 15 slots (slot 14:1 = WLC 13:23,
# slots 14:2..15 = WLC 14:1..14); ch15..36 are 1:1.
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    17, 18, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 22, 15, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]

# WLC 4.20 2 Chronicles: every verse ends with sof pasuq (no exception, 822/822).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# 2 Chronicles 1..36 has no joined slot (no slot carries two WLC verses);
# the versification shifts are the chapter 1→2 and 13→14 boundaries
# (chapters 21..36 are aligned 1:1 with WLC).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10: KRV 1:1..17 = WLC 1:1..17 (aligned 1:1, no he_ref), then
    KRV 2:1 = WLC 1:18 and KRV 2:2..18 = WLC 2:1..17 (18 he_ref verses in
    chapter 2). Chapters 3..10 are aligned 1:1 with WLC (no he_ref).
    Chapters 11..20: chapters 11, 12 and 13:1..22 are aligned 1:1 with WLC,
    then KRV 14:1 = WLC 13:23 and KRV 14:2..15 = WLC 14:1..14 (15 he_ref verses
    in chapter 14). Chapters 15..36 are aligned 1:1 with WLC (no he_ref).
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside 2 Chronicles (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if ch == 2:
        if v == 1:
            return ((1, 18),)      # 개역한글 2:1 = WLC 1:18 (KJV 2Chr.2.1)
        return ((2, v - 1),)       # 개역한글 2:2..18 = WLC 2:1..17
    if ch == 14:
        if v == 1:
            return ((13, 23),)     # 개역한글 14:1 = WLC 13:23 (KJV 2Chr.14.1)
        return ((14, v - 1),)      # 개역한글 14:2..15 = WLC 14:1..14
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (chapters 1..36): KRV 2:1 = WLC 1:18 and KRV
# 2:2..18 = WLC 2:1..17 (18 he_ref verses in chapter 2); KRV 14:1 = WLC 13:23
# and KRV 14:2..15 = WLC 14:1..14 (15 he_ref verses in chapter 14); all other
# chapters of 1..36 are aligned 1:1 with WLC (no he_ref; 21..36 add none).
# Cumulative: 33.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 2 Chronicles 1..36 (slot = 개역한글 chapter:verse; all in
# chapters where slot = WLC verse — none in the shifted chapters 2 and 14):
# (chapter, verse) -> [(ketiv, qere), ...]. 1..10: 9 verses / 9 pairs;
# 11..20: 6 verses / 6 pairs (11:18, 13:14, 13:19, 17:8, 18:8, 18:33);
# 21..30: 11 verses / 11 pairs (24:25, 24:27, 25:17, 26:3, 26:7, 26:11,
# 26:21, 29:8, 29:13, 29:14, 29:28); 31..36: 12 verses / 12 pairs (31:12,
# 31:13, 32:21, 33:16, 34:5, 34:6, 34:9, 34:22, 34:25, 35:3, 35:9, 36:17);
# cumulative 1..36: 38 verses / 38 pairs (whole book).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (3, 17): [('הימיני', 'הַיְמָנִי֙')],
    (4, 11): [('חירם', 'חוּרָ֗ם')],
    (5, 12): [('מחצררים', 'מַחְצְרִ֖ים')],
    (5, 13): [('למחצצרים', 'לַמְחַצְּרִ֨ים')],
    (7, 6): [('מחצצרים', 'מַחְצְרִ֣ים')],
    (8, 10): [('הנציבים', 'הַנִּצָּבִ֛ים')],
    (8, 18): [('אוניות', 'אֳנִיּ֗וֹת')],
    (9, 10): [('חירם', 'חוּרָם֙')],
    (9, 29): [('יעדי', 'יֶעְדּ֣וֹ')],
    (11, 18): [('בן', 'בַּת')],
    (13, 14): [('מחצצרים', 'מַחְצְרִ֖ים')],
    (13, 19): [('עפרון', 'עֶפְרַ֖יִן')],
    (17, 8): [('ושמרימות', 'וּשְׁמִֽירָמ֡וֹת')],
    (18, 8): [('מיכהו', 'מִיכָ֥יְהוּ')],
    (18, 33): [('ידיך', 'יָדְךָ֛')],
    (24, 25): [('במחליים', 'בְּמַחֲלוּיִ֣ם')],
    (24, 27): [('ורב', 'יִ֧רֶ֞ב')],
    (25, 17): [('לך', 'לְכָ֖ה')],
    (26, 3): [('יכיליה', 'יְכָלְיָ֖ה')],
    (26, 7): [('הערביים', 'הָֽעַרְבִ֛ים')],
    (26, 11): [('יעואל', 'יְעִיאֵ֣ל')],
    (26, 21): [('החפשות', 'הַֽחָפְשִׁית֙')],
    (29, 8): [('לזועה', 'לְזַֽעֲוָה֙')],
    (29, 13): [('ויעואל', 'וִיעִיאֵ֑ל')],
    (29, 14): [('יחואל', 'יְחִיאֵ֣ל')],
    (29, 28): [('מחצצרים', 'מַחְצְרִ֑ים')],
    (31, 12): [('כונניהו', 'כָּֽנַנְיָ֣הוּ')],
    (31, 13): [('כונניהו', 'כָּֽנַנְיָ֨הוּ֙')],
    (32, 21): [('ומיציאו', 'וּמִֽיצִיאֵ֣י')],
    (33, 16): [('ויכן', 'וַיִּ֨בֶן֙')],
    (34, 5): [('מזבחותים', 'מִזְבְּחוֹתָ֑ם')],
    (34, 6): [('בהר בתיהם', 'בְּחַרְבֹתֵיהֶ֖ם')],
    (34, 9): [('וישבי', 'וַיָּשֻׁ֖בוּ')],
    (34, 22): [('תוקהת', 'תָּקְהַ֗ת')],
    (34, 25): [('ויקטירו', 'וַֽיְקַטְּרוּ֙')],
    (35, 3): [('המבונים', 'הַמְּבִינִ֨ים')],
    (35, 9): [('וכונניהו', 'וְ֠כָֽנַנְיָהוּ')],
    (36, 17): [('כשדיים', 'כַּשְׂדִּ֗ים')],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# none anywhere in 2 Chronicles.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Qere-only verses in 2 Chronicles (variant note with a qere reading and no
# ketiv word): none anywhere in 2 Chronicles.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
# Parentheses printed in the 1961 text: 9:10 (opening) and 9:11 (closing).
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(9, 10), (9, 11)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(2, 7), (2, 14), (9, 7), (24, 14)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
# Period `.` printed in the 1961 text: none in the whole book (1..36).
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC 2Chr.xml, slot chapters 1..36).
EXPECTED_PASEQ_BY_CHAPTER = [2, 2, 1, 3, 1, 6, 3, 2, 3, 1, 0, 3, 3, 1, 2, 1, 1, 2, 1, 4, 5, 0, 3, 5, 1, 3, 0, 1, 0, 4, 2, 2, 2, 6, 3, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [16, 14, 12, 16, 13, 38, 20, 16, 30, 15, 22, 16, 18, 13, 17, 14, 15, 28, 10, 31, 20, 12, 20, 25, 26, 22, 8, 24, 33, 25, 17, 32, 20, 31, 20, 19]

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
    """Reading text only (qere at the ketiv slot), same rules as build_2ch_data.py."""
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
    ap.add_argument("--data", default="data/books/2ch.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/2Chr.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in 2 Chronicles
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in 2 Chronicles
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    ch_entries = [b for b in entries if b.get("code") == "2CH" or b.get("slug") == "2ch"]
    check("index has exactly one 2CH entry", len(ch_entries) == 1, str(len(ch_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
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
        check("2CH is the fourteenth entry (after 1CH, before NT)", len(entries) > 13 and entries[13].get("slug") == "2ch",
              str(entries[13].get("slug") if len(entries) > 13 else None))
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
        check("index 2CH path", entry.get("path") == "data/books/2ch.json")
        check("index 2CH slug", entry.get("slug") == "2ch")
        check("index 2CH name", entry.get("name") == "역대하")
        check("index 2CH name_en", entry.get("name_en") == "2 Chronicles")
        check("index 2CH testament OT", entry.get("testament") == "OT")
        check("index 2CH chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 2CH total_chapters == 36", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 2CH is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 2CH editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 2CH he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 2CH verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 2CH ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 2CH he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 2CH", data["book"]["code"] == "2CH")
    check("book slug 2ch", data["book"]["slug"] == "2ch")
    check("book name 역대하", data["book"]["name"] == "역대하")
    check("book name_en 2 Chronicles", data["book"].get("name_en") == "2 Chronicles")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 36", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20·30 partial · 36 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20·30, false for 36)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='2CH'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 2Chr.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_2CH_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="2Chr"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected (1..30: 33 = chapter 2 (18: 2:1 = WLC 1:18 · 2:2..18 = WLC 2:1..17) + chapter 14 (15: 14:1 = WLC 13:23 · 14:2..15 = WLC 14:1..14); 21..30 add none)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapter 2 and chapter 14",
          not any(c not in (2, 14) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (2, 14)][:5]))
    check("chapters other than 2 and 14 (in 1..loaded) are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (2, 14) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (2, 14)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (2 Chronicles: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 2 Chronicles has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 2 Chronicles 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 2 Chronicles 1..36)",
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
        check("sqlite 2CH rows == 822", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 2Chr.xml (reading text, qere at the ketiv slot)", he_mismatch == 0, str(he_mismatch))
        check("2Chr.xml WLC verses == 822", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 2Chr 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 2 Chronicles 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 2 Chronicles 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 2 Chronicles 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_2ch = json.dumps(data, ensure_ascii=False)
    check("2ch.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_2ch and '"badge":"번역본"' not in raw_2ch)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_2CH_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("2ch.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 17),
        (2, 1), (2, 2), (2, 7), (2, 14), (2, 18),
        (3, 1), (3, 17),
        (4, 1), (4, 11),
        (5, 1), (5, 12), (5, 13),
        (6, 1), (6, 16), (6, 42),
        (7, 1), (7, 6),
        (8, 1), (8, 10), (8, 18),
        (9, 1), (9, 7), (9, 10), (9, 11), (9, 29), (9, 31),
        (10, 1), (10, 19),
        (11, 1), (11, 18), (11, 23),
        (12, 1), (12, 7), (12, 16),
        (13, 1), (13, 14), (13, 19), (13, 22),
        (14, 1), (14, 2), (14, 15),
        (15, 1), (16, 4), (17, 8),
        (18, 8), (18, 33), (19, 3),
        (20, 1), (20, 37),
        (21, 1), (21, 20),
        (22, 1), (22, 12),
        (23, 1), (23, 21),
        (24, 1), (24, 14), (24, 25), (24, 27),
        (25, 1), (25, 17),
        (26, 1), (26, 3), (26, 7), (26, 11), (26, 21),
        (27, 1), (27, 9),
        (28, 1), (28, 27),
        (29, 1), (29, 8), (29, 13), (29, 14), (29, 28),
        (30, 1), (30, 27),
        (31, 1), (31, 12), (31, 13), (31, 21),
        (32, 1), (32, 21), (32, 33),
        (33, 1), (33, 16), (33, 25),
        (34, 1), (34, 5), (34, 6), (34, 9), (34, 22), (34, 25), (34, 33),
        (35, 1), (35, 3), (35, 9), (35, 27),
        (36, 1), (36, 17), (36, 23),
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
    check("bracketed verses in loaded 2 Chronicles chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (9:10 opening, 9:11 closing)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (2:7, 2:14, 9:7, 24:14 — whole book 4)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded 2 Chronicles chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 2 Chronicles chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period (`.`) verses in loaded 2 Chronicles chapters (1961): none, matches expected", period_found == expected_periods,
          f"{period_found} vs {expected_periods}")

    if loaded_n >= 10:
        x11 = vmap.get((1, 1), {})
        check("1:1 Korean text (다윗의 아들 솔로몬의 왕위가 견고하여가며 …)",
              x11.get("ko") == '다윗의 아들 솔로몬의 왕위가 견고하여가며 그 하나님 여호와께서 저와 함께하사 심히 창대케 하시니라',
              str(x11.get("ko")))
        check("1:1 WLC Hebrew text (וַיִּתְחַזֵּק שְׁלֹמֹה בֶן־דָּוִיד …)",
              x11.get("he") == 'וַיִּתְחַזֵּ֛ק שְׁלֹמֹ֥ה בֶן־דָּוִ֖יד עַל־מַלְכוּת֑וֹ וַיהוָ֤ה אֱלֹהָיו֙ עִמּ֔וֹ וַֽיְגַדְּלֵ֖הוּ לְמָֽעְלָה׃',
              str(x11.get("he")))
        x117 = vmap.get((1, 17), {})
        check("1:17 Korean text (last verse of chapter 1 — … 그 손으로 내어 왔었더라) and aligned 1:1 (no he_ref)",
              x117.get("ko", "").endswith("그 손으로 내어 왔었더라") and "he_ref" not in x117,
              str(x117)[-120:])
        x21 = vmap.get((2, 1), {})
        check("2:1 = WLC 1:18 (he_ref 1:18 · KO 솔로몬이 여호와의 이름을 위하여 전을 건축하고 … · HE וַיֹּאמֶר שְׁלֹמֹה לִבְנ֥וֹת בַּיִת …)",
              x21.get("he_ref") == "1:18"
              and x21.get("ko") == "솔로몬이 여호와의 이름을 위하여 전을 건축하고 자기 권영을 위하여 궁궐 건축하기를 결심하니라"
              and x21.get("he") == "וַיֹּ֣אמֶר שְׁלֹמֹ֗ה לִבְנ֥וֹת בַּ֨יִת֙ לְשֵׁ֣ם יְהוָ֔ה וּבַ֖יִת לְמַלְכוּתֽוֹ׃"
              and "개역한글 2:1 = 히브리어 WLC 1:18" in x21.get("he_note", ""),
              str(x21)[:220])
        x22 = vmap.get((2, 2), {})
        check("2:2 = WLC 2:1 (he_ref 2:1 · KO 솔로몬이 이에 담군 칠만 … · HE וַיִּסְפֹּר שְׁלֹמֹה …)",
              x22.get("he_ref") == "2:1"
              and x22.get("ko") == "솔로몬이 이에 담군 칠만과 산에 올라 작벌할 자 팔만과 일을 감독할 자 삼천 육백을 뽑고"
              and x22.get("he") == "וַיִּסְפֹּ֨ר שְׁלֹמֹ֜ה שִׁבְעִ֥ים אֶ֨לֶף֙ אִ֣ישׁ סַבָּ֔ל וּשְׁמוֹנִ֥ים אֶ֛לֶף אִ֖ישׁ חֹצֵ֣ב בָּהָ֑ר וּמְנַצְּחִ֣ים עֲלֵיהֶ֔ם שְׁלֹ֥שֶׁת אֲלָפִ֖ים וְשֵׁ֥שׁ מֵאֽוֹת׃"
              and "개역한글 2:2 = 히브리어 WLC 2:1" in x22.get("he_note", ""),
              str(x22)[:220])
        x218 = vmap.get((2, 18), {})
        check("2:18 = WLC 2:17 (he_ref 2:17 · last verse of chapter 2 — … 일을 시키게 하였더라)",
              x218.get("he_ref") == "2:17"
              and x218.get("ko", "").endswith("백성들에게 일을 시키게 하였더라")
              and x218.get("he", "").endswith("לְהַעֲבִ֥יד אֶת־הָעָֽם׃")
              and "개역한글 2:18 = 히브리어 WLC 2:17" in x218.get("he_note", ""),
              str(x218)[-200:])
        check("3:1 aligned 1:1 again (no he_ref after the shift; 3..10 1:1)",
              "he_ref" not in vmap.get((3, 1), {}) and "절 번호 차이" not in vmap.get((3, 1), {}).get("he_note", ""),
              str(vmap.get((3, 1), {}))[:120])
        for ref, ket, qer in [
            ((3, 17), 'הימיני', 'הַיְמָנִי֙'),
            ((4, 11), 'חירם', 'חוּרָ֗ם'),
            ((5, 12), 'מחצררים', 'מַחְצְרִ֖ים'),
            ((5, 13), 'למחצצרים', 'לַמְחַצְּרִ֨ים'),
            ((7, 6), 'מחצצרים', 'מַחְצְרִ֣ים'),
            ((8, 10), 'הנציבים', 'הַנִּצָּבִ֛ים'),
            ((8, 18), 'אוניות', 'אֳנִיּ֗וֹת'),
            ((9, 10), 'חירם', 'חוּרָם֙'),
            ((9, 29), 'יעדי', 'יֶעְדּ֣וֹ'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("2:7 Korean text keeps comma (… 금, 은, 동, 철로 제조하며 …)",
              vmap.get((2, 7), {}).get("ko", "").find("금, 은, 동, 철로 제조하며") >= 0,
              str(vmap.get((2, 7), {}).get("ko", ""))[:120])
        check("2:14 Korean text keeps comma (… 능히 금, 은, 동, 철과 돌과 나무와 …)",
              vmap.get((2, 14), {}).get("ko", "").find("능히 금, 은, 동, 철과 돌과 나무와") >= 0,
              str(vmap.get((2, 14), {}).get("ko", ""))[:120])
        check("9:7 Korean text keeps commas (복되도다 당신의 사람들이여, 복되도다 당신의 이 신복들이여, …)",
              vmap.get((9, 7), {}).get("ko") == "복되도다 당신의 사람들이여, 복되도다 당신의 이 신복들이여, 항상 당신의 앞에 서서 당신의 지혜를 들음이로다",
              str(vmap.get((9, 7), {}).get("ko")))
        check("9:10 Korean text keeps opening parenthesis ((후람의 신복들과 … 가져온지라)",
              vmap.get((9, 10), {}).get("ko", "").startswith("(후람의 신복들과 솔로몬의 신복들도 오빌에서 금을 실어 올 때에"),
              str(vmap.get((9, 10), {}).get("ko"))[:80])
        check("9:11 Korean text keeps closing parenthesis (… 전에는 보지 못하였더라))",
              vmap.get((9, 11), {}).get("ko", "").endswith("유다 땅에서 전에는 보지 못하였더라)"),
              str(vmap.get((9, 11), {}).get("ko"))[-60:])
        check("10:1 Korean text (르호보암이 세겜으로 갔으니 … 세겜에 이르렀음이더라)",
              vmap.get((10, 1), {}).get("ko") == "르호보암이 세겜으로 갔으니 이는 온 이스라엘이 저로 왕을 삼고자 하여 세겜에 이르렀음이더라",
              str(vmap.get((10, 1), {}).get("ko")))
        check("10:19 Korean/Hebrew text (last verse of batch 1 — 이에 이스라엘이 다윗의 집을 배반하여 오늘날까지 이르니라)",
              vmap.get((10, 19), {}).get("ko") == "이에 이스라엘이 다윗의 집을 배반하여 오늘날까지 이르니라"
              and nfc(vmap.get((10, 19), {}).get("he", "")) == nfc("וַיִּפְשְׁע֤וּ יִשְׂרָאֵל֙ בְּבֵ֣ית דָּוִ֔יד עַ֖ד הַיּ֥וֹם הַזֶּֽה׃"),
              str(vmap.get((10, 19), {}))[:200])
        check("chapters 1..10 have 17, 18, 17, 22, 14, 42, 22, 18, 31, 19 verse slots (220; KRV 220; WLC 220)",
              [c["verse_count"] for c in data["chapters"][:10]] == [17, 18, 17, 22, 14, 42, 22, 18, 31, 19]
              and [c["ko_count"] for c in data["chapters"][:10]] == [17, 18, 17, 22, 14, 42, 22, 18, 31, 19]
              and [c["he_count"] for c in data["chapters"][:10]] == [17, 18, 17, 22, 14, 42, 22, 18, 31, 19]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 220
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 220
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10: 9 ketiv/qere verses (9 pairs); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 1 <= r[0] <= 10)
              and len([r for r in EXPECTED_QERE if 1 <= r[0] <= 10]) == 9
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 1 <= r[0] <= 10) == 9
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 220/220 verses end with sof pasuq · paseq 24 verses · maqqef 190 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 220
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 24
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 190,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapter 2: 18 he_ref verses — 2:1 = WLC 1:18 and 2:2..18 = WLC 2:1..17; chapter 1 and 3..10 aligned 1:1",
              sorted(r for r in he_ref_found if r[0] == 2) == [(2, v) for v in range(1, 19)]
              and vmap.get((2, 1), {}).get("he_ref") == "1:18"
              and all(vmap.get((2, v), {}).get("he_ref") == f"2:{v - 1}" for v in range(2, 19))
              and "he_ref" not in vmap.get((1, 17), {}) and "he_ref" not in vmap.get((3, 1), {}),
              str(sorted(r for r in he_ref_found if r[0] == 2)[:5]))
        check("batch 1 chapters 1..10 intact: 220 slots, 220 KRV, 220 WLC, no omission, total_chapters 36",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 220
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 220
              and sum(c["he_count"] for c in data["chapters"][:10]) == 220
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["counts"]["ko_omitted"] == [],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")

    if loaded_n >= 20:
        check("chapters 11..20 have 23, 16, 22, 15, 19, 14, 19, 34, 11, 37 verse slots (210; KRV 210; WLC 210)",
              [c["verse_count"] for c in data["chapters"][10:20]] == [23, 16, 22, 15, 19, 14, 19, 34, 11, 37]
              and [c["ko_count"] for c in data["chapters"][10:20]] == [23, 16, 22, 15, 19, 14, 19, 34, 11, 37]
              and [c["he_count"] for c in data["chapters"][10:20]] == [23, 16, 22, 15, 19, 14, 19, 34, 11, 37]
              and sum(c["verse_count"] for c in data["chapters"][10:20]) == 210
              and sum(c["ko_count"] for c in data["chapters"][10:20]) == 210
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][10:20]),
              f"{[c['verse_count'] for c in data['chapters'][10:20]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..20 cumulative: 430 slots, 430 KRV, 430 WLC, 33 he_ref (ch2 18 + ch14 15), total_chapters 36",
              sum(c["verse_count"] for c in data["chapters"][:20]) == 430
              and sum(c["ko_count"] for c in data["chapters"][:20]) == 430
              and sum(c["he_count"] for c in data["chapters"][:20]) == 430
              and sum(1 for c in data["chapters"][:20] for x in c["verses"] if "he_ref" in x) == 33
              and sum(1 for c in data["chapters"] if c["chapter"] == 14 for x in c["verses"] if "he_ref" in x) == 15
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36,
              f"{sum(c['verse_count'] for c in data['chapters'][:20])} slots / ko {sum(c['ko_count'] for c in data['chapters'][:20])} / he {sum(c['he_count'] for c in data['chapters'][:20])} / he_ref {sum(1 for c in data['chapters'][:20] for x in c['verses'] if 'he_ref' in x)}")
        check("chapter 14: 15 he_ref verses — 14:1 = WLC 13:23 and 14:2..15 = WLC 14:1..14; chapter 13 and 15..20 aligned 1:1 with WLC",
              sorted(r for r in he_ref_found if r[0] == 14) == [(14, v) for v in range(1, 16)]
              and vmap.get((14, 1), {}).get("he_ref") == "13:23"
              and all(vmap.get((14, v), {}).get("he_ref") == f"14:{v - 1}" for v in range(2, 16))
              and "he_ref" not in vmap.get((13, 22), {}) and "he_ref" not in vmap.get((15, 1), {}),
              str(sorted(r for r in he_ref_found if r[0] == 14)[:5]))
        check("14:1 = WLC 13:23 (he_ref 13:23 · KO 아비야가 그 열조와 함께 자매 다윗성에 장사되고 … · HE וַיִּשְׁכַּ֨ב אֲבִיָּ֜ה …)",
              vmap.get((14, 1), {}).get("ko") == "아비야가 그 열조와 함께 자매 다윗성에 장사되고 그 아들 아사가 대신하여 왕이 되니 그 시대에 그 땅이 십년을 평안하니라"
              and vmap.get((14, 1), {}).get("he") == "וַיִּשְׁכַּ֨ב אֲבִיָּ֜ה עִם־אֲבֹתָ֗יו וַיִּקְבְּר֤וּ אֹתוֹ֙ בְּעִ֣יר דָּוִ֔יד וַיִּמְלֹ֛ךְ אָסָ֥א בְנ֖וֹ תַּחְתָּ֑יו בְּיָמָ֛יו שָׁקְטָ֥ה הָאָ֖רֶץ עֶ֥שֶׂר שָׁנִֽים׃"
              and "개역한글 14:1 = 히브리어 WLC 13:23" in vmap.get((14, 1), {}).get("he_note", ""),
              str(vmap.get((14, 1), {}))[:220])
        check("14:2 = WLC 14:1 (he_ref 14:1 · KO 아사가 그 하나님 여호와 보시기에 선과 정의를 행하여 · HE וַיַּ֤עַשׂ אָסָא֙ …)",
              vmap.get((14, 2), {}).get("he_ref") == "14:1"
              and vmap.get((14, 2), {}).get("ko") == "아사가 그 하나님 여호와 보시기에 선과 정의를 행하여"
              and vmap.get((14, 2), {}).get("he") == "וַיַּ֤עַשׂ אָסָא֙ הַטּ֣וֹב וְהַיָּשָׁ֔ר בְּעֵינֵ֖י יְהוָ֥ה אֱלֹהָֽיו׃"
              and "개역한글 14:2 = 히브리어 WLC 14:1" in vmap.get((14, 2), {}).get("he_note", ""),
              str(vmap.get((14, 2), {}))[:220])
        check("14:15 = WLC 14:14 (he_ref 14:14 · last verse of chapter 14 — … 예루살렘으로 돌아왔더라)",
              vmap.get((14, 15), {}).get("he_ref") == "14:14"
              and vmap.get((14, 15), {}).get("ko") == "또 짐승 지키는 천막을 치고 양과 약대를 많이 이끌고 예루살렘으로 돌아왔더라"
              and vmap.get((14, 15), {}).get("he", "").endswith("וַיָּשֻׁ֖בוּ יְרוּשָׁלִָֽם׃")
              and "개역한글 14:15 = 히브리어 WLC 14:14" in vmap.get((14, 15), {}).get("he_note", ""),
              str(vmap.get((14, 15), {}))[-200:])
        check("13:1 and 13:22 aligned 1:1 (no he_ref after ch2 shift; 13 ends at WLC 13:22 — WLC 13:23 moved to slot 14:1)",
              vmap.get((13, 1), {}).get("ko") == "여로보암왕 제 십팔년에 아비야가 유다 왕이 되고"
              and "he_ref" not in vmap.get((13, 1), {})
              and vmap.get((13, 22), {}).get("ko") == "아비야의 남은 사적과 그 행위와 그 말은 선지자 잇도의 주석 책에 기록되니라"
              and "he_ref" not in vmap.get((13, 22), {})
              and "절 번호 차이" not in vmap.get((13, 22), {}).get("he_note", ""),
              str(vmap.get((13, 22), {}))[:160])
        check("11:1 Korean text (르호보암이 예루살렘에 이르러 유다와 베냐민 족속을 모으니 …) · 15:1 (하나님의 신이 오뎃의 아들 아사랴에게 임하시매) · 19:3 and 20:1 text",
              vmap.get((11, 1), {}).get("ko") == "르호보암이 예루살렘에 이르러 유다와 베냐민 족속을 모으니 택한 용사가 십 팔만이라 이스라엘과 싸워 나라를 회복하여 르호보암에게 돌리려 하더니"
              and vmap.get((15, 1), {}).get("ko") == "하나님의 신이 오뎃의 아들 아사랴에게 임하시매"
              and vmap.get((19, 3), {}).get("ko") == "그러나 왕에게 선한 일도 있으니 이는 왕이 아세라 목상들을 이 땅에서 없이하고 마음을 오로지하여 하나님을 찾음이니이다 하였더라"
              and vmap.get((20, 1), {}).get("ko") == "그 후에 모압 자손과 암몬 자손이 몇 마온 사람과 함께 와서 여호사밧을 치고자 한지라",
              str(vmap.get((11, 1), {}).get("ko"))[:80])
        check("20:37 Korean/Hebrew text (last verse of batch 2 — 마레사 사람 도다와후의 아들 엘리에셀이 … 다시스로 가지 못하였더라)",
              vmap.get((20, 37), {}).get("ko") == "마레사 사람 도다와후의 아들 엘리에셀이 여호사밧을 향하여 예언하여 가로되 왕이 아하시야와 교제하는고로 여호와께서 왕의 지은 것을 파하시리라 하더니 이에 그 배가 파상하여 다시스로 가지 못하였더라"
              and nfc(vmap.get((20, 37), {}).get("he", "")) == nfc("וַיִּתְנַבֵּ֞א אֱלִיעֶ֤זֶר בֶּן־דֹּדָוָ֨הוּ֙ מִמָּ֣רֵשָׁ֔ה עַל־יְהוֹשָׁפָ֖ט לֵאמֹ֑ר כְּהִֽתְחַבֶּרְךָ֣ עִם־אֲחַזְיָ֗הוּ פָּרַ֤ץ יְהוָה֙ אֶֽת־מַעֲשֶׂ֔יךָ וַיִּשָּׁבְר֣וּ אֳנִיּ֔וֹת וְלֹ֥א עָצְר֖וּ לָלֶ֥כֶת אֶל־תַּרְשִֽׁישׁ׃")
              and "he_ref" not in vmap.get((20, 37), {}),
              str(vmap.get((20, 37), {}))[:200])
        for ref, ket, qer in [
            ((11, 18), 'בן', 'בַּת'),
            ((13, 14), 'מחצצרים', 'מַחְצְרִ֖ים'),
            ((13, 19), 'עפרון', 'עֶפְרַ֖יִן'),
            ((17, 8), 'ושמרימות', 'וּשְׁמִֽירָמ֡וֹת'),
            ((18, 8), 'מיכהו', 'מִיכָ֥יְהוּ'),
            ((18, 33), 'ידיך', 'יָדְךָ֛'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("chapters 11..20: 6 ketiv/qere verses (6 pairs); cumulative 1..20: 15 verses / 15 pairs; no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 11 <= r[0] <= 20)
              and len([r for r in EXPECTED_QERE if 11 <= r[0] <= 20]) == 6
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 11 <= r[0] <= 20) == 6
              and len([r for r in EXPECTED_QERE if r[0] <= 20]) == 15
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..20: 210/210 verses end with sof pasuq · paseq 18 verses · maqqef 184 verses",
              sum(1 for c in data["chapters"][10:20] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 210
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if PASEQ in x["he"]) == 18
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if MAQQEF in x["he"]) == 184,
              f"sof {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..20: reversed nun 0 · puncta 0 · large letters 0 · no comma/paren/bracket/ellipsis/quote/period in KO",
              sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "x-large" in x["he"]) == 0
              and all(not any(ch in x["ko"] for ch in [",", "(", ")", "[", "]", "「", "」", ".", "…"]) for c in data["chapters"][10:20] for x in c["verses"] if x["ko"] is not None))
        check("chapters 1..20 cumulative: 430/430 verses end with sof pasuq · paseq 42 verses · maqqef 374 verses",
              sum(1 for c in data["chapters"][:20] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 430
              and sum(1 for c in data["chapters"][:20] for x in c["verses"] if PASEQ in x["he"]) == 42
              and sum(1 for c in data["chapters"][:20] for x in c["verses"] if MAQQEF in x["he"]) == 374,
              f"sof {sum(1 for c in data['chapters'][:20] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:20] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:20] for x in c['verses'] if MAQQEF in x['he'])}")

    if loaded_n >= 30:
        check("chapters 21..30 have 20, 12, 21, 27, 28, 23, 9, 27, 36, 27 verse slots (230; KRV 230; WLC 230)",
              [c["verse_count"] for c in data["chapters"][20:30]] == [20, 12, 21, 27, 28, 23, 9, 27, 36, 27]
              and [c["ko_count"] for c in data["chapters"][20:30]] == [20, 12, 21, 27, 28, 23, 9, 27, 36, 27]
              and [c["he_count"] for c in data["chapters"][20:30]] == [20, 12, 21, 27, 28, 23, 9, 27, 36, 27]
              and sum(c["verse_count"] for c in data["chapters"][20:30]) == 230
              and sum(c["ko_count"] for c in data["chapters"][20:30]) == 230
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][20:30]),
              f"{[c['verse_count'] for c in data['chapters'][20:30]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..30 cumulative: 660 slots, 660 KRV, 660 WLC, 33 he_ref (ch2 18 + ch14 15; 21..30 add none), total_chapters 36",
              total_slots >= 660 and sum(c["verse_count"] for c in data["chapters"][:30]) == 660
              and sum(c["ko_count"] for c in data["chapters"][:30]) == 660
              and sum(c["he_count"] for c in data["chapters"][:30]) == 660
              and sum(1 for c in data["chapters"][:30] for x in c["verses"] if "he_ref" in x) == 33
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 36,
              f"{sum(c['verse_count'] for c in data['chapters'][:30])} slots / ko {sum(c['ko_count'] for c in data['chapters'][:30])} / he {sum(c['he_count'] for c in data['chapters'][:30])} / he_ref {sum(1 for c in data['chapters'][:30] for x in c['verses'] if 'he_ref' in x)}")
        check("chapters 21..30 aligned 1:1 with WLC (no he_ref; versification shifts stay in ch2 and ch14)",
              not any("he_ref" in x for c in data["chapters"][20:30] for x in c["verses"]),
              str([(c["chapter"], x["v"]) for c in data["chapters"][20:30] for x in c["verses"] if "he_ref" in x][:5]))
        check("30:27 Korean/Hebrew text (last verse of batch 3 — 그 때에 제사장들과 레위 사람들이 일어나서 백성을 위하여 축복하였으니 …… 하늘에 상달하였더라)",
              vmap.get((30, 27), {}).get("ko") == "그 때에 제사장들과 레위 사람들이 일어나서 백성을 위하여 축복하였으니 그 소리가 들으신바 되고 그 기도가 여호와의 거룩한 처소 하늘에 상달하였더라"
              and nfc(vmap.get((30, 27), {}).get("he", "")) == nfc("וַיָּקֻ֜מוּ הַכֹּהֲנִ֤ים הַלְוִיִּם֙ וַיְבָרֲכ֣וּ אֶת־הָעָ֔ם וַיִּשָּׁמַ֖ע בְּקוֹלָ֑ם וַתָּב֧וֹא תְפִלָּתָ֛ם לִמְע֥וֹן קָדְשׁ֖וֹ לַשָּׁמָֽיִם׃")
              and "he_ref" not in vmap.get((30, 27), {}),
              str(vmap.get((30, 27), {}))[:200])
        check("21:1 Korean text (여호사밧이 그 열조와 함께 자매 …) · 24:14 comma verse · 26:21 · 30:1 text",
              vmap.get((21, 1), {}).get("ko") == "여호사밧이 그 열조와 함께 자매 그 열조와 함께 다윗성에 장사되고 그 아들 여호람이 대신하여 왕이 되니라"
              and vmap.get((24, 14), {}).get("ko") == "필역한 후에 그 남은 돈을 왕과 여호야다의 앞으로 가져온고로 그것으로 여호와의 전에 쓸 그릇을 만들었으니 곧 섬겨 제사 드리는 그릇이며 또 숟가락과 금, 은그릇들이라 여호야다가 세상에 사는 모든 날에 여호와의 전에 항상 번제를 드렸더라"
              and vmap.get((26, 21), {}).get("ko") == "웃시야왕이 죽는 날까지 문둥이가 되었고 문둥이가 되매 여호와의 전에서 끊어졌고 별궁에 홀로 거하였으므로 그 아들 요담이 왕궁을 관리하며 국민을 치리하였더라"
              and vmap.get((30, 1), {}).get("ko") == "히스기야가 온 이스라엘과 유다에 보내고 또 에브라임과 므낫세에 편지를 보내어 예루살렘 여호와의 전에 와서 이스라엘 하나님 여호와를 위하여 유월절을 지키라 하니라",
              str(vmap.get((21, 1), {}).get("ko"))[:80])
        for ref, ket, qer in [
            ((24, 25), 'במחליים', 'בְּמַחֲלוּיִ֣ם'),
            ((24, 27), 'ורב', 'יִ֧רֶ֞ב'),
            ((25, 17), 'לך', 'לְכָ֖ה'),
            ((26, 3), 'יכיליה', 'יְכָלְיָ֖ה'),
            ((26, 7), 'הערביים', 'הָֽעַרְבִ֛ים'),
            ((26, 11), 'יעואל', 'יְעִיאֵ֣ל'),
            ((26, 21), 'החפשות', 'הַֽחָפְשִׁית֙'),
            ((29, 8), 'לזועה', 'לְזַֽעֲוָה֙'),
            ((29, 13), 'ויעואל', 'וִיעִיאֵ֑ל'),
            ((29, 14), 'יחואל', 'יְחִיאֵ֣ל'),
            ((29, 28), 'מחצצרים', 'מַחְצְרִ֑ים'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("chapters 21..30: 11 ketiv/qere verses (11 pairs); cumulative 1..30: 26 verses / 26 pairs; no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 30 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 21 <= r[0] <= 30)
              and len([r for r in EXPECTED_QERE if 21 <= r[0] <= 30]) == 11
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 21 <= r[0] <= 30) == 11
              and len([r for r in EXPECTED_QERE if r[0] <= 30]) == 26
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 30 and ("ketiv" in x or "qere" in x))))
        check("chapters 21..30: 230/230 verses end with sof pasuq · paseq 22 verses · maqqef 215 verses",
              sum(1 for c in data["chapters"][20:30] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 230
              and sum(1 for c in data["chapters"][20:30] for x in c["verses"] if PASEQ in x["he"]) == 22
              and sum(1 for c in data["chapters"][20:30] for x in c["verses"] if MAQQEF in x["he"]) == 215,
              f"sof {sum(1 for c in data['chapters'][20:30] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][20:30] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][20:30] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 21..30: reversed nun 0 · puncta 0 · large letters 0 · KO punctuation only the comma at 24:14 (no paren/bracket/ellipsis/quote/period)",
              sum(1 for c in data["chapters"][20:30] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][20:30] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][20:30] for x in c["verses"] if "x-large" in x["he"]) == 0
              and all(not any(ch in x["ko"] for ch in ["(", ")", "[", "]", "「", "」", ".", "…"]) for c in data["chapters"][20:30] for x in c["verses"] if x["ko"] is not None)
              and sum(1 for c in data["chapters"][20:30] for x in c["verses"] if x["ko"] is not None and "," in x["ko"]) == 1
              and "," in vmap.get((24, 14), {}).get("ko", ""),
              f"comma verses in 21..30: {sorted((c['chapter'], x['v']) for c in data['chapters'][20:30] for x in c['verses'] if x['ko'] is not None and ',' in x['ko'])}")
        check("chapters 1..30 cumulative: 660/660 verses end with sof pasuq · paseq 64 verses · maqqef 589 verses",
              sum(1 for c in data["chapters"][:30] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 660
              and sum(1 for c in data["chapters"][:30] for x in c["verses"] if PASEQ in x["he"]) == 64
              and sum(1 for c in data["chapters"][:30] for x in c["verses"] if MAQQEF in x["he"]) == 589,
              f"sof {sum(1 for c in data['chapters'][:30] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:30] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:30] for x in c['verses'] if MAQQEF in x['he'])}")

    if loaded_n >= 36:
        check("chapters 31..36 have 21, 33, 25, 33, 27, 23 verse slots (162; KRV 162; WLC 162)",
              [c["verse_count"] for c in data["chapters"][30:36]] == [21, 33, 25, 33, 27, 23]
              and [c["ko_count"] for c in data["chapters"][30:36]] == [21, 33, 25, 33, 27, 23]
              and [c["he_count"] for c in data["chapters"][30:36]] == [21, 33, 25, 33, 27, 23]
              and sum(c["verse_count"] for c in data["chapters"][30:36]) == 162
              and sum(c["ko_count"] for c in data["chapters"][30:36]) == 162
              and sum(c["he_count"] for c in data["chapters"][30:36]) == 162
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][30:36]),
              f"{[c['verse_count'] for c in data['chapters'][30:36]]} / total {total_slots}, ko {total_ko}")
        check("whole book 2 Chronicles: 822 slots, 822 KRV, 822 WLC, 33 he_ref (ch2 18 + ch14 15), 36/36 chapters, is_partial false, total_chapters 36",
              total_slots == 822 and total_ko == 822 and total_he == 822
              and len(he_ref_found) == 33
              and data["book"]["is_partial"] is False and data["book"]["chapters"] == 36
              and data["book"]["total_chapters"] == 36
              and len(ch_entries) == 1 and ch_entries[0].get("chapters") == 36
              and ch_entries[0].get("is_partial") is False and ch_entries[0].get("verse_slots") == 822
              and ch_entries[0].get("ko_verses") == 822 and ch_entries[0].get("he_verses") == 822,
              f"{total_slots} slots / ko {total_ko} / he {total_he} / he_ref {len(he_ref_found)} / {data['book']}")
        check("chapters 31..36 aligned 1:1 with WLC (no he_ref; versification shifts stay in ch2 and ch14)",
              not any("he_ref" in x for c in data["chapters"][30:36] for x in c["verses"]),
              str([(c["chapter"], x["v"]) for c in data["chapters"][30:36] for x in c["verses"] if "he_ref" in x][:5]))
        check("36:23 Korean/Hebrew text (last verse of the whole book — 바사 왕 고레스는 말하노니 … 너희 하나님 여호와께서 함께하시기를 원하노라 하였더라)",
              vmap.get((36, 23), {}).get("ko") == "바사 왕 고레스는 말하노니 하늘의 신 여호와께서 세상 만국으로 내게 주셨고 나를 명하여 유다 예루살렘에 전을 건축하라 하셨나니 너희 중에 무릇 그 백성 된 자는 다 올라갈찌어다 너희 하나님 여호와께서 함께하시기를 원하노라 하였더라"
              and nfc(vmap.get((36, 23), {}).get("he", "")) == nfc("כֹּה־אָמַ֞ר כּ֣וֹרֶשׁ ׀ מֶ֣לֶךְ פָּרַ֗ס כָּל־מַמְלְכ֤וֹת הָאָ֨רֶץ֙ נָ֣תַן לִ֗י יְהוָה֙ אֱלֹהֵ֣י הַשָּׁמַ֔יִם וְהֽוּא־פָקַ֤ד עָלַי֙ לִבְנֽוֹת־ל֣וֹ בַ֔יִת בִּירוּשָׁלִַ֖ם אֲשֶׁ֣ר בִּֽיהוּדָ֑ה מִֽי־בָכֶ֣ם מִכָּל־עַמּ֗וֹ יְהוָ֧ה אֱלֹהָ֛יו עִמּ֖וֹ וְיָֽעַל׃")
              and "he_ref" not in vmap.get((36, 23), {}),
              str(vmap.get((36, 23), {}))[:200])
        check("31:1 · 31:21 · 32:1 · 33:1 · 34:33 · 35:1 · 35:27 · 36:1 Korean text",
              vmap.get((31, 1), {}).get("ko") == "이 모든 일이 마치매 거기 있는 이스라엘 무리가 나가서 유다 여러 성읍에 이르러 주상을 깨뜨리며 아세라 목상을 찍으며 유다와 베냐민과 에브라임과 므낫세 온 땅에서 산당과 단을 제하여 멸하고 이스라엘 모든 자손이 각각 그 본성 기업으로 돌아갔더라"
              and vmap.get((31, 21), {}).get("ko") == "무릇 그 행하는 모든 일 곧 하나님의 전에 수종드는 일에나 율법에나 계명에나 그 하나님을 구하고 일심으로 행하여 형통하였더라"
              and vmap.get((32, 1), {}).get("ko") == "이 모든 충성된 일 후에 앗수르 왕 산헤립이 유다에 들어와서 견고한 성읍들을 향하여 진을 치고 쳐서 취하고자 한지라"
              and vmap.get((33, 1), {}).get("ko") == "므낫세가 위에 나아갈 때에 나이 십 이세라 예루살렘에서 오십 오년을 치리하며"
              and vmap.get((34, 33), {}).get("ko") == "이와 같이 요시야가 이스라엘 자손에게 속한 모든 땅에서 가증한 것을 다 제하여 버리고 이스라엘의 모든 사람으로 그 하나님 여호와를 섬기게 하였으므로 요시야가 사는 날에 백성이 그 열조의 하나님 여호와께 복종하고 떠나지 아니하였더라"
              and vmap.get((35, 1), {}).get("ko") == "요시야가 예루살렘 여호와 앞에서 유월절을 지켜 정월 십 사일에 유월절 어린 양을 잡으니라"
              and vmap.get((35, 27), {}).get("ko") == "그 시종 행적이 이스라엘과 유다 열왕기에 기록되니라"
              and vmap.get((36, 1), {}).get("ko") == "국민이 요시야의 아들 여호아하스를 세워 그 부친을 대신하여 예루살렘에서 왕을 삼으니",
              str(vmap.get((31, 1), {}).get("ko"))[:80])
        for ref, ket, qer in [
            ((31, 12), 'כונניהו', 'כָּֽנַנְיָ֣הוּ'),
            ((31, 13), 'כונניהו', 'כָּֽנַנְיָ֨הוּ֙'),
            ((32, 21), 'ומיציאו', 'וּמִֽיצִיאֵ֣י'),
            ((33, 16), 'ויכן', 'וַיִּ֨בֶן֙'),
            ((34, 5), 'מזבחותים', 'מִזְבְּחוֹתָ֑ם'),
            ((34, 6), 'בהר בתיהם', 'בְּחַרְבֹתֵיהֶ֖ם'),
            ((34, 9), 'וישבי', 'וַיָּשֻׁ֖בוּ'),
            ((34, 22), 'תוקהת', 'תָּקְהַ֗ת'),
            ((34, 25), 'ויקטירו', 'וַֽיְקַטְּרוּ֙'),
            ((35, 3), 'המבונים', 'הַמְּבִינִ֨ים'),
            ((35, 9), 'וכונניהו', 'וְ֠כָֽנַנְיָהוּ'),
            ((36, 17), 'כשדיים', 'כַּשְׂדִּ֗ים'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and qer in x.get("he", "")
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("chapters 31..36: 12 ketiv/qere verses (12 pairs); cumulative 1..36: 38 verses / 38 pairs; no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 31 <= r[0] <= 36 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 31 <= r[0] <= 36)
              and len([r for r in EXPECTED_QERE if 31 <= r[0] <= 36]) == 12
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 31 <= r[0] <= 36) == 12
              and len([r for r in EXPECTED_QERE if r[0] <= 36]) == 38
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 31 <= r[0] <= 36 and ("ketiv" in x or "qere" in x))))
        check("chapters 31..36: 162/162 verses end with sof pasuq · paseq 16 verses · maqqef 139 verses",
              sum(1 for c in data["chapters"][30:36] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 162
              and sum(1 for c in data["chapters"][30:36] for x in c["verses"] if PASEQ in x["he"]) == 16
              and sum(1 for c in data["chapters"][30:36] for x in c["verses"] if MAQQEF in x["he"]) == 139,
              f"sof {sum(1 for c in data['chapters'][30:36] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][30:36] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][30:36] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 31..36: reversed nun 0 · puncta 0 · large letters 0 · no comma/paren/bracket/ellipsis/quote/period in KO",
              sum(1 for c in data["chapters"][30:36] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][30:36] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][30:36] for x in c["verses"] if "x-large" in x["he"]) == 0
              and all(not any(ch in x["ko"] for ch in [",", "(", ")", "[", "]", "「", "」", ".", "…"]) for c in data["chapters"][30:36] for x in c["verses"] if x["ko"] is not None))
        check("whole book: 822/822 verses end with sof pasuq · paseq 80 verses · maqqef 728 verses",
              sum(1 for c in data["chapters"][:36] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 822
              and sum(1 for c in data["chapters"][:36] for x in c["verses"] if PASEQ in x["he"]) == 80
              and sum(1 for c in data["chapters"][:36] for x in c["verses"] if MAQQEF in x["he"]) == 728,
              f"sof {sum(1 for c in data['chapters'][:36] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:36] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:36] for x in c['verses'] if MAQQEF in x['he'])}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..10: 9 verses / 9 pairs; 1..20: 15 verses / 15 pairs; 1..30: 26 verses / 26 pairs; whole book 38/38)",
          qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    ketiv_only_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x)
    expected_ketiv_only_refs = sorted(ref for ref in EXPECTED_KETIV_ONLY if ref[0] <= loaded_n)
    check("ketiv-only (empty qere) verses in loaded chapters match expected (none in 2 Chronicles)",
          ketiv_only_in_data == expected_ketiv_only_refs,
          f"{ketiv_only_in_data} vs {expected_ketiv_only_refs}")
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    expected_qere_only_refs = sorted(ref for ref in EXPECTED_QERE_ONLY if ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters match expected (none in 2 Chronicles)",
          qere_only_refs == expected_qere_only_refs, f"{qere_only_refs} vs {expected_qere_only_refs}")
    for ref in expected_qere_only_refs:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} qere-only verse: he carries {EXPECTED_QERE_ONLY[ref]} and has no ketiv/qere/he_note fields",
              EXPECTED_QERE_ONLY[ref] in x.get("he", "") and "ketiv" not in x and "qere" not in x and "he_note" not in x,
              str(x)[:200])

    check("ko_omitted verses in loaded 2 Chronicles chapters match expected (none)",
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
