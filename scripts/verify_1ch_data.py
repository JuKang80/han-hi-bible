#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 1 Chronicles sequential data (data/books/1ch.json).

Complete state: chapters 1..29 — the whole book (is_partial false,
total_chapters 29, 942 slots, 943 WLC verses, 941 KRV rows). The book was
added in batches (10 · 20 · 29); this file audits the loaded 1..29 state.

Checks (exit non-zero on any failure):
  1. index.json 1CH entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 29, is_partial false at loaded
     29) + 1ch.json structure, chapters 1..N, contiguous verse numbers;
     GEN..2KI (first twelve OT books unchanged, 2KI twelfth) and 1CH
     (thirteenth, after 2KI) before the 27 NT entries (MAT .. REV) present,
     in order and untouched.
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — 1 Chronicles 1..29 has one omission
     (16:13 — 개역한글(1961) prints 16:13 as "상동", ditto of verse 12; the
     pinned sqlite has no 16:13 row).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 1 Chronicles has no
     exception (943/943 WLC verses in the whole book; 942/942 slots).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 941 1 Chronicles rows; in the 942 slots of
     chapters 1..29 only 16:13 is absent (941 KRV rows).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC 1Chr.xml (openscriptures/morphhb, when --wlc is given) under the
     versification-aware slot → WLC mapping below. Every WLC verse 1..29 is
     used once across the 942 slots (chapters 1..5, 7..11, 13..15, 17..29
     aligned 1:1; chapter 6 mapped: KRV 6:1..15 = WLC 5:27..41, KRV 6:16..81
     = WLC 6:1..66; chapter 12 mapped: KRV 12:4 = WLC 12:4+12:5, KRV
     12:5..40 = WLC 12:6..41; slot 16:13 = WLC 16:13 with ko omitted).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (1 Chronicles 1..29: 942 slots / 941 KRV
     rows / 943 WLC verses, 29 of 29 chapters — complete).
  8. The comma verses 1:1, 1:2, 1:3, 1:4, 1:24, 1:25, 1:26, 3:16, 3:21, 9:24,
     16:20, 16:24, 21:12, 21:23, 28:2, 29:3, 29:5 (whole book 17 comma verses)
     and the parenthesis verses 5:1 (opening) and 5:2 (closing)
     are kept verbatim; 1 Chronicles 1..29 has no period `.`, no square bracket,
     no ellipsis and no 낫표 (1961).
  9. Ketiv/qere: chapters 1..10 have 19 ketiv/qere verses (20 pairs: 7:34 has
     two pairs; 9:4 has a ketiv phrase בנימן + two-word qere בָּנִי מִן):
     1:11, 1:46, 1:51, 2:16, 2:55, 3:24, 4:7, 4:20, 4:41, 6:26 (WLC 6:11),
     6:35 (WLC 6:20), 7:1, 7:10, 7:31, 7:34 (two pairs), 8:25, 9:4, 9:33,
     9:35. Chapters 11..20 have 13 ketiv/qere verses (13 pairs, slot keys):
     11:11 (WLC 11:11), 11:17 (WLC 11:17), 11:20 (WLC 11:20), 11:44 (WLC
     11:44), 12:3 (WLC 12:3), 12:5 (WLC 12:6), 12:15 (WLC 12:16), 12:18 (WLC
     12:19), 14:1 (WLC 14:1), 14:10 (WLC 14:10), 15:24 (WLC 15:24), 18:10
     (WLC 18:10), 20:5 (WLC 20:5). Chapters 21..29 have 8 ketiv/qere verses
     (8 pairs, slot keys = WLC verse, aligned 1:1): 22:7 (WLC 22:7), 23:9,
     24:24, 25:1, 26:25, 27:12 (qere carries a paseq לַבֵּ֣ן ׀יְמִינִ֑י),
     27:29, 29:16. Whole book: 40 ketiv/qere verses / 41 pairs. No ketiv-only
     (empty qere) verse and no
     qere-only verse anywhere in 1 Chronicles. `he` carries the qere reading
     and ketiv/qere verses keep ketiv, qere and he_note fields.
 10. Versification: chapters 1..5, 7..11, 13..15, 17..29 are aligned 1:1 with
     WLC — no he_ref (slot 16:13 is ko_omitted but carries WLC 16:13 1:1;
     chapters 21..29 are 1:1 as well — 260 slots, no he_ref).
     Chapter 6 shifts — 개역한글 6:1..15 = WLC 5:27..41 (15 verses) and
     개역한글 6:16..81 = WLC 6:1..66 (66 verses) — 81 he_ref verses. Chapter
     12 shifts — slot 12:4 = WLC 12:4+12:5 (joined, 1 verse) and slots
     12:5..40 = WLC 12:6..41 (36 verses) — 37 he_ref verses. Both shifts are
     confirmed by the WLC KJV cross-reference notes (WLC 5:27 → KJV 1Chr.6.1 …
     WLC 6:66 → KJV 1Chr.6.81; WLC 12:5 → KJV 1Chr.12.4 … WLC 12:41 → KJV
     1Chr.12.40) and the matching content (WLC 5:27 = KRV 6:1 레위의 아들들은
     게르손과 그핫과 므라리요; WLC 12:6 qere הַחֲרוּפִי = KRV 12:5 하룹 사람).
 11. Special marks (WLC 4.20 1 Chronicles 1..29):
     - no reversed nun (U+05C6 ׆) anywhere in 1 Chronicles;
     - no puncta extraordinaria (U+05C4/U+05C5) anywhere in 1 Chronicles;
     - no large/small letters and no suspended letter anywhere in 1 Chronicles;
     - paseq / maqqef presence as pinned from the source (1..29: paseq 53
       verses · maqqef 609 verses, by 개역한글 slot chapter: 1..10 paseq 12 /
       maqqef 247, 11..20 paseq 19 / maqqef 200, 21..29 paseq 22 / maqqef 162);
     - no-sof-pasuq exception: none in the whole book.

Usage:
  python3 scripts/verify_1ch_data.py \\
      --data data/books/1ch.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Chr.xml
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
EXPECTED_WLC_1CH_SHA256 = "8b59992b6607c6ca0fc423813be8cc244f011c1da32bc8485c0c0f581a897ed4"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = [(16, 13)]
EXPECTED_WLC_VERSES = 943
EXPECTED_KRV_VERSES = 941
TOTAL_CHAPTERS = 29
BATCH_CHAPTERS = 29
BATCH_BOUNDARIES = (10, 20, 29)
# WLC 1Chr.xml chapter verse counts for all 29 chapters (943 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    54, 55, 24, 43, 41, 66, 40, 40, 44, 14,
    47, 41, 14, 17, 29, 43, 27, 17, 19, 8,
    30, 19, 32, 31, 31, 32, 34, 21, 30,
]
# KRV 1961 chapter verse counts (pinned sqlite has 941 rows; ch5 26 vs WLC 41
# and ch6 81 vs WLC 66 differ — mapped; ch12 40 vs WLC 41 (KRV 12:4 = WLC
# 12:4+12:5, KRV 12:5..40 = WLC 12:6..41); ch16 has 42 rows numbered
# 1..12, 14..43 — 16:13 is "상동" and is kept as a ko_omitted slot).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    54, 55, 24, 43, 26, 81, 40, 40, 44, 14,
    47, 40, 14, 17, 29, 42, 27, 17, 19, 8,
    30, 19, 32, 31, 31, 32, 34, 21, 30,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
# ch16 has 43 slots (1..43; slot 16:13 is ko_omitted, KRV 42 rows); ch12 has
# 40 slots (KRV numbering; slot 12:4 carries WLC 12:4+12:5 and slots 12:5..40
# carry WLC 12:6..41); ch6 has 81 slots (KRV numbering; WLC 5:27..41 + 6:1..66).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    54, 55, 24, 43, 26, 81, 40, 40, 44, 14,
    47, 40, 14, 17, 29, 43, 27, 17, 19, 8,
    30, 19, 32, 31, 31, 32, 34, 21, 30,
]

# WLC 4.20 1 Chronicles: every verse ends with sof pasuq (no exception, 943/943).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# WLC verses joined into a single 개역한글 slot with another WLC verse:
# slot 12:4 = WLC 12:4+12:5 (KRV 12:4 이스마야며 또 예레미야와 야하시엘과
# 요하난과 그데라 사람 요사밧과 covers both WLC verses; WLC KJV xref
# 12:5 → KJV 1Chr.12.4). No other joined slot in the whole book (21..29 1:1).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (12, 4): ((12, 4), (12, 5)),
}
MERGED_WLC_ONLY: set[tuple[int, int]] = {(12, 5)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..5, 7..11, 13..15 and 17..29 are aligned 1:1 with WLC (no
    he_ref; slot 16:13 is ko_omitted but carries WLC 16:13; chapters 21..29
    are 1:1 as well). Chapter 6
    shifts: KRV 6:1..15 = WLC 5:27..41 and KRV 6:16..81 = WLC 6:1..66
    (81 he_ref verses). Chapter 12 shifts after verse 3: slot 12:4 =
    WLC 12:4+12:5 (joined) and slots 12:5..40 = WLC 12:6..41 (36 he_ref
    verses).
    """
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside 1 Chronicles (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]
    if ch == 6 and v <= 15:
        return ((5, v + 26),)      # 개역한글 6:1..15 = WLC 5:27..41
    if ch == 6:
        return ((6, v - 15),)      # 개역한글 6:16..81 = WLC 6:1..66
    if ch == 12 and v >= 5:
        return ((12, v + 1),)      # 개역한글 12:5..40 = WLC 12:6..41
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: KRV 6:1..15 = WLC 5:27..41 and KRV 6:16..81 =
# WLC 6:1..66 (81 he_ref verses in chapter 6); KRV 12:4 = WLC 12:4+12:5 and
# KRV 12:5..40 = WLC 12:6..41 (37 he_ref verses in chapter 12); all other
# chapters in 1..29 (21..29 included) are aligned 1:1 with WLC (no he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in 1 Chronicles 1..29 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. Chapters 1..10: 19 verses / 20
# pairs — 7:34 has two pairs; 9:4 has a ketiv phrase of one word (בנימן) +
# two-word qere (בָּנִי מִן); slot 6:26 = WLC 6:11 and slot 6:35 = WLC 6:20.
# Chapters 11..20: 13 verses / 13 pairs — 12:5 = WLC 12:6, 12:15 = WLC 12:16,
# 12:18 = WLC 12:19 (all other slots = WLC verse). Chapters 21..29: 8 verses /
# 8 pairs, slot = WLC verse — 22:7, 23:9, 24:24, 25:1, 26:25, 27:12 (qere
# carries a paseq לַבֵּ֣ן ׀יְמִינִ֑י), 27:29, 29:16. Whole book: 40 verses / 41 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 11): [('לודיים', 'לוּדִ֧ים')],
    (1, 46): [('עיות', 'עֲוִֽית')],
    (1, 51): [('עליה', 'עַֽלְוָ֖ה')],
    (2, 16): [('ואחיתיהם', 'וְאַחְיוֹתֵיהֶ֖ם')],
    (2, 55): [('ישבו', 'יֹשְׁבֵ֣י')],
    (3, 24): [('הדיוהו', 'הוֹדַוְיָ֡הוּ')],
    (4, 7): [('יצחר', 'וְצֹ֖חַר')],
    (4, 20): [('ותולון', 'וְתִיל֑וֹן')],
    (4, 41): [('המעינים', 'הַמְּעוּנִ֨ים')],
    (6, 26): [('בנו', 'בְּנֵי֙')],
    (6, 35): [('ציף', 'צוּף֙')],
    (7, 1): [('ישיב', 'יָשׁ֥וּב')],
    (7, 10): [('יעיש', 'יְע֡וּשׁ')],
    (7, 31): [('ברזות', 'בִרְזָֽיִת')],
    (7, 34): [('ורוהגה', 'וְרָהְגָּ֖ה'), ('יחבה', 'וְחֻבָּ֥ה')],
    (8, 25): [('ופניאל', 'וּפְנוּאֵ֖ל')],
    (9, 4): [('בנימן', 'בָּנִ֔י מִן')],
    (9, 33): [('פטירים', 'פְּטוּרִ֑ים')],
    (9, 35): [('יעואל', 'יְעִיאֵ֑ל')],
    (11, 11): [('השלושים', 'הַשָּׁ֣לִישִׁ֔ים')],
    (11, 17): [('ויתאו', 'וַיִּתְאָ֥יו')],
    (11, 20): [('ולא', 'וְלוֹ')],
    (11, 44): [('ויעואל', 'וִֽיעִיאֵ֔ל')],
    (12, 3): [('ויזואל', 'וִיזִיאֵ֥ל')],
    (12, 5): [('החריפי', 'הַחֲרוּפִֽי')],
    (12, 15): [('גדיתיו', 'גְּדוֹתָ֑יו')],
    (12, 18): [('השלושים', 'הַשָּׁלִישִׁים֒')],
    (14, 1): [('חירם', 'חוּרָ֨ם')],
    (14, 10): [('פלשתיים', 'פְּלִשְׁתִּ֔ים')],
    (15, 24): [('מחצצרים', 'מַחְצְרִים֙')],
    (18, 10): [('לשאול', 'לִשְׁאָל')],
    (20, 5): [('יעור', 'יָעִ֗יר')],
    (22, 7): [('בנו', 'בְּנִ֕י')],
    (23, 9): [('שלמות', 'שְׁלוֹמִ֧ית')],
    (24, 24): [('שמור', 'שָׁמִֽיר')],
    (25, 1): [('הנביאים', 'הַֽנִּבְּאִ֛ים')],
    (26, 25): [('ושלמות', 'וּשְׁלֹמִ֥ית')],
    (27, 12): [('לבנימיני', 'לַבֵּ֣ן ׀יְמִינִ֑י')],
    (27, 29): [('שטרי', 'שִׁרְטַ֖י')],
    (29, 16): [('היא', 'ה֖וּא')],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# none anywhere in 1 Chronicles.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Qere-only verses in 1 Chronicles (variant note with a qere reading and no
# ketiv word): none anywhere in 1 Chronicles.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
# Parentheses printed in the 1961 text: 5:1 (opening) and 5:2 (closing).
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(5, 1), (5, 2)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 1), (1, 2), (1, 3), (1, 4), (1, 24), (1, 25), (1, 26), (3, 16), (3, 21), (9, 24),
    (16, 20), (16, 24), (21, 12), (21, 23), (28, 2), (29, 3), (29, 5),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
# Period `.` printed in the 1961 text: none in the whole book (1..29).
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC 1Chr.xml, slot chapters 1..29).
EXPECTED_PASEQ_BY_CHAPTER = [1, 2, 1, 2, 2, 0, 0, 1, 2, 1, 1, 4, 2, 0, 4, 1, 2, 1, 1, 3, 4, 3, 0, 2, 0, 2, 3, 2, 6]
EXPECTED_MAQQEF_BY_CHAPTER = [21, 38, 9, 26, 17, 56, 16, 16, 34, 14, 35, 27, 14, 10, 18, 28, 27, 15, 18, 8, 28, 13, 16, 9, 8, 16, 27, 19, 26]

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
EXPECTED_2KI_ENTRY = {
    "code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT",
    "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719,
    "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json",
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
    """Reading text only (qere at the ketiv slot), same rules as build_1ch_data.py."""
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
    ap.add_argument("--data", default="data/books/1ch.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/1Chr.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in 1 Chronicles
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in 1 Chronicles
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    ch_entries = [b for b in entries if b.get("code") == "1CH" or b.get("slug") == "1ch"]
    check("index has exactly one 1CH entry", len(ch_entries) == 1, str(len(ch_entries)))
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
        check("2KI is the twelfth entry (after 1KI, before 1CH/NT) and unchanged", len(entries) > 11 and entries[11] == EXPECTED_2KI_ENTRY,
              str(entries[11] if len(entries) > 11 else None))
        check("1CH is the thirteenth entry (after 2KI, before NT)", len(entries) > 12 and entries[12].get("slug") == "1ch",
              str(entries[12].get("slug") if len(entries) > 12 else None))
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
        check("index 1CH path", entry.get("path") == "data/books/1ch.json")
        check("index 1CH slug", entry.get("slug") == "1ch")
        check("index 1CH name", entry.get("name") == "역대상")
        check("index 1CH name_en", entry.get("name_en") == "1 Chronicles")
        check("index 1CH testament OT", entry.get("testament") == "OT")
        check("index 1CH chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 1CH total_chapters == 29", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index 1CH is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index 1CH editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index 1CH he_is_translation = false", entry.get("he_is_translation") is False)
        check("index 1CH verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 1CH ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 1CH he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 1CH", data["book"]["code"] == "1CH")
    check("book slug 1ch", data["book"]["slug"] == "1ch")
    check("book name 역대상", data["book"]["name"] == "역대상")
    check("book name_en 1 Chronicles", data["book"].get("name_en") == "1 Chronicles")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 29", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10·20 partial · 29 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10·20, false for 29)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='1CH'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC 1Chr.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_1CH_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="1Chr"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note) match expected (1..29: 118 = chapter 6 81 + chapter 12 37; 6:1..15 = WLC 5:27..41 · 6:16..81 = WLC 6:1..66 · 12:4 = WLC 12:4+12:5 · 12:5..40 = WLC 12:6..41)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapters 6 and 12",
          not any(c not in (6, 12) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (6, 12)][:5]))
    check("chapters other than 6 and 12 (in 1..loaded) are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (6, 12) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (6, 12)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (1 Chronicles: 16:13 only)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 1 Chronicles has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in 1 Chronicles 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in 1 Chronicles 1..29)",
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
        check("sqlite 1CH rows == 941", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs 1Chr.xml (reading text, qere at the ketiv slot)", he_mismatch == 0, str(he_mismatch))
        check("1Chr.xml WLC verses == 943", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC 1Chr 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source 1 Chronicles 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source 1 Chronicles 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source 1 Chronicles 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_1ch = json.dumps(data, ensure_ascii=False)
    check("1ch.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_1ch and '"badge":"번역본"' not in raw_1ch)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_1CH_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("1ch.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 11), (1, 24), (1, 46), (1, 51), (1, 54),
        (2, 1), (2, 16), (2, 55),
        (3, 1), (3, 16), (3, 21), (3, 24),
        (4, 1), (4, 7), (4, 20), (4, 41), (4, 43),
        (5, 1), (5, 2), (5, 9), (5, 26),
        (6, 1), (6, 15), (6, 16), (6, 26), (6, 35), (6, 81),
        (7, 1), (7, 10), (7, 31), (7, 34), (7, 40),
        (8, 1), (8, 25), (8, 40),
        (9, 4), (9, 24), (9, 33), (9, 35), (9, 44),
        (10, 1), (10, 14),
        (11, 1), (11, 11), (11, 17), (11, 20), (11, 44), (11, 47),
        (12, 1), (12, 3), (12, 4), (12, 5), (12, 15), (12, 18), (12, 40),
        (13, 1), (13, 14),
        (14, 1), (14, 10), (14, 17),
        (15, 1), (15, 24), (15, 29),
        (16, 1), (16, 12), (16, 13), (16, 14), (16, 20), (16, 24), (16, 43),
        (17, 1), (17, 27),
        (18, 10), (18, 17),
        (19, 1), (19, 19),
        (20, 1), (20, 5), (20, 8),
        (21, 1), (21, 12), (21, 15), (21, 23), (21, 30),
        (22, 1), (22, 7), (22, 19),
        (23, 1), (23, 9), (23, 32),
        (24, 1), (24, 24), (24, 31),
        (25, 1), (25, 31),
        (26, 1), (26, 25), (26, 32),
        (27, 1), (27, 12), (27, 29), (27, 34),
        (28, 1), (28, 2), (28, 21),
        (29, 1), (29, 3), (29, 5), (29, 16), (29, 29), (29, 30),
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
    check("bracketed verses in loaded 1 Chronicles chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (5:1 opening, 5:2 closing)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:1, 1:2, 1:3, 1:4, 1:24, 1:25, 1:26, 3:16, 3:21, 9:24, 16:20, 16:24, 21:12, 21:23, 28:2, 29:3, 29:5 — whole book 17)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded 1 Chronicles chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded 1 Chronicles chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period (`.`) verses in loaded 1 Chronicles chapters (1961): none, matches expected", period_found == expected_periods,
          f"{period_found} vs {expected_periods}")

    if loaded_n >= 1:
        x11 = vmap.get((1, 1), {})
        check("1:1 Korean text (아담, 셋, 에노스,)",
              x11.get("ko") == '아담, 셋, 에노스,',
              str(x11.get("ko")))
        check("1:1 WLC Hebrew text (אָדָם שֵׁת אֱנוֹשׁ׃)",
              x11.get("he") == 'אָדָ֥ם שֵׁ֖ת אֱנֽוֹשׁ׃',
              str(x11.get("he")))
        check("1:54 Korean text (last verse of chapter 1 — 막디엘 족장과 이람 족장이라 에돔 족장이 이러하였더라)",
              vmap.get((1, 54), {}).get("ko") == '막디엘 족장과 이람 족장이라 에돔 족장이 이러하였더라',
              str(vmap.get((1, 54), {}).get("ko"))[-50:])
        check("5:1 Korean text keeps opening parenthesis (이스라엘의 장자 르우벤의 아들들은 이러하니라 (르우벤은 …)",
              vmap.get((5, 1), {}).get("ko", "").startswith("이스라엘의 장자 르우벤의 아들들은 이러하니라 (르우벤은 ")
              and vmap.get((5, 1), {}).get("ko", "").endswith("기록할 것이 아니니라"),
              str(vmap.get((5, 1), {}).get("ko"))[-60:])
        check("5:2 Korean text keeps closing parenthesis (… 났을찌라도 장자의 명분은 요셉에게 있으니라))",
              vmap.get((5, 2), {}).get("ko") == '유다는 형제보다 뛰어나고 주권자가 유다로 말미암아 났을찌라도 장자의 명분은 요셉에게 있으니라)',
              str(vmap.get((5, 2), {}).get("ko")))
        check("5:26 Korean text (last verse of chapter 5 — … 오늘날까지 거기 있으니라)",
              vmap.get((5, 26), {}).get("ko", "").endswith("저희가 오늘날까지 거기 있으니라"),
              str(vmap.get((5, 26), {}).get("ko"))[-50:])
        for ref, ket, qer in [
            ((1, 11), 'לודיים', 'לוּדִ֧ים'),
            ((1, 46), 'עיות', 'עֲוִֽית'),
            ((1, 51), 'עליה', 'עַֽלְוָ֖ה'),
            ((2, 16), 'ואחיתיהם', 'וְאַחְיוֹתֵיהֶ֖ם'),
            ((2, 55), 'ישבו', 'יֹשְׁבֵ֣י'),
            ((3, 24), 'הדיוהו', 'הוֹדַוְיָ֡הוּ'),
            ((4, 7), 'יצחר', 'וְצֹ֖חַר'),
            ((4, 20), 'ותולון', 'וְתִיל֑וֹן'),
            ((4, 41), 'המעינים', 'הַמְּעוּנִ֨ים'),
            ((7, 1), 'ישיב', 'יָשׁ֥וּב'),
            ((7, 10), 'יעיש', 'יְע֡וּשׁ'),
            ((7, 31), 'ברזות', 'בִרְזָֽיִת'),
            ((7, 34), 'ורוהגה יחבה', 'וְרָהְגָּ֖ה וְחֻבָּ֥ה'),
            ((8, 25), 'ופניאל', 'וּפְנוּאֵ֖ל'),
            ((9, 4), 'בנימן', 'בָּנִ֔י מִן'),
            ((9, 33), 'פטירים', 'פְּטוּרִ֑ים'),
            ((9, 35), 'יעואל', 'יְעִיאֵ֑ל'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept",
                  x.get("ketiv") == ket and x.get("qere") == qer, str(x)[:200])
            check(f"{ref[0]}:{ref[1]} he carries the qere reading ({qer})",
                  all(w in x.get("he", "") for w in qer.split(" ")), x.get("he", ""))
        x61 = vmap.get((6, 1), {})
        check("6:1 = WLC 5:27 (he_ref 5:27 · KO 레위의 아들들은 게르손과 그핫과 므라리요 · HE בְּנֵי לֵוִי גֵּרְשׁוֹן קְהָת וּמְרָרִי׃)",
              x61.get("he_ref") == "5:27"
              and x61.get("ko") == "레위의 아들들은 게르손과 그핫과 므라리요"
              and x61.get("he") == "בְּנֵ֖י לֵוִ֑י גֵּרְשׁ֕וֹן קְהָ֖ת וּמְרָרִֽי׃"
              and "개역한글 6:1 = 히브리어 WLC 5:27" in x61.get("he_note", ""),
              str(x61)[:220])
        x615 = vmap.get((6, 15), {})
        check("6:15 = WLC 5:41 (he_ref 5:41 · last verse before the shift — … 여호사닥도 갔었더라)",
              x615.get("he_ref") == "5:41"
              and x615.get("ko", "").endswith("여호사닥도 갔었더라")
              and x615.get("he", "").endswith("בְּיַ֖ד נְבֻכַדְנֶאצַּֽר׃")
              and "개역한글 6:15 = 히브리어 WLC 5:41" in x615.get("he_note", ""),
              str(x615)[-200:])
        x616 = vmap.get((6, 16), {})
        check("6:16 = WLC 6:1 (he_ref 6:1 · KO 레위의 아들들은 게르손과 그핫과 므라리며 · HE בְּנֵי לֵוִי גֵּרְשֹׁם קְהָת וּמְרָרִי׃)",
              x616.get("he_ref") == "6:1"
              and x616.get("ko") == "레위의 아들들은 게르손과 그핫과 므라리며"
              and x616.get("he") == "בְּנֵ֖י לֵוִ֑י גֵּרְשֹׁ֕ם קְהָ֖ת וּמְרָרִֽי׃"
              and "개역한글 6:16 = 히브리어 WLC 6:1" in x616.get("he_note", ""),
              str(x616)[:220])
        x626 = vmap.get((6, 26), {})
        check("6:26 (= WLC 6:11) ketiv/qere: ketiv בנו, qere בְּנֵי֙ kept (he_ref 6:11)",
              x626.get("ketiv") == "בנו" and x626.get("qere") == "בְּנֵי֙" and x626.get("he_ref") == "6:11"
              and "בְּנֵי֙" in x626.get("he", ""),
              str(x626)[:240])
        x635 = vmap.get((6, 35), {})
        check("6:35 (= WLC 6:20) ketiv/qere: ketiv ציף, qere צוּף֙ kept (he_ref 6:20)",
              x635.get("ketiv") == "ציף" and x635.get("qere") == "צוּף֙" and x635.get("he_ref") == "6:20"
              and "צוּף֙" in x635.get("he", ""),
              str(x635)[:240])
        x681 = vmap.get((6, 81), {})
        check("6:81 = WLC 6:66 (he_ref 6:66 · last verse of chapter 6 — 헤스본과 그 들과 야셀과 그 들을 주었더라)",
              x681.get("he_ref") == "6:66"
              and x681.get("ko") == "헤스본과 그 들과 야셀과 그 들을 주었더라"
              and x681.get("he", "").endswith("וְאֶת־מִגְרָשֶֽׁיהָ׃")
              and "개역한글 6:81 = 히브리어 WLC 6:66" in x681.get("he_note", ""),
              str(x681)[-200:])
        check("7:1 aligned 1:1 again (no he_ref after the shift; 7..10 1:1)",
              "he_ref" not in vmap.get((7, 1), {}) and "절 번호 차이" not in vmap.get((7, 1), {}).get("he_note", ""),
              str(vmap.get((7, 1), {}))[:120])
        x734 = vmap.get((7, 34), {})
        check("7:34 ketiv/qere two pairs: ketiv 'ורוהגה יחבה', qere 'וְרָהְגָּ֖ה וְחֻבָּ֥ה' kept",
              x734.get("ketiv") == "ורוהגה יחבה" and x734.get("qere") == "וְרָהְגָּ֖ה וְחֻבָּ֥ה"
              and "וְרָהְגָּ֖ה" in x734.get("he", "") and "וְחֻבָּ֥ה" in x734.get("he", ""),
              str(x734)[:240])
        x94 = vmap.get((9, 4), {})
        check("9:4 ketiv/qere: ketiv בנימן, qere two words בָּנִ֔י מִן kept",
              x94.get("ketiv") == "בנימן" and x94.get("qere") == "בָּנִ֔י מִן"
              and "בָּנִ֔י" in x94.get("he", "") and "מִן" in x94.get("he", ""),
              str(x94)[:240])
        check("9:24 Korean text keeps comma (이 문지기가 동, 서, 남, 북 사방에 섰고)",
              vmap.get((9, 24), {}).get("ko") == "이 문지기가 동, 서, 남, 북 사방에 섰고",
              str(vmap.get((9, 24), {}).get("ko")))
        check("10:1 Korean text (블레셋 사람과 이스라엘이 싸우더니 … 길보아산에서 죽임을 받고 엎드러지니라)",
              vmap.get((10, 1), {}).get("ko") == "블레셋 사람과 이스라엘이 싸우더니 이스라엘 사람들이 블레셋 사람 앞에서 도망하다가 길보아산에서 죽임을 받고 엎드러지니라",
              str(vmap.get((10, 1), {}).get("ko")))
        check("10:14 Korean text (last verse of batch 1 — 여호와께 묻지 아니하였으므로 … 다윗에게 돌리셨더라)",
              vmap.get((10, 14), {}).get("ko") == "여호와께 묻지 아니하였으므로 여호와께서 저를 죽이시고 그 나라를 이새의 아들 다윗에게 돌리셨더라",
              str(vmap.get((10, 14), {}).get("ko"))[-50:])
        check("10:14 WLC Hebrew text (last verse of batch 1 — … לְדָוִד בֶּן־יִשָׁי׃)",
              vmap.get((10, 14), {}).get("he") == "וְלֹֽא־דָרַ֥שׁ בַּֽיהוָ֖ה וַיְמִיתֵ֑הוּ וַיַּסֵּב֙ אֶת־הַמְּלוּכָ֔ה לְדָוִ֖יד בֶּן־יִשָֽׁי׃",
              str(vmap.get((10, 14), {}).get("he"))[-60:])
        check("chapters 1..10 have 54, 55, 24, 43, 26, 81, 40, 40, 44, 14 verse slots (421; KRV 421; WLC 421)",
              [c["verse_count"] for c in data["chapters"][:10]] == [54, 55, 24, 43, 26, 81, 40, 40, 44, 14]
              and [c["ko_count"] for c in data["chapters"][:10]] == [54, 55, 24, 43, 26, 81, 40, 40, 44, 14]
              and [c["he_count"] for c in data["chapters"][:10]] == [54, 55, 24, 43, 26, 81, 40, 40, 44, 14]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 421
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 421
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10: 19 ketiv/qere verses (20 pairs); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 1 <= r[0] <= 10)
              and len([r for r in EXPECTED_QERE if 1 <= r[0] <= 10]) == 19
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 1 <= r[0] <= 10) == 20
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 421/421 verses end with sof pasuq · paseq 12 verses · maqqef 247 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 421
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 12
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 247,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapter 6: 81 he_ref verses — 6:1..15 = WLC 5:27..41 and 6:16..81 = WLC 6:1..66; 1..5·7..10 aligned 1:1",
              sorted(r for r in he_ref_found if r[0] == 6) == [(6, v) for v in range(1, 82)]
              and vmap.get((6, 1), {}).get("he_ref") == "5:27"
              and all(vmap.get((6, v), {}).get("he_ref") == f"5:{v + 26}" for v in range(1, 16))
              and all(vmap.get((6, v), {}).get("he_ref") == f"6:{v - 15}" for v in range(16, 82))
              and "he_ref" not in vmap.get((5, 26), {}) and "he_ref" not in vmap.get((7, 1), {}),
              str(sorted(r for r in he_ref_found if r[0] == 6)[:5]))
        check("batch 1 chapters 1..10 intact: 421 slots, 421 KRV, 421 WLC, no omission, total_chapters 29, is_partial true",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 421
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 421
              and sum(c["he_count"] for c in data["chapters"][:10]) == 421
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS) and data["book"]["total_chapters"] == 29
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["counts"]["ko_omitted"] == [{"chapter": 16, "verse": 13}],
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, "
              f"is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
    if loaded_n >= 20:
        check("batch 2 chapters 11..20: 261 slots (47, 40, 14, 17, 29, 43, 27, 17, 19, 8), 260 KRV rows, 261 he slots covering 262 WLC verses (ch12 slot 12:4 = WLC 12:4+12:5), ko_omitted 16:13",
              [c["verse_count"] for c in data["chapters"][10:20]] == [47, 40, 14, 17, 29, 43, 27, 17, 19, 8]
              and [c["ko_count"] for c in data["chapters"][10:20]] == [47, 40, 14, 17, 29, 42, 27, 17, 19, 8]
              and [c["he_count"] for c in data["chapters"][10:20]] == [47, 40, 14, 17, 29, 43, 27, 17, 19, 8]
              and sum(c["verse_count"] for c in data["chapters"][10:20]) == 261
              and sum(c["ko_count"] for c in data["chapters"][10:20]) == 260
              and sum(c["he_count"] for c in data["chapters"][10:20]) == 261
              and data["chapters"][15]["omitted_ko_verses"] == [13]
              and all(c["omitted_ko_verses"] == [] for i, c in enumerate(data["chapters"][10:20], 11) if i != 16),
              f"{[c['verse_count'] for c in data['chapters'][10:20]]} / ko {[c['ko_count'] for c in data['chapters'][10:20]]} / he {[c['he_count'] for c in data['chapters'][10:20]]}")
        check("chapters 1..20 subtotals: 682 slots, 681 KRV rows, 683 WLC verses (slot 12:4 joins WLC 12:4+12:5) — whole book KRV 941 / WLC 943",
              sum(c["verse_count"] for c in data["chapters"][:20]) == 682
              and sum(c["ko_count"] for c in data["chapters"][:20]) == 681
              and sum(c["he_count"] for c in data["chapters"][:20]) == 682
              and data["chapters"][15]["omitted_ko_verses"] == [13]
              and sum(1 for r in wlc_used if r[0] <= 20) == 683
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
              f"slots {sum(c['verse_count'] for c in data['chapters'][:20])} ko {sum(c['ko_count'] for c in data['chapters'][:20])} he {sum(c['he_count'] for c in data['chapters'][:20])} wlc {sum(1 for r in wlc_used if r[0] <= 20)}")
        check("chapters 11..20: 13 ketiv/qere verses (13 pairs); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))
              == sorted(r for r in EXPECTED_QERE if 11 <= r[0] <= 20)
              and len([r for r in EXPECTED_QERE if 11 <= r[0] <= 20]) == 13
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 11 <= r[0] <= 20) == 13
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 20 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..20: 261/261 slots end with sof pasuq (16:13 carries WLC 16:13) · paseq 19 verses · maqqef 200 verses",
              sum(1 for c in data["chapters"][10:20] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 261
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if PASEQ in x["he"]) == 19
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if MAQQEF in x["he"]) == 200,
              f"sof {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][10:20] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..20: reversed nun 0 · puncta 0 · large letters 0",
              sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][10:20] for x in c["verses"] if "x-large" in x["he"]) == 0)
        check("chapter 12: 37 he_ref verses — slot 12:4 = WLC 12:4+12:5 (joined) and slots 12:5..40 = WLC 12:6..41; 12:1..3 aligned 1:1",
              sorted(r for r in he_ref_found if r[0] == 12) == [(12, v) for v in range(4, 41)]
              and vmap.get((12, 4), {}).get("he_ref") == "12:4+12:5"
              and all(vmap.get((12, v), {}).get("he_ref") == f"12:{v + 1}" for v in range(5, 41))
              and all("he_ref" not in vmap.get((12, v), {}) for v in range(1, 4))
              and "he_ref" not in vmap.get((11, 47), {}) and "he_ref" not in vmap.get((13, 1), {}),
              str(sorted(r for r in he_ref_found if r[0] == 12)[:5]))
        check("chapter 16: 43 slots (1..43), slot 16:13 ko null + ko_omitted (개역한글 1961 「상동」, sqlite has no 16:13 row) with WLC 16:13; 16:12 and 16:14..43 aligned 1:1",
              [x["v"] for x in data["chapters"][15]["verses"]] == list(range(1, 44))
              and data["chapters"][15]["verse_count"] == 43 and data["chapters"][15]["ko_count"] == 42 and data["chapters"][15]["he_count"] == 43
              and vmap.get((16, 13), {}).get("ko") is None and vmap.get((16, 13), {}).get("ko_omitted") is True
              and nfc(vmap.get((16, 13), {}).get("he", "")) == nfc("זֶ֚רַע יִשְׂרָאֵ֣ל עַבְדּ֔וֹ בְּנֵ֥י יַעֲקֹ֖ב בְּחִירָֽיו׃")
              and vmap.get((16, 13), {}).get("ko_note") == KO_OMITTED_NOTE
              and vmap.get((16, 12), {}).get("ko") == "그 종 이스라엘의 후손 곧 택하신 야곱의 자손 너희는 그 행하신 기사와 그 이적과 그 입의 판단을 기억할찌어다"
              and nfc(vmap.get((16, 12), {}).get("he", "")) == nfc("זִכְר֗וּ נִפְלְאֹתָיו֙ אֲשֶׁ֣ר עָשָׂ֔ה מֹפְתָ֖יו וּמִשְׁפְּטֵי־פִֽיהוּ׃")
              and nfc(vmap.get((16, 14), {}).get("he", "")) == nfc("ה֚וּא יְהוָ֣ה אֱלֹהֵ֔ינוּ בְּכָל־הָאָ֖רֶץ מִשְׁפָּטָֽיו׃")
              and all("he_ref" not in vmap.get((16, v), {}) for v in range(1, 44)),
              str(vmap.get((16, 13), {}))[:220])

        check("12:4 = WLC 12:4+12:5 (he_ref 12:4+12:5 · KO 기브온 사람 … 그데라 사람 요사밧과 · HE both WLC verses joined)",
              vmap.get((12, 4), {}).get("he_ref") == "12:4+12:5"
              and "개역한글 12:4 = 히브리어 WLC 12:4+12:5" in vmap.get((12, 4), {}).get("he_note", "")
              and nfc(vmap.get((12, 4), {}).get("he", "")).startswith(nfc("וְיִֽשְׁמַֽעְיָ֧ה"))
              and nfc(vmap.get((12, 4), {}).get("he", "")).endswith(nfc("הַגְּדֵרָתִֽי׃"))
              and vmap.get((12, 4), {}).get("he", "").count("׃") == 2,
              str(vmap.get((12, 4), {}))[:240])
        check("12:5 = WLC 12:6 with ketiv/qere (ketiv החריפי, qere הַחֲרוּפִֽי = 하룹 사람 · he_ref 12:6)",
              vmap.get((12, 5), {}).get("he_ref") == "12:6"
              and vmap.get((12, 5), {}).get("ketiv") == "החריפי" and vmap.get((12, 5), {}).get("qere") == "הַחֲרוּפִֽי"
              and vmap.get((12, 5), {}).get("ko") == "엘루새와 여리못과 브아랴와 스마랴와 하룹 사람 스바댜와",
              str(vmap.get((12, 5), {}))[:220])
        check("12:40 = WLC 12:41 (he_ref 12:41 · last verse of chapter 12 — 이스라엘 가운데 희락이 있음이었더라)",
              vmap.get((12, 40), {}).get("he_ref") == "12:41"
              and vmap.get((12, 40), {}).get("ko", "").endswith("이스라엘 가운데 희락이 있음이었더라")
              and nfc(vmap.get((12, 40), {}).get("he", "")).endswith(nfc("שִׂמְחָ֖ה בְּיִשְׂרָאֵֽל׃")),
              str(vmap.get((12, 40), {}))[-160:])
        check("16:20 and 16:24 Korean text keep comma (…에게로, … / …중에, …)",
              vmap.get((16, 20), {}).get("ko") == "이 족속에게서 저 족속에게로, 이 나라에서 다른 민족에게로 유리하였도다"
              and vmap.get((16, 24), {}).get("ko") == "그 영광을 열방 중에, 그 기이한 행적을 만민 중에 선포할찌어다",
              str(vmap.get((16, 20), {}).get("ko")) + " | " + str(vmap.get((16, 24), {}).get("ko")))
        check("20:5 ketiv/qere (ketiv יעור, qere יָעִ֗יר · 야일의 아들 엘하난)",
              vmap.get((20, 5), {}).get("ketiv") == "יעור" and vmap.get((20, 5), {}).get("qere") == "יָעִ֗יר"
              and "יָעִ֗יר" in vmap.get((20, 5), {}).get("he", "") and "he_ref" not in vmap.get((20, 5), {}),
              str(vmap.get((20, 5), {}))[:200])
        check("20:8 Korean text (last verse of batch 2 — 가드 장대한 자의 소생이라도 다윗의 손과 그 신복의 손에 다 죽었더라)",
              vmap.get((20, 8), {}).get("ko") == "가드 장대한 자의 소생이라도 다윗의 손과 그 신복의 손에 다 죽었더라"
              and nfc(vmap.get((20, 8), {}).get("he", "")).endswith(nfc("וַיִּפְּל֥וּ בְיַד־דָּוִ֖יד וּבְיַד־עֲבָדָֽיו׃")),
              str(vmap.get((20, 8), {}).get("ko"))[-50:])

    if loaded_n >= 29:
        check("batch 3 chapters 21..29: 260 slots (30, 19, 32, 31, 31, 32, 34, 21, 30), 260 KRV rows, 260 he slots covering 260 WLC verses, no ko_omitted — aligned 1:1 with WLC (no he_ref)",
              [c["verse_count"] for c in data["chapters"][20:29]] == [30, 19, 32, 31, 31, 32, 34, 21, 30]
              and [c["ko_count"] for c in data["chapters"][20:29]] == [30, 19, 32, 31, 31, 32, 34, 21, 30]
              and [c["he_count"] for c in data["chapters"][20:29]] == [30, 19, 32, 31, 31, 32, 34, 21, 30]
              and sum(c["verse_count"] for c in data["chapters"][20:29]) == 260
              and sum(c["ko_count"] for c in data["chapters"][20:29]) == 260
              and sum(c["he_count"] for c in data["chapters"][20:29]) == 260
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][20:29])
              and all("he_ref" not in x for c in data["chapters"][20:29] for x in c["verses"]),
              f"{[c['verse_count'] for c in data['chapters'][20:29]]} / ko {[c['ko_count'] for c in data['chapters'][20:29]]} / he {[c['he_count'] for c in data['chapters'][20:29]]}")
        check("whole book 1 Chronicles: 942 slots, 941 KRV rows, 942 he slots covering 943 WLC verses (slot 12:4 = WLC 12:4+12:5), 29/29 chapters, is_partial false",
              total_slots == 942 and total_ko == 941 and total_he == 942
              and data["counts"] == {
                  "chapters": 29, "verse_slots": 942, "ko_verses": 941, "he_verses": 942,
                  "ko_omitted": [{"chapter": 16, "verse": 13}],
              }
              and data["book"]["is_partial"] is False and data["book"]["chapters"] == 29
              and len(ch_entries) == 1 and ch_entries[0].get("chapters") == 29
              and ch_entries[0].get("is_partial") is False and ch_entries[0].get("verse_slots") == 942
              and ch_entries[0].get("ko_verses") == 941 and ch_entries[0].get("he_verses") == 942,
              f"{data['counts']} / index {ch_entries[0] if ch_entries else None}")
        check("chapters 21..29: 8 ketiv/qere verses (8 pairs, slot = WLC verse); no ketiv-only / qere-only verse",
              sorted(r for r, x in vmap.items() if 21 <= r[0] <= 29 and ("ketiv" in x or "qere" in x))
              == [(22, 7), (23, 9), (24, 24), (25, 1), (26, 25), (27, 12), (27, 29), (29, 16)]
              and len([r for r in EXPECTED_QERE if 21 <= r[0] <= 29]) == 8
              and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 21 <= r[0] <= 29) == 8
              and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
              str(sorted(r for r, x in vmap.items() if 21 <= r[0] <= 29 and ("ketiv" in x or "qere" in x))))
        check("chapters 21..29: 260/260 slots end with sof pasuq · paseq 22 verses · maqqef 162 verses",
              sum(1 for c in data["chapters"][20:29] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 260
              and sum(1 for c in data["chapters"][20:29] for x in c["verses"] if PASEQ in x["he"]) == 22
              and sum(1 for c in data["chapters"][20:29] for x in c["verses"] if MAQQEF in x["he"]) == 162,
              f"sof {sum(1 for c in data['chapters'][20:29] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][20:29] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][20:29] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 21..29: reversed nun 0 · puncta 0 · large letters 0 · ketiv-only 0",
              sum(1 for c in data["chapters"][20:29] for x in c["verses"] if "\u05C6" in x["he"]) == 0
              and sum(1 for c in data["chapters"][20:29] for x in c["verses"] if "\u05C4" in x["he"] or "\u05C5" in x["he"]) == 0
              and sum(1 for c in data["chapters"][20:29] for x in c["verses"] if "x-large" in x["he"]) == 0
              and sum(1 for c in data["chapters"][20:29] for x in c["verses"] if "ketiv" in x and "qere" not in x) == 0)
        check("whole book: paseq 53 verses · maqqef 609 verses · sof pasuq 942/942 slots · ko_omitted 16:13 only",
              paseq_verses == 53 and maqqef_verses == 609 and sof_pasuq_missing == 0
              and omitted_found == [(16, 13)],
              f"paseq {paseq_verses} · maqqef {maqqef_verses} · sof-missing {sof_pasuq_missing}")
        check("21:1 Korean/Hebrew text (사단이 일어나 이스라엘을 대적하고 … / וַיַּֽעֲמֹ֥ד שָׂטָ֖ן עַל־יִשְׂרָאֵ֑ל …)",
              vmap.get((21, 1), {}).get("ko") == "사단이 일어나 이스라엘을 대적하고 다윗을 격동하여 이스라엘을 계수하게 하니라"
              and nfc(vmap.get((21, 1), {}).get("he", "")) == nfc("וַיַּֽעֲמֹ֥ד שָׂטָ֖ן עַל־יִשְׂרָאֵ֑ל וַיָּ֨סֶת֙ אֶת־דָּוִ֔יד לִמְנ֖וֹת אֶת־יִשְׂרָאֵֽל׃"),
              str(vmap.get((21, 1), {}))[:200])
        check("21:12 · 21:23 · 28:2 · 29:3 · 29:5 Korean text keep comma verbatim",
              vmap.get((21, 12), {}).get("ko", "").startswith("혹 삼년 기근일찌, 혹 네가 석달을 대적에게 패하여")
              and vmap.get((21, 23), {}).get("ko", "").find("소들은 번제물로, 곡식 떠는 기계는 화목으로, 밀은 소제물로") >= 0
              and vmap.get((28, 2), {}).get("ko", "").find("나의 형제들, 나의 백성들아 내 말을 들으라") >= 0
              and vmap.get((29, 3), {}).get("ko", "").find("나의 사유의 금, 은으로") >= 0
              and vmap.get((29, 5), {}).get("ko", "").startswith("금, 은 그릇을 만들며")
              and all("(" not in vmap.get(ref, {}).get("ko", "") and ")" not in vmap.get(ref, {}).get("ko", "") for ref in [(21, 12), (21, 23), (28, 2), (29, 3), (29, 5)]),
              " | ".join(str(vmap.get(ref, {}).get("ko", ""))[:40] for ref in [(21, 12), (21, 23), (28, 2), (29, 3), (29, 5)]))
        for ref, ket, qer in [
            ((22, 7), 'בנו', 'בְּנִ֕י'),
            ((23, 9), 'שלמות', 'שְׁלוֹמִ֧ית'),
            ((24, 24), 'שמור', 'שָׁמִֽיר'),
            ((25, 1), 'הנביאים', 'הַֽנִּבְּאִ֛ים'),
            ((26, 25), 'ושלמות', 'וּשְׁלֹמִ֥ית'),
            ((27, 12), 'לבנימיני', 'לַבֵּ֣ן ׀יְמִינִ֑י'),
            ((27, 29), 'שטרי', 'שִׁרְטַ֖י'),
            ((29, 16), 'היא', 'ה֖וּא'),
        ]:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket}, qere {qer} kept (he carries the qere reading)",
                  x.get("ketiv") == ket and x.get("qere") == qer
                  and all(w in x.get("he", "") for w in qer.split(" "))
                  and "케티브" in x.get("he_note", "") and "he_ref" not in x,
                  str(x)[:220])
        check("27:12 qere carries a paseq (לַבֵּ֣ן ׀יְמִינִ֑י) and the verse has a paseq in the reading text",
              vmap.get((27, 12), {}).get("qere") == "לַבֵּ֣ן ׀יְמִינִ֑י"
              and "לַבֵּ֣ן ׀יְמִינִ֑י" in vmap.get((27, 12), {}).get("he", "")
              and PASEQ in vmap.get((27, 12), {}).get("he", ""),
              str(vmap.get((27, 12), {}).get("he")))
        check("29:30 Korean/Hebrew text (last verse of 1 Chronicles — 또 저의 왕 된 일과 그 권세와 … 다 기록되니라)",
              vmap.get((29, 30), {}).get("ko") == "또 저의 왕 된 일과 그 권세와 저와 이스라엘과 온 세상 열국의 지난 시사가 다 기록되니라"
              and nfc(vmap.get((29, 30), {}).get("he", "")).startswith(nfc("עִ֥ם כָּל־מַלְכוּת֖וֹ"))
              and nfc(vmap.get((29, 30), {}).get("he", "")).endswith(nfc("הָאֲרָצֽוֹת׃")),
              str(vmap.get((29, 30), {}))[:200])
        check("29:29 Hebrew has no paseq in ga-dal (… וְעַל־דִּבְרֵ֖י גָּ֥ד הַחֹזֶֽה׃)",
              nfc(vmap.get((29, 29), {}).get("he", "")).endswith(nfc("וְעַל־דִּבְרֵ֖י גָּ֥ד הַחֹזֶֽה׃")),
              str(vmap.get((29, 29), {}).get("he"))[-60:])

    qere_in_data = sorted(ref for ref, x in vmap.items() if "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..29: 40 verses / 41 pairs — 1..10 19/20 + 11..20 13/13 + 21..29 8/8)",
          qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))
    ketiv_only_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x)
    expected_ketiv_only_refs = sorted(ref for ref in EXPECTED_KETIV_ONLY if ref[0] <= loaded_n)
    check("ketiv-only (empty qere) verses in loaded chapters match expected (none in 1 Chronicles)",
          ketiv_only_in_data == expected_ketiv_only_refs,
          f"{ketiv_only_in_data} vs {expected_ketiv_only_refs}")
    qere_only_refs = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    expected_qere_only_refs = sorted(ref for ref in EXPECTED_QERE_ONLY if ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters match expected (none in 1 Chronicles)",
          qere_only_refs == expected_qere_only_refs, f"{qere_only_refs} vs {expected_qere_only_refs}")
    for ref in expected_qere_only_refs:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} qere-only verse: he carries {EXPECTED_QERE_ONLY[ref]} and has no ketiv/qere/he_note fields",
              EXPECTED_QERE_ONLY[ref] in x.get("he", "") and "ketiv" not in x and "qere" not in x and "he_note" not in x,
              str(x)[:200])

    check("ko_omitted verses in loaded 1 Chronicles chapters match expected (16:13 only)",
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
