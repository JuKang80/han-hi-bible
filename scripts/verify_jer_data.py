#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Jeremiah sequential data (data/books/jer.json).

Loaded state: chapters 1..52 — COMPLETE Jeremiah (is_partial false, total_chapters
52 — 1,360 slots, 1,360 KRV rows, 1,360 slot texts over 1,364 WLC verses: batch 1
= 1..20 at 494 slots / 494 WLC verses + batch 2 = 21..40 at 513 slots / 517 WLC
verses + batch 3 = 41..52 at 353 slots / 353 WLC verses). This file audits the
loaded 1..N state (currently N = 52, complete).

Versification:
  * chapters 1..8 (8:1..22) and 10..20 are 1:1 with WLC.
  * chapter 8→9 boundary — 개역한글 9:1 = WLC 8:23 (WLC carries KJV:Jer.9.1),
    개역한글 9:2..26 = WLC 9:1..9:25 (WLC 9:1..9:25 carry KJV:Jer.9.2..9.26).
  → 26 he_ref slots in 1..20: 9:1..9:26.
  * No 「상동」 skipped printed verse number in 1..20 (every KRV chapter runs
    1..N without gaps; KLCCL prints the same verse numbers); no ko_omitted and
    no he_omitted verse in 1..52.
  * chapters 21..40: 17 chapters (22..31, 34..40) are 1:1 with WLC; three KRV
    chapters skip printed verse numbers as 「상동」 (no KRV sqlite row) and merge
    the WLC verses into the preceding slot (he_ref joined with "+"):
      - 21:2 「상동」 → slot 21:1 = WLC 21:1+21:2 (he_ref "21:1+21:2"),
        slots 21:3..14 = WLC 21:3..14.
      - 32:4·32:5 「상동」 → slot 32:3 = WLC 32:3+32:4+32:5 (he_ref
        "32:3+32:4+32:5"), slots 32:6..44 = WLC 32:6..44.
      - 33:11 「상동」 → slot 33:10 = WLC 33:10+33:11 (he_ref "33:10+33:11"),
        slots 33:12..26 = WLC 33:12..26.
  → 3 he_ref slots in 21..40 (29 in 1..40). Verse numbers 21:2 · 32:4 · 32:5 ·
    33:11 are not slots (KRV rows absent); slot numbers follow the printed KRV
    numbers.
  * chapters 41..52: every chapter is 1:1 with WLC (same verse numbers and
    counts as KRV: 18, 22, 13, 30, 5, 28, 7, 47, 39, 46, 64, 34 = 353) — no
    he_ref slot in 41..52 (29 he_ref slots in the whole book 1..52).

Batch 1 (1..20) specifics:
  * KRV 494 rows (chapter counts 19, 37, 25, 31, 31, 30, 34, 22, 26, 25, 23,
    17, 27, 22, 21, 21, 27, 23, 15, 18) and WLC 494 verses (same except ch8 =
    23 vs KRV 22 and ch9 = 25 vs KRV 26).
  * ketiv/qere 1..20: 53 verses / 58 pairs — 1:5, 2:15, 2:16, 2:20, 2:24,
    2:25, 2:27, 2:33, 3:2, 3:4, 3:5, 3:7, 3:19 (two pairs), 4:5, 4:19 (two
    pairs), 4:30, 5:6, 5:7, 5:24, 6:7, 6:21, 6:25 (two pairs), 6:29, 7:22,
    8:1, 8:6, 8:7, 9:8 (WLC 9:7), 10:13, 10:17, 13:16, 13:20 (two pairs),
    14:3, 14:14 (two pairs), 15:4, 15:9, 15:11, 15:16, 16:16, 17:8, 17:10,
    17:11, 17:13, 17:19, 17:23, 17:24, 18:3, 18:10, 18:16, 18:22, 18:23,
    19:2, 19:15. No ketiv-only / qere-only verse in 1..20.
  * WLC marks 1..20: every WLC verse ends with sof pasuq (494/494) and every
    slot ends with sof pasuq (494/494) · paseq 49 slots / 52 marks (by chapter
    3, 3, 0, 6, 1, 4, 5, 3, 2, 1, 3, 2, 1, 2, 2, 2, 6, 1, 2, 0; slot 9:1 =
    WLC 8:23 has no paseq) · maqqef 419 slots / 1,019 marks (by chapter 18, 29,
    19, 27, 25, 26, 31, 17, 25, 17, 20, 15, 23, 18, 18, 21, 21, 20, 13, 16) ·
    no reversed nun (U+05C6) · no puncta extraordinaria (U+05C4/U+05C5) · no
    large letter · no suspended letter · no small letter in 1..20 (the book's
    only x-small nun is at WLC 39:13 — batch 2).
    x-pe 1..20: 24 and x-samekh 1..20: 98 are paragraph markers (not verse
    text, skipped). Whole book: x-pe 58, x-samekh 246.
  * WLC `<note>` 1..20: 102 = 58 variant + 18 editorial (3 `n="1"`, 8 `c`,
    3 `q`, 1 `y`, 2 `k`, 1 `a`, 0 exegesis) + 26 KJV markers (WLC 8:23
    KJV:Jer.9.1 + WLC 9:1..9:25 KJV:Jer.9.2..9.26). No mid-verse KJV marker in
    1..40 — all 26 KJV notes sit at the head of their verse (0 in 21..40).
  * 개역한글(1961) punctuation 1..20: commas in 27 verses (43 commas: 1:18(2)·
    2:2·2:6(2)·4:6(3)·5:4·5:5·7:4(2)·7:34(3)·8:3·8:11·8:19·10:11·12:15·
    13:15(3)·13:16(2)·13:20·13:23·14:8·14:17·16:9·16:19(2)·17:6(2)·
    18:18(2)·19:9·20:14(2)·20:15·20:16(3)); no parenthesis, period, square
    bracket, ellipsis, 낫표 or `셀라`.

Batch 2 (21..40) specifics:
  * KRV 513 rows (chapter counts 13, 30, 40, 10, 38, 24, 22, 17, 32, 24, 40,
    42, 25, 22, 19, 32, 21, 28, 18, 16) and WLC 517 verses (same except ch21 =
    14 vs KRV 13, ch32 = 44 vs KRV 42, ch33 = 26 vs KRV 25 — the three merged
    slots above). 1..40: 1,007 slots = KRV 1,007 rows; WLC 1,011 verses.
  * ketiv/qere 21..40: 34 verses / 35 pairs (22:23 has two pairs; 32:3 = WLC
    32:4 pair עינו → עֵינָ֥יו) — 21:9, 21:12, 22:4, 22:6, 22:23, 23:18, 24:9,
    25:7, 25:13, 26:6, 26:18, 28:1, 29:14, 29:18, 29:23, 31:21, 31:39, 31:40,
    32:1, 32:3, 32:23, 32:35, 33:8, 33:26, 34:11, 34:17, 37:4, 37:19, 38:2,
    38:11, 39:16, 40:3, 40:8, 40:16. Ketiv-only (empty qere reading, ketiv
    stays in `he`): 38:16 את · 39:12 אם. Qere-only (qere reading without a
    ketiv word, reading text only, no fields): 31:38 בָּאִ֖ים.
    1..40: 87 verses / 93 pairs + 2 ketiv-only + 1 qere-only.
  * WLC marks 21..40: every slot ends with sof pasuq (513/513; 1..40 1,007/1,007)
    · paseq 62 slots / 67 marks (by chapter 1, 3, 2, 1, 3, 5, 1, 4, 4, 5, 6, 6,
    3, 1, 2, 3, 2, 4, 1, 5) · maqqef 475 slots / 1,556 marks (by chapter 12,
    28, 38, 10, 36, 24, 21, 16, 29, 19, 33, 35, 23, 20, 19, 31, 19, 28, 18, 16)
    · no reversed nun · no puncta extraordinaria · no large letter · no
    suspended letter · small letter (WLC x-small <seg>) 1 place: WLC 39:13 —
    the nun ן inside the word וּנְבֽוּשַׁזְבָּן֙ (word kept as-is). 1..40: paseq
    111 slots / 119 marks; maqqef 894 slots / 2,575 marks; small letter 1.
  * WLC `<note>` 21..40: 52 = 38 variant + 14 editorial (4 `n="1"`, 3 `c`,
    1 `q`, 2 `p`, 1 `a`, 1 `n="6"` small-letter note at 39:13, 1 `v`, 1
    exegesis at 29) + 0 KJV. 1..40: 154 = 96 variant + 32 editorial (exegesis
    1) + 26 KJV.
  * 개역한글(1961) punctuation 21..40: commas in 12 verses (19 commas: 22:18·
    22:29(3)·23:8·23:36·26:14·28:1·28:6·31:23(2)·31:38·33:2(2)·33:10(4)·
    36:30); no parenthesis, period, square bracket, ellipsis, 낫표 or `셀라`.
    1..40: commas in 39 verses (62 commas).

Batch 3 (41..52) specifics:
  * KRV 353 rows and WLC 353 verses (chapter counts 18, 22, 13, 30, 5, 28, 7,
    47, 39, 46, 64, 34 — 1:1 throughout, no 「상동」 skip). 1..52: 1,360 slots =
    KRV 1,360 rows; WLC 1,364 verses (4 WLC verses merged into 21:1, 32:3 ×2,
    33:10).
  * ketiv/qere 41..52: 32 verses / 43 pairs — 41:17, 42:6, 42:20, 43:10,
    43:11, 46:11, 48:4, 48:5, 48:7 (two pairs), 48:18, 48:20 (two pairs),
    48:21, 48:27, 48:44, 49:25, 49:28, 49:30, 49:36, 49:39 (two pairs), 50:6
    (two pairs), 50:8, 50:11 (four pairs), 50:15, 50:44, 51:9, 51:13, 51:34
    (five pairs), 52:1, 52:11, 52:21, 52:31, 52:32. Ketiv-only (empty qere
    reading, ketiv stays in `he`): 51:3 ידרך (the pointed יִדְרֹ֤ךְ before it
    is a separate WLC word and stays in the text as-is). Qere-only (qere
    reading without a ketiv word, reading text only, no fields): 50:29 לָהּ֙
    (note n="a"; inserted after the maqqef of יְהִי־). 1..52: 119 verses / 136
    pairs + 3 ketiv-only + 2 qere-only.
  * WLC marks 41..52: every slot ends with sof pasuq (353/353; 1..52
    1,360/1,360) · paseq 35 slots / 38 marks (by chapter 4, 2, 0, 6, 1, 2, 1,
    2, 5, 3, 5, 4; 44:26 · 49:37 · 51:37 carry two each) · maqqef 315 slots /
    896 marks (by chapter 17, 21, 13, 28, 5, 24, 7, 41, 34, 41, 53, 31) · no
    reversed nun · no puncta extraordinaria · no large letter · no suspended
    letter · no small letter in 41..52 (the book's only x-small nun is WLC
    39:13, batch 2). 1..52: paseq 146 slots / 157 marks; maqqef 1,209 slots /
    3,471 marks; small letter 1.
  * WLC `<note>` 41..52: 52 = 45 variant + 7 editorial (1 `n="k"` at 42:20
    and 48:5, 2 `c` at 48:30 and 48:32, 1 `n="1"` at 50:11, 1 `a` at 50:29, 1
    exegesis at 48:44) + 0 KJV. 1..52: 206 = 141 variant + 39 editorial
    (exegesis 2) + 26 KJV.
  * 개역한글(1961) punctuation 41..52: commas in 11 verses (13 commas: 44:28·
    46:3·46:16·46:18·46:27·48:17(3)·49:25·49:37·50:27·50:28·51:13); no
    parenthesis, period, square bracket, ellipsis, 낫표 or `셀라`.
    1..52: commas in 50 verses (75 commas).

Checks (exit non-zero on any failure):
  1. index.json JER entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters loaded_n, total_chapters 52, is_partial
     false at 52, verse_slots 1,360 at 52) + jer.json structure, chapters
     1..loaded_n, slot verse numbers (「상동」 skipped numbers 21:2 · 32:4 ·
     32:5 · 33:11); GEN .. ISA (first twenty-three OT books) unchanged and ISA
     still twenty-third; JER twenty-fourth (index 23, after ISA, before the
     New Testament); the 27 NT entries (MAT .. REV) present, in order and
     untouched; index has 52 book entries (25 OT + 27 NT).
  2. No "undefined"/"null"/"empty-string leaks"; no ko_omitted and no
     he_omitted verse anywhere in Jeremiah 1..52.
  3. Every verse carries Hebrew letters and niqqud/cantillation marks;
     every slot ends with sof pasuq; paseq/maqqef slot counts by chapter; no
     reversed nun / puncta / large / suspended letter; small letter only at
     39:13.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has 1,360 Jeremiah rows (whole book).
  5. Hebrew text is verbatim identical to the reading text parsed from the
     pinned WLC Jer.xml (openscriptures/morphhb, when --wlc is given) under
     the versification-aware slot → WLC mapping. Every WLC verse 1..52
     (1,364) is used once over 1,360 slots (9:1 = WLC 8:23, 9:2..9:26 = WLC
     9:1..9:25, 21:1 = WLC 21:1+21:2, 32:3 = WLC 32:3+32:4+32:5, 33:10 = WLC
     33:10+33:11; 41..52 1:1).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (1,360 slots = KRV 1,360 rows = he 1,360
     slot texts over WLC 1,364 verses; 52 chapters; ko_omitted 0, he_omitted
     0); he_ref 29 slots (26 in 1..20 + 3 in 21..40); paseq 146 slots / 157
     marks; maqqef 1,209 slots / 3,471 marks; ketiv/qere 119 verses / 136
     pairs; ketiv-only 3; qere-only 2.
  8. Punctuation printed in the 1961 text is kept verbatim: comma in 50
     verses (75 commas); no parenthesis, square bracket, period, 낫표, ellipsis
     or `셀라`.
  9. Ketiv/qere: 119 slots carry 136 ketiv/qere pairs; `he` carries the qere
     reading and the verse keeps ketiv, qere and he_note fields. Ketiv-only
     3 verses (38:16 · 39:12 · 51:3); qere-only 2 (31:38 · 50:29).
 10. Versification: 29 slots carry a he_ref verse-number note — 9:1 = WLC
     8:23, 9:2..9:26 = WLC 9:1..9:25, 21:1 = WLC 21:1+21:2, 32:3 = WLC
     32:3+32:4+32:5, 33:10 = WLC 33:10+33:11. Everything else (incl. all of
     41..52) is 1:1 with WLC.
 11. Batch 3 (41..52) completes the book: 52/52 chapters, is_partial false,
     total_chapters 52 in data and index.

Usage:
  python3 scripts/verify_jer_data.py \\
      --data data/books/jer.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Jer.xml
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
EXPECTED_WLC_JER_SHA256 = "0b54894a01c30c0d88b56c5e4fd6432688ef234e50227959cccb8c0a9209d762"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1364      # whole book (Jer.xml)
EXPECTED_KRV_VERSES = 1360      # whole book (pinned sqlite)
TOTAL_CHAPTERS = 52
BATCH_CHAPTERS = 52
BATCH_BOUNDARIES = (20, 40, 52)
# WLC Jer.xml chapter verse counts (WLC numbering, all 52 chapters, 1364 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    19, 37, 25, 31, 31, 30, 34, 23, 25, 25,
    23, 17, 27, 22, 21, 21, 27, 23, 15, 18,
    14, 30, 40, 10, 38, 24, 22, 17, 32, 24,
    40, 44, 26, 22, 19, 32, 21, 28, 18, 16,
    18, 22, 13, 30, 5, 28, 7, 47, 39, 46,
    64, 34,
]
# KRV 1961 chapter verse counts (pinned sqlite, all 52 chapters, 1360 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    19, 37, 25, 31, 31, 30, 34, 22, 26, 25,
    23, 17, 27, 22, 21, 21, 27, 23, 15, 18,
    13, 30, 40, 10, 38, 24, 22, 17, 32, 24,
    40, 42, 25, 22, 19, 32, 21, 28, 18, 16,
    18, 22, 13, 30, 5, 28, 7, 47, 39, 46,
    64, 34,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS
# 개역한글(1961) verse numbers that are not slots (「상동」, no sqlite row): none in 1..20;
# 21..40: 21:2 · 32:4 · 32:5 · 33:11 (merged into the preceding slot).
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {
    21: (2,),
    32: (4, 5),
    33: (11,),
}

# Slots that do NOT end with sof pasuq: none in Jeremiah 1..20 (494/494 end with sof pasuq).
EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# ---------------------------------------------------------------------------
# Versification mapping (개역한글 slot -> WLC part)
#   chapters 1..8             1:1 with WLC (slot v = WLC v; WLC 8:23 = KJV 9:1)
#   chapter 9                 개역한글 9:1 = WLC 8:23; slot v (2..26) = WLC 9:(v-1)
#   chapters 10..20           1:1 with WLC
#   chapter 21                slot 21:1 = WLC 21:1+21:2; slots 21:3..14 = WLC 21:3..14
#   chapters 22..31           1:1 with WLC
#   chapter 32                slot 32:3 = WLC 32:3+32:4+32:5; slots 32:6..44 = WLC 32:6..44
#   chapter 33                slot 33:10 = WLC 33:10+33:11; slots 33:12..26 = WLC 33:12..26
#   chapters 34..40           1:1 with WLC
#   chapters 41..52           1:1 with WLC (batch 3, complete)
# ---------------------------------------------------------------------------
NINTH_CHAPTER_SHIFT = 1

EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {(8, 23): "KJV:Jer.9.1"}
for _n in range(1, 26):
    EXPECTED_KJV_NOTES[(9, _n)] = f"KJV:Jer.9.{_n + 1}"
# WLC <note> stats for the loaded batch (1..loaded_n): (total, variant, KJV, editorial, exegesis)
EXPECTED_WLC_NOTE_STATS = {
    20: (102, 58, 26, 18, 0),
    40: (154, 96, 26, 32, 1),
    52: (206, 141, 26, 39, 2),
}


def slot_verse_numbers(ch: int) -> list[int]:
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


def wlc_parts_for(ch: int, v: int) -> tuple:
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 9:
        if v == 1:
            return ((8, 23),)
        return ((9, v - NINTH_CHAPTER_SHIFT),)
    # 「상동」 merged slots (KRV row holds several WLC verses, he_ref joined with "+"):
    if ch == 21 and v == 1:
        return ((21, 1), (21, 2))
    if ch == 32 and v == 3:
        return ((32, 3), (32, 4), (32, 5))
    if ch == 33 and v == 10:
        return ((33, 10), (33, 11))
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# WLC verse (2-tuple) → slots that use it.
WLC_TO_SLOTS: dict[tuple[int, int], list[tuple[int, int]]] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        for _p in wlc_parts_for(_ch, _v):
            _ref = (_p[0], _p[1])
            _slot = (_ch, _v)
            if _slot not in WLC_TO_SLOTS.setdefault(_ref, []):
                WLC_TO_SLOTS[_ref].append(_slot)

# Verse-number differences: 26 slots — 9:1 = WLC 8:23, 9:2..9:26 = WLC 9:1..9:25.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere in Jeremiah 1..20 (slot = 개역한글 chapter:verse): 53 verses / 58 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 5): [("אצורך", "אֶצָּרְךָ֤")],
    (2, 15): [("נצתה", "נִצְּת֖וּ")],
    (2, 16): [("ותחפנס", "וְתַחְפַּנְחֵ֑ס")],
    (2, 20): [("אעבד", "אֶעֱב֑וֹר")],
    (2, 24): [("נפשו", "נַפְשָׁהּ֙")],
    (2, 25): [("וגורנך", "וּגְרוֹנֵ֖ךְ")],
    (2, 27): [("ילדתני", "יְלִדְתָּ֔נוּ")],
    (2, 33): [("למדתי", "לִמַּ֖דְתְּ")],
    (3, 2): [("שגלת", "שֻׁכַּ֔בְתְּ")],
    (3, 4): [("קראתי", "קָרָ֥את")],
    (3, 5): [("דברתי", "דִבַּ֛רְתְּ")],
    (3, 7): [("ותראה", "וַתֵּ֛רֶא")],
    (3, 19): [("תקראו", "תִּקְרְאִי"), ("תשובו", "תָשֽׁוּבִי")],
    (4, 5): [("ותקעו", "תִּקְע֥וּ")],
    (4, 19): [("אחולה", "אוֹחִ֜ילָה"), ("שמעתי", "שָׁמַ֣עַתְּ")],
    (4, 30): [("ואתי", "וְאַ֨תְּ")],
    (5, 6): [("משבותיהם", "מְשׁוּבוֹתֵיהֶֽם")],
    (5, 7): [("אסלוח", "אֶֽסְלַֽח")],
    (5, 24): [("וירה", "יוֹרֶ֥ה")],
    (6, 7): [("בור", "בַּ֨יִר֙")],
    (6, 21): [("יאבדו", "וְאָבָֽדוּ")],
    (6, 25): [("תצאי", "תֵּֽצְאוּ֙"), ("תלכי", "תֵּלֵ֑כוּ")],
    (6, 29): [("מאשתם", "מֵאֵ֖שׁ תַּ֣ם")],
    (7, 22): [("הוציא", "הוֹצִיאִ֥י")],
    (8, 1): [("ויציאו", "יוֹצִ֣יאוּ")],
    (8, 6): [("במרצותם", "בִּמְר֣וּצָתָ֔ם")],
    (8, 7): [("וסוס", "וְסִיס֙")],
    (9, 8): [("שוחט", "שָׁח֛וּט")],
    (10, 13): [("ארץ", "הָאָ֑רֶץ")],
    (10, 17): [("ישבתי", "יֹשֶׁ֖בֶת")],
    (13, 16): [("ישית", "וְשִׁ֖ית")],
    (13, 20): [("שאי", "שְׂא֤וּ"), ("וראי", "וּרְא֔וּ")],
    (14, 3): [("צעוריהם", "צְעִירֵיהֶ֖ם")],
    (14, 14): [("ואלול", "וֶֽאֱלִיל֙"), ("ותרמות", "וְתַרְמִ֣ית")],
    (15, 4): [("לזועה", "לְזַֽעֲוָ֔ה")],
    (15, 9): [("באה", "בָּ֥א")],
    (15, 11): [("שרותך", "שֵֽׁרִיתִ֖יךָ")],
    (15, 16): [("דבריך", "דְבָֽרְךָ֙")],
    (16, 16): [("לדוגים", "לְדַיָּגִ֥ים")],
    (17, 8): [("ירא", "יִרְאֶה֙")],
    (17, 10): [("כדרכו", "כִּדְרָכָ֔יו")],
    (17, 11): [("ימו", "יָמָיו֙")],
    (17, 13): [("יסורי", "וְסוּרַי֙")],
    (17, 19): [("עם", "הָעָ֔ם")],
    (17, 23): [("שומע", "שְׁמ֔וֹעַ")],
    (17, 24): [("בה", "בּ֖וֹ")],
    (18, 3): [("והנהו", "וְהִנֵּה־ה֛וּא")],
    (18, 10): [("הרעה", "הָרַע֙")],
    (18, 16): [("שרוקת", "שְׁרִיק֣וֹת")],
    (18, 22): [("שיחה", "שׁוּחָה֙")],
    (18, 23): [("והיו", "וְיִהְי֤וּ")],
    (19, 2): [("החרסות", "הַֽחַרְסִ֑ית")],
    (19, 15): [("מבי", "מֵבִ֜יא")],
    # --- batch 2: chapters 21..40 (34 verses / 35 pairs; 22:23 two pairs; 32:3 = WLC 32:4) ---
    (21, 9): [("יחיה", "וְחָיָ֔ה")],
    (21, 12): [("מעלליהם", "מַעַלְלֵיכֶֽם")],
    (22, 4): [("ועבדו", "וַעֲבָדָ֖יו")],
    (22, 6): [("נושבה", "נוֹשָֽׁבוּ")],
    (22, 23): [("ישבתי", "יֹשַׁבְתְּ֙"), ("מקננתי", "מְקֻנַּ֖נְתְּ")],
    (23, 18): [("דברי", "דְּבָר֖וֹ")],
    (24, 9): [("לזועה", "לְזַעֲוָ֣ה")],
    (25, 7): [("הכעסוני", "הַכְעִיסֵ֛נִי")],
    (25, 13): [("והבאיתי", "וְהֵֽבֵאתִי֙")],
    (26, 6): [("הזאתה", "הַזֹּאת֙")],
    (26, 18): [("מיכיה", "מִיכָה֙")],
    (28, 1): [("בשנת", "בַּשָּׁנָה֙")],
    (29, 14): [("שביתכם", "שְׁבוּתְכֶ֗ם")],
    (29, 18): [("לזועה", "לְזַעֲוָ֜ה")],
    (29, 23): [("הו ידע", "הַיּוֹדֵ֥עַ")],
    (31, 21): [("הלכתי", "הָלָ֑כְתְּ")],
    (31, 39): [("קוה", "קָ֤ו")],
    (31, 40): [("השרמות", "הַשְּׁדֵמוֹת֩")],
    (32, 1): [("בשנת", "בַּשָּׁנָה֙")],
    (32, 3): [("עינו", "עֵינָ֥יו")],  # WLC 32:4, inside the 32:3 merge
    (32, 23): [("ובתרותך", "וּבְתוֹרָתְךָ֣")],
    (32, 35): [("החטי", "הַחֲטִ֥יא")],
    (33, 8): [("לכול", "לְכָל")],
    (33, 26): [("אשוב", "אָשִׁ֥יב")],
    (34, 11): [("ויכבישום", "וַֽיִּכְבְּשׁ֔וּם")],
    (34, 17): [("לזועה", "לְזַעֲוָ֔ה")],
    (37, 4): [("הכליא", "הַכְּלֽוּא")],
    (37, 19): [("ואיו", "וְאַיֵּה֙")],
    (38, 2): [("יחיה", "וְחָיָ֔ה")],
    (38, 11): [("הסחבות", "סְחָב֔וֹת")],
    (39, 16): [("מבי", "מֵבִ֨יא")],
    (40, 3): [("דבר", "הַדָּבָ֥ר")],
    (40, 8): [("עופי", "עֵיפַ֣י")],
    (40, 16): [("תעש", "תַּעֲשֵׂ֖ה")],
    # --- batch 3: chapters 41..52 (32 verses / 43 pairs; two pairs: 48:7·48:20·49:39·50:6; four: 50:11; five: 51:34) ---
    (41, 17): [("כמוהם", "כִּמְהָ֔ם")],
    (42, 6): [("אנו", "אֲנַ֜חְנוּ")],
    (42, 20): [("התעתים", "הִתְעֵיתֶם֮")],
    (43, 10): [("שפרורו", "שַׁפְרִיר֖וֹ")],
    (43, 11): [("ובאה", "וּבָ֕א")],
    (46, 11): [("הרביתי", "הִרְבֵּ֣ית")],
    (48, 4): [("צעוריה", "צְעִירֶֽיהָ")],
    (48, 5): [("הלחות", "הַלּוּחִ֔ית")],
    (48, 7): [("כמיש", "כְמוֹשׁ֙"), ("יחד", "יַחְדָּֽיו")],
    (48, 18): [("ישבי", "וּשְׁבִ֣י")],
    (48, 20): [("הילילי", "הֵילִ֣ילוּ"), ("וזעקי", "וּֽזְעָ֑קוּ")],
    (48, 21): [("מופעת", "מֵיפָֽעַת")],
    (48, 27): [("נמצאה", "נִמְצָ֑א")],
    (48, 44): [("הניס", "הַנָּ֞ס")],
    (49, 25): [("תהלה", "תְּהִלָּ֑ת")],
    (49, 28): [("נבוכדראצור", "נְבֽוּכַדְרֶאצַּ֣ר")],
    (49, 30): [("עליהם", "עֲלֵיכֶ֖ם")],
    (49, 36): [("עולם", "עֵילָֽם")],
    (49, 39): [("אשוב", "אָשִׁ֛יב"), ("שבית", "שְׁב֥וּת")],
    (50, 6): [("היה", "הָי֣וּ"), ("שובבים", "שֽׁוֹבְב֑וּם")],
    (50, 8): [("יצאו", "צֵ֑אוּ")],
    (50, 11): [("תשמחי", "תִשְׂמְחוּ֙"), ("תעלזי", "תַֽעֲלְז֔וּ"), ("תפושי", "תָפ֨וּשׁוּ֙"), ("ותצהלי", "וְתִצְהֲל֖וּ")],
    (50, 15): [("אשויתיה", "אָשְׁיוֹתֶ֔יהָ")],
    (50, 44): [("ארוצם", "אֲרִיצֵם֙")],
    (51, 9): [("רפאנו", "רִפִּ֣ינוּ")],
    (51, 13): [("שכנתי", "שֹׁכַנְתְּ֙")],
    (51, 34): [("אכלנו", "אֲכָלַ֣נִי"), ("הממנו", "הֲמָמַ֗נִי"), ("הציגנו", "הִצִּיגַ֨נִי֙"), ("בלענו", "בְּלָעַ֨נִי֙"), ("הדיחנו", "הֱדִיחָֽנִי")],
    (52, 1): [("חמיטל", "חֲמוּטַ֥ל")],
    (52, 11): [("בבית", "בֵֽית")],
    (52, 21): [("קומה", "קוֹמַת֙")],
    (52, 31): [("הכליא", "הַכְּלֽוּא")],
    (52, 32): [("מלכים", "הַמְּלָכִ֛ים")],
}
# Qere-only verses (qere reading without a ketiv word — reading text only, no fields):
# 31:38 — WLC note n="a" ("Adaptations to a Qere which the base text, by its
# design, does not indicate"); the qere בָּאִ֖ים is added to the reading text.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {
    (31, 38): "בָּאִ֖ים",
    # 50:29 — WLC note n="a"; the qere לָהּ֙ is inserted after the maqqef of יְהִי־
    (50, 29): "לָהּ֙",
}
# Ketiv-only verses (ketiv word but an empty qere reading — ketiv stays in `he`):
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {
    (38, 16): "את",
    (39, 12): "אם",
    # 51:3 — the pointed יִדְרֹ֤ךְ before it is a separate WLC word and stays in `he`
    (51, 3): "ידרך",
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 18), (2, 2), (2, 6), (4, 6), (5, 4), (5, 5), (7, 4), (7, 34),
    (8, 3), (8, 11), (8, 19), (10, 11), (12, 15), (13, 15), (13, 16),
    (13, 20), (13, 23), (14, 8), (14, 17), (16, 9), (16, 19), (17, 6),
    (18, 18), (19, 9), (20, 14), (20, 15), (20, 16),
    (22, 18), (22, 29), (23, 8), (23, 36), (26, 14), (28, 1), (28, 6),
    (31, 23), (31, 38), (33, 2), (33, 10), (36, 30),
    (44, 28), (46, 3), (46, 16), (46, 18), (46, 27), (48, 17), (49, 25),
    (49, 37), (50, 27), (50, 28), (51, 13),
]
EXPECTED_COMMA_MARKS = 75
# `셀라` appears nowhere in Jeremiah 1..20.
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter slot counts carrying paseq / maqqef (slot chapters 1..52, data).
# 21..40 slot counts = WLC-verse counts minus the 4 merged-slot reductions
# (maqqef: 21:1 · 32:3 ×2 · 33:10 = 4 slots fewer than the 479 WLC verses).
# 41..52 is 1:1 with WLC (same counts).
EXPECTED_PASEQ_BY_CHAPTER = [
    3, 3, 0, 6, 1, 4, 5, 3, 2, 1, 3, 2, 1, 2, 2, 2, 6, 1, 2, 0,
    1, 3, 2, 1, 3, 5, 1, 4, 4, 5, 6, 6, 3, 1, 2, 3, 2, 4, 1, 5,
    4, 2, 0, 6, 1, 2, 1, 2, 5, 3, 5, 4,
]
EXPECTED_MAQQEF_BY_CHAPTER = [
    18, 29, 19, 27, 25, 26, 31, 17, 25, 17, 20, 15, 23, 18, 18, 21, 21, 20, 13, 16,
    12, 28, 38, 10, 36, 24, 21, 16, 29, 19, 33, 35, 23, 20, 19, 31, 19, 28, 18, 16,
    17, 21, 13, 28, 5, 24, 7, 41, 34, 41, 53, 31,
]
EXPECTED_PASEQ_MARKS = 157
EXPECTED_MAQQEF_MARKS = 3471
# Puncta extraordinaria (U+05C4): none in 1..52.
EXPECTED_PUNCTA_VERSES: list[tuple[int, int]] = []
# Small letters (WLC x-small <seg> inside a word): 1 place in 1..52 — WLC 39:13,
# the nun ן inside the word וּנְבֽוּשַׁזְבָּן֙ (whole book: this one).
EXPECTED_SMALL_LETTERS: list[tuple[int, int, str]] = [(39, 13, "ן֙")]
EXPECTED_LARGE_LETTERS: list[tuple[int, int, str]] = []
EXPECTED_SPLIT_WLC_VERSES: list[tuple[int, int]] = []

EXPECTED_OT_ENTRIES_HEAD = [
    {"code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT", "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533, "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT", "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213, "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT", "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859, "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT", "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288, "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT", "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959, "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT", "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658, "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JDG", "slug": "jdg", "name": "사사기", "name_en": "Judges", "testament": "OT", "chapters": 21, "total_chapters": 21, "is_partial": False, "verse_slots": 618, "ko_verses": 618, "he_verses": 618, "path": "data/books/jdg.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "RUT", "slug": "rut", "name": "룻기", "name_en": "Ruth", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 85, "ko_verses": 85, "he_verses": 85, "path": "data/books/rut.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1SA", "slug": "1sa", "name": "사무엘상", "name_en": "1 Samuel", "testament": "OT", "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 809, "ko_verses": 809, "he_verses": 809, "path": "data/books/1sa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2SA", "slug": "2sa", "name": "사무엘하", "name_en": "2 Samuel", "testament": "OT", "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 695, "ko_verses": 695, "he_verses": 695, "path": "data/books/2sa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1KI", "slug": "1ki", "name": "열왕기상", "name_en": "1 Kings", "testament": "OT", "chapters": 22, "total_chapters": 22, "is_partial": False, "verse_slots": 816, "ko_verses": 816, "he_verses": 816, "path": "data/books/1ki.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT", "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719, "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1CH", "slug": "1ch", "name": "역대상", "name_en": "1 Chronicles", "testament": "OT", "chapters": 29, "total_chapters": 29, "is_partial": False, "verse_slots": 942, "ko_verses": 941, "he_verses": 942, "path": "data/books/1ch.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT", "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822, "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT", "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280, "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT", "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406, "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT", "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167, "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOB", "slug": "job", "name": "욥기", "name_en": "Job", "testament": "OT", "chapters": 42, "total_chapters": 42, "is_partial": False, "verse_slots": 1068, "ko_verses": 1068, "he_verses": 1068, "path": "data/books/job.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "PSA", "slug": "psa", "name": "시편", "name_en": "Psalms", "testament": "OT", "chapters": 150, "total_chapters": 150, "is_partial": False, "verse_slots": 2457, "ko_verses": 2457, "he_verses": 2457, "path": "data/books/psa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "PRO", "slug": "pro", "name": "잠언", "name_en": "Proverbs", "testament": "OT", "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 915, "ko_verses": 915, "he_verses": 915, "path": "data/books/pro.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "ECC", "slug": "ecc", "name": "전도서", "name_en": "Ecclesiastes", "testament": "OT", "chapters": 12, "total_chapters": 12, "is_partial": False, "verse_slots": 222, "ko_verses": 222, "he_verses": 222, "path": "data/books/ecc.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "SNG", "slug": "sng", "name": "아가", "name_en": "Song of Songs", "testament": "OT", "chapters": 8, "total_chapters": 8, "is_partial": False, "verse_slots": 118, "ko_verses": 118, "he_verses": 118, "path": "data/books/sng.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]

EXPECTED_ISA_ENTRY = {"code": "ISA", "slug": "isa", "name": "이사야", "name_en": "Isaiah", "testament": "OT", "chapters": 66, "total_chapters": 66, "is_partial": False, "verse_slots": 1289, "ko_verses": 1289, "he_verses": 1289, "path": "data/books/isa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_OT_ENTRIES_HEAD = EXPECTED_OT_ENTRIES_HEAD + [EXPECTED_ISA_ENTRY]

# Expected JER index entry for the loaded batch state (built from loaded_n in main):
# 20 chapters → 494 slots / is_partial true; 40 chapters → 1,007 slots / is_partial true;
# 52 chapters → 1,360 slots / is_partial false.


def expected_jer_entry(loaded_n: int) -> dict:
    slots = sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n])
    return {"code": "JER", "slug": "jer", "name": "예레미야", "name_en": "Jeremiah", "testament": "OT",
            "chapters": loaded_n, "total_chapters": TOTAL_CHAPTERS,
            "is_partial": loaded_n < TOTAL_CHAPTERS,
            "verse_slots": slots, "ko_verses": slots - len(EXPECTED_KO_OMITTED_ALL),
            "he_verses": slots, "path": "data/books/jer.json",
            "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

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


def parse_wlc_verse(v_el):
    """Reading text (+ ketiv/qere pairs, ketiv-only, KJV-marked parts).

    Same rules as build_jer_data.py: qere at the ketiv slot, "/" dropped,
    notes not verse text; a KJV marker after text starts a new part (none in
    Jeremiah 1..20 — all 26 KJV notes sit at the head of their verse).
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    parts: list[str] = []

    def flush_part() -> None:
        s = "".join(out)
        if s:
            parts.append(s)
        out.clear()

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
                continue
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
        elif tag == "note":
            if el.attrib.get("type") == "variant":
                rdg = el.find(f"{WLC_NS}rdg")
                if rdg is not None:
                    qt = "".join(rdg.itertext()).strip().replace("/", "")
                    if not qt:
                        if pending_ketivs:
                            kw = " ".join(pending_ketivs)
                            append_word(out, kw, after_maqqef)
                            after_maqqef = False
                            ketiv_only.append(kw)
                            pending_ketivs = []
                        continue
                    if pending_ketivs:
                        pairs.append((" ".join(pending_ketivs), qt))
                        pending_ketivs = []
                    append_word(out, qt, after_maqqef)
                    after_maqqef = False
            else:
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
    flush_part()
    if pending_ketivs:
        raise SystemExit(f"ketiv without qere ({pending_ketivs}) in {v_el.attrib.get('osisID', '?')}")
    return " ".join(parts), pairs, ketiv_only, parts


def wlc_text_for_slot(ch: int, v: int, wlc_whole: dict) -> str:
    parts = wlc_parts_for(ch, v)
    return " ".join(wlc_whole.get((p[0], p[1]), "") for p in parts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/jer.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Jer.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_puncta = [(c, v) for (c, v) in EXPECTED_PUNCTA_VERSES if c <= loaded_n]
    expected_reversed: list[tuple[int, int]] = []  # none in Jeremiah 1..20
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    jer_entries = [b for b in entries if b.get("code") == "JER" or b.get("slug") == "jer"]
    check("index has exactly one JER entry", len(jer_entries) == 1, str(len(jer_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES_HEAD):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("ISA is the twenty-third entry (after SNG, before JER) and unchanged",
          len(entries) > 22 and entries[22] == EXPECTED_OT_ENTRIES_HEAD[22],
          str(entries[22]) if len(entries) > 22 else None)
    check("JER is the twenty-fourth entry (after ISA, before NT) and equals the expected loaded-batch entry",
          len(entries) > 23 and entries[23] == expected_jer_entry(loaded_n),
          str(entries[23]) if len(entries) > 23 else None)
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
    if jer_entries:
        entry = jer_entries[0]
        check("index JER path", entry.get("path") == "data/books/jer.json")
        check("index JER slug", entry.get("slug") == "jer")
        check("index JER name", entry.get("name") == "예레미야")
        check("index JER name_en", entry.get("name_en") == "Jeremiah")
        check("index JER testament OT", entry.get("testament") == "OT")
        check("index JER chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index JER total_chapters == 52", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index JER is_partial matches loaded chapters (true at 20·40, false at 52)", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index JER editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index JER he_is_translation = false", entry.get("he_is_translation") is False)
        check("index JER verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index JER ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index JER he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check(f"index JER entry equals expected ({loaded_n} chapters loaded, {sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n])} slots, is_partial {loaded_n < TOTAL_CHAPTERS})",
              entry == expected_jer_entry(loaded_n), str(entry))

    check("book code JER", data["book"]["code"] == "JER")
    check("book slug jer", data["book"]["slug"] == "jer")
    check("book name 예레미야", data["book"]["name"] == "예레미야")
    check("book name_en Jeremiah", data["book"].get("name_en") == "Jeremiah")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 52", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (20·40 partial · 52 complete)",
          loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check(f"loaded state matches its batch boundary {BATCH_BOUNDARIES}: loaded {loaded_n}, is_partial (loaded < 52)",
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
        if kind == "NULL" and (path.endswith(".ko") or path.endswith(".he")):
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='JER'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    split_wlc_verses: list[tuple[int, int]] = []
    large_letters: list[tuple[int, int, str]] = []
    small_letters: list[tuple[int, int, str]] = []
    suspended_wlc: list[tuple[int, int]] = []
    wlc_notes_total = 0
    wlc_kjv = 0
    wlc_variant = 0
    wlc_editorial = 0
    wlc_exegesis = 0
    kjv_seen: dict[tuple[int, int], str] = {}
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Jer.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_JER_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Jer"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                if len(parts) > 1 and cn <= loaded_n:
                    split_wlc_verses.append((cn, vn))
                if pairs and cn <= loaded_n:
                    qere_wlc_verses += 1
                    qere_wlc_pairs += len(pairs)
                if cn <= loaded_n:
                    for el in v_el.iter():
                        if el.tag.endswith("seg"):
                            st = el.attrib.get("type") or el.attrib.get("subType")
                            if st in ("x-large", "x-small"):
                                (large_letters if st == "x-large" else small_letters).append((cn, vn, "".join(el.itertext())))
                            if st == "x-suspended":
                                suspended_wlc.append((cn, vn))
                    for n in list(v_el):
                        if n.tag.split("}")[-1] == "note":
                            wlc_notes_total += 1
                            ntyp = n.attrib.get("type")
                            ntext = "".join(n.itertext()).strip()
                            if ntyp == "variant":
                                wlc_variant += 1
                            elif ntyp == "exegesis":
                                wlc_exegesis += 1
                                wlc_editorial += 1
                            elif ntext.startswith("KJV:"):
                                wlc_kjv += 1
                                kjv_seen[(cn, vn)] = ntext
                            else:
                                wlc_editorial += 1

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        expected_vs = slot_verse_numbers(i) if i <= BATCH_CHAPTERS else None
        contiguous = (vs == expected_vs) if expected_vs is not None else (vs == list(range(1, len(vs) + 1)))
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
            notes.append("verse numbers do not match the slot list")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")
        if i <= BATCH_CHAPTERS and he_count != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} Hebrew slots")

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
            if "he_omitted" in x:
                notes.append(f"unexpected he_omitted at {ref}")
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
            # versification: KRV slot (i, v) maps to WLC part(s)
            parts = wlc_parts_for(i, x.get("v"))
            whole_refs = [(p[0], p[1]) for p in parts]
            wlc_used.extend(whole_refs)
            expected_ref_str = None if is_plain_1to1(i, x.get("v"), parts) else wlc_ref_label(parts)
            he_ref = x.get("he_ref")
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                expected_he = wlc_text_for_slot(i, x.get("v"), wlc_src)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(parts)})")
            # ketiv/qere fields (a verse may carry several pairs)
            expected_q = expected_qere.get(ref)
            expected_ko = EXPECTED_KETIV_ONLY.get(ref)
            if expected_q is not None:
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                if isinstance(he, str):
                    for k_i, q_i in expected_q:
                        if q_i not in he or k_i in he.replace(q_i, ""):
                            notes.append(f"he does not carry qere reading at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif expected_ko is not None:
                if x.get("ketiv") != expected_ko or "qere" in x:
                    notes.append(f"ketiv-only fields mismatch at {ref}")
                if expected_ko not in (he or ""):
                    notes.append(f"he does not carry ketiv at {ref}")
            elif ref in EXPECTED_QERE_ONLY:
                q_word = EXPECTED_QERE_ONLY[ref]
                if "ketiv" in x or "qere" in x or "he_note" in x:
                    notes.append(f"unexpected ketiv/qere/he_note fields at qere-only {ref}")
                if q_word not in (he or ""):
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
            elif "he_note" in x and expected_q is None and expected_ko is None:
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
    check(f"total verse slots matches pinned 개역한글 slot counts ({expected_slots} at 1..{loaded_n})",
          total_slots == expected_slots, f"{total_slots} vs {expected_slots}")
    check(f"total KRV rows matches pinned KRV chapter counts ({expected_krv_total} at 1..{loaded_n})",
          total_ko == expected_krv_total, f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check(f"verse-number difference verses (he_ref + he_note) match expected ({len(expected_refs)} slots: 9:1 = WLC 8:23, 9:2..9:26 = WLC 9:1..9:25; 21:1 = WLC 21:1+21:2, 32:3 = WLC 32:3+32:4+32:5, 33:10 = WLC 33:10+33:11)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences in 1..20 only in chapter 9 (8→9 boundary, 26 slots) and in 21..40 only at the three 「상동」 merged slots (21:1 · 32:3 · 33:10)",
          sorted((c, v) for c, v in he_ref_found if c <= 20) == [(9, v) for v in range(1, 27)]
          and sorted((c, v) for c, v in he_ref_found if c >= 21) == [(21, 1), (32, 3), (33, 10)],
          str([r for r in he_ref_found if r[0] not in (9, 21, 32, 33)][:5]))
    check("all other loaded chapters are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (9, 21, 32, 33) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (9, 21, 32, 33)][:5]))
    check("chapter 9 slots are 1..26, he_ref ['8:23', '9:1'..'9:25']",
          [x["v"] for x in data["chapters"][8]["verses"]] == list(range(1, 27))
          and [x.get("he_ref") for x in data["chapters"][8]["verses"]]
          == ["8:23"] + [f"9:{n}" for n in range(1, 26)],
          str([x.get("he_ref") for x in data["chapters"][8]["verses"]]))
    expected_extra = sum(len(wlc_parts_for(c, v)) - 1 for c in range(1, loaded_n + 1) for v in slot_verse_numbers(c))
    check(f"WLC verse count matches the slot mapping ({total_he} he slot texts over {expected_wlc_total} WLC verses = {total_slots} slots + {expected_extra} merged WLC verses)",
          total_he == total_slots and expected_wlc_total == total_slots + expected_extra,
          f"{total_he} vs {total_slots} (WLC {expected_wlc_total}, extra {expected_extra})")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check(f"omitted verses match expected subset for loaded chapters (Jeremiah 1..{loaded_n}: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check(f"no he_omitted anywhere in Jeremiah 1..{loaded_n}", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check(f"every verse has Hebrew letters ({total_slots}, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check(f"every slot ends with sof pasuq ({total_slots}/{total_slots} — no exception in 1..{loaded_n})", sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq exception list is empty and none fell into it", no_sof_expected_found == expected_no_sof == [],
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Jeremiah 1..{loaded_n}", reversed_found == [], str(reversed_found))
    check(f"puncta extraordinaria: none in Jeremiah 1..{loaded_n}", puncta_found == expected_puncta == [], f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    check(f"chapters 1..{loaded_n}: paseq by chapter matches EXPECTED_PASEQ_BY_CHAPTER ({exp_paseq} slots)",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == EXPECTED_PASEQ_BY_CHAPTER[:loaded_n],
          str([sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]]))
    check(f"chapters 1..{loaded_n}: maqqef by chapter matches EXPECTED_MAQQEF_BY_CHAPTER ({exp_maqqef} slots)",
          [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n],
          str([sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]]))
    if wlc_src is not None:
        exp_small = [(c, v, w) for (c, v, w) in EXPECTED_SMALL_LETTERS if c <= loaded_n]
        exp_large = [(c, v, w) for (c, v, w) in EXPECTED_LARGE_LETTERS if c <= loaded_n]
        check(f"chapters 1..{loaded_n}: large letter {len(exp_large)} · small letter {len(exp_small)} (WLC 39:13 x-small nun ן֙ inside וּנְבֽוּשַׁזְבָּן֙)",
              large_letters == exp_large and small_letters == exp_small,
              str(large_letters) + " / " + str(small_letters))
    if wlc_src is not None:
        check(f"WLC x-suspended <seg> (suspended letter inside a word): none in Jeremiah 1..{loaded_n}",
              suspended_wlc == [], str(suspended_wlc))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite JER rows == 1360 (whole book)", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
        expected_krv_keys = {(c, v) for c in range(1, loaded_n + 1) for v in slot_verse_numbers(c)}
        check(f"sqlite has all {expected_krv_total} JER 1..{loaded_n} slot rows (only the 「상동」 numbers 21:2 · 32:4 · 32:5 · 33:11 have no KRV row)",
              len([k for k in krv_src if k[0] <= loaded_n]) == expected_krv_total
              and all(k in krv_src for k in expected_krv_keys)
              and not any(k in krv_src for k in [(21, 2), (32, 4), (32, 5), (33, 11)] if k[0] <= loaded_n),
              str(len([k for k in krv_src if k[0] <= loaded_n])))
    if wlc_src is not None:
        check("WLC text verbatim vs Jer.xml (reading text, qere at the ketiv slot, 9:1 = WLC 8:23, 21:1 · 32:3 · 33:10 merged)", he_mismatch == 0, str(he_mismatch))
        check("Jer.xml WLC verses == 1364 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (p[0], p[1])
            for c in range(1, loaded_n + 1)
            for v in slot_verse_numbers(c)
            for p in wlc_parts_for(c, v)
        ]
        check(f"every WLC verse 1..{loaded_n} is used exactly once ({len(set(wlc_used))} distinct WLC verses over {total_slots} slots; 9:1 = WLC 8:23; 21:1 · 32:3 · 33:10 merged)",
              set(wlc_used) == set(exp_used)
              and len(wlc_used) == len(exp_used)
              and len(set(wlc_used)) == expected_wlc_total
              and sorted(r for r in set(wlc_used) if wlc_used.count(r) > 1) == EXPECTED_SPLIT_WLC_VERSES,
              f"used {len(wlc_used)} (distinct {len(set(wlc_used))}) expected {len(exp_used)} (distinct {expected_wlc_total})")
        check(f"mapped WLC refs cover WLC Jeremiah 1..{loaded_n} source exactly ({expected_wlc_total} verses)",
              sorted(set(wlc_used)) == sorted(k for k in wlc_src if k[0] <= loaded_n),
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        check(f"WLC mid-verse KJV marker split: none in 1..{loaded_n} (all 26 KJV notes are verse-initial, in 1..20)",
              split_wlc_verses == EXPECTED_SPLIT_WLC_VERSES == [], str(split_wlc_verses))
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Jeremiah 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check(f"source WLC chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source KRV chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source WLC verses 1..{loaded_n} all end with sof pasuq ({expected_wlc_total}/{expected_wlc_total})",
                  all(ends_with_sof_pasuq(t) for k, t in wlc_src.items() if k[0] <= loaded_n))
            check("whole Jer.xml: 1364/1364 WLC verses end with sof pasuq",
                  all(ends_with_sof_pasuq(t) for t in wlc_src.values()))
            exp_total, exp_variant, exp_kjv, exp_ed, exp_ex = EXPECTED_WLC_NOTE_STATS[loaded_n]
            check(f"WLC notes 1..{loaded_n}: {exp_total} total = {exp_kjv} KJV markers + {exp_variant} variant + {exp_ed} editorial (exegesis {exp_ex})",
                  (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial, wlc_exegesis)
                  == (exp_total, exp_kjv, exp_variant, exp_ed, exp_ex),
                  f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial} (exegesis {wlc_exegesis})")
            check("WLC KJV note map: WLC 8:23 KJV:Jer.9.1 + WLC 9:1..9:25 KJV:Jer.9.2..9:26 (26 notes, none in 21..52)",
                  kjv_seen == EXPECTED_KJV_NOTES,
                  str(sorted(kjv_seen.items())[:5]))
            exp_qere_n = sum(1 for k in EXPECTED_QERE if k[0] <= loaded_n)
            exp_qere_pairs = sum(len(v) for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n)
            check(f"WLC ketiv/qere in 1..{loaded_n}: {exp_qere_n} verses / {exp_qere_pairs} pairs",
                  (qere_wlc_verses, qere_wlc_pairs) == (exp_qere_n, exp_qere_pairs),
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_jer = json.dumps(data, ensure_ascii=False)
    check("jer.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_jer and '"badge":"번역본"' not in raw_jer)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_JER_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == EXPECTED_KRV_SOURCE_SHA256)
    check("jer.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 5), (1, 18), (2, 15), (3, 19), (4, 6), (4, 19), (6, 25),
        (8, 1), (8, 22), (9, 1), (9, 2), (9, 7), (9, 8), (9, 26), (10, 11),
        (13, 15), (13, 16), (14, 14), (17, 6), (17, 24), (18, 3), (19, 15),
        (20, 14), (20, 15), (20, 16), (20, 18),
    ]
    for ref in spot:
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko']}")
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
    period_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and "." in x["ko"]
    )
    sela_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and "셀라" in x["ko"]
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    expected_sela = [(c, v) for (c, v) in EXPECTED_SELA_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Jeremiah chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Jeremiah chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check(f"comma verses match expected ({len(expected_commas)} verses in 1..{loaded_n}: 27 in 1..20 + 12 in 21..40 + 11 in 41..52)", comma_found == expected_commas, f"{comma_found} vs {expected_commas}")
    check(f"comma count total == {EXPECTED_COMMA_MARKS} (43 in 1..20 + 19 in 21..40 + 13 in 41..52)", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma counts per verse match (1..20: 1:18 2 · 2:6 2 · 4:6 3 · 7:4 2 · 7:34 3 · 13:15 3 · 13:16 2 · 16:19 2 · 17:6 2 · 18:18 2 · 20:14 2 · 20:16 3; 21..40: 22:29 3 · 31:23 2 · 33:2 2 · 33:10 4; 41..52: 48:17 3 · the rest 1)",
          vmap.get((1, 18), {}).get("ko", "").count(",") == 2
          and vmap.get((2, 6), {}).get("ko", "").count(",") == 2
          and vmap.get((4, 6), {}).get("ko", "").count(",") == 3
          and vmap.get((7, 4), {}).get("ko", "").count(",") == 2
          and vmap.get((7, 34), {}).get("ko", "").count(",") == 3
          and vmap.get((13, 15), {}).get("ko", "").count(",") == 3
          and vmap.get((13, 16), {}).get("ko", "").count(",") == 2
          and vmap.get((16, 19), {}).get("ko", "").count(",") == 2
          and vmap.get((17, 6), {}).get("ko", "").count(",") == 2
          and vmap.get((18, 18), {}).get("ko", "").count(",") == 2
          and vmap.get((20, 14), {}).get("ko", "").count(",") == 2
          and vmap.get((20, 16), {}).get("ko", "").count(",") == 3
          and vmap.get((22, 18), {}).get("ko", "").count(",") == 1
          and vmap.get((22, 29), {}).get("ko", "").count(",") == 3
          and vmap.get((31, 23), {}).get("ko", "").count(",") == 2
          and vmap.get((33, 2), {}).get("ko", "").count(",") == 2
          and vmap.get((33, 10), {}).get("ko", "").count(",") == 4
          and vmap.get((36, 30), {}).get("ko", "").count(",") == 1
          and vmap.get((44, 28), {}).get("ko", "").count(",") == 1
          and vmap.get((48, 17), {}).get("ko", "").count(",") == 3
          and vmap.get((49, 37), {}).get("ko", "").count(",") == 1
          and vmap.get((51, 13), {}).get("ko", "").count(",") == 1
          and sum(1 for x in vmap.values() if x.get("ko", "").count(",") > 1) == 17,
          str({r: x.get("ko", "").count(",") for r, x in vmap.items() if "," in x.get("ko", "")}))
    check("ellipsis verses in loaded Jeremiah chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Jeremiah chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Jeremiah chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check(f"셀라 appears nowhere in Jeremiah 1..{loaded_n}", sela_found == expected_sela, f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (베냐민 땅 아나돗의 제사장 중 힐기야의 아들 예레미야의 말이라)",
          vmap.get((1, 1), {}).get("ko") == "베냐민 땅 아나돗의 제사장 중 힐기야의 아들 예레미야의 말이라",
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (דִּבְרֵ֥י יִרְמְיָ֖הוּ בֶּן־חִלְקִיָּ֑הוּ … בְּאֶ֖רֶץ בִּנְיָמִֽן׃)",
          vmap.get((1, 1), {}).get("he") == "דִּבְרֵ֥י יִרְמְיָ֖הוּ בֶּן־חִלְקִיָּ֑הוּ מִן־הַכֹּֽהֲנִים֙ אֲשֶׁ֣ר בַּעֲנָת֔וֹת בְּאֶ֖רֶץ בִּנְיָמִֽן׃",
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 19 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 19 and data["chapters"][0]["ko_count"] == 19
          and data["chapters"][0]["he_count"] == 19
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses")}))
    check("1:5 ketiv/qere אצורך → אֶצָּרְךָ֤ (he carries qere, ketiv/qere/he_note fields)",
          vmap.get((1, 5), {}).get("ketiv") == "אצורך" and vmap.get((1, 5), {}).get("qere") == "אֶצָּרְךָ֤"
          and "אֶצָּרְךָ֤" in vmap.get((1, 5), {}).get("he", "")
          and "אצורך" not in vmap.get((1, 5), {}).get("he", "").replace("אֶצָּרְךָ֤", ""),
          str(vmap.get((1, 5), {}))[:240])
    x822 = vmap.get((8, 22), {})
    check("8:22 is the last verse of chapter 8 (22 slots) and 1:1 with WLC 8:22 (no he_ref; 길르앗에는 유향이 있지 아니한가)",
          len(data["chapters"][7]["verses"]) == 22
          and "he_ref" not in x822
          and x822.get("ko") == "길르앗에는 유향이 있지 아니한가 그곳에는 의사가 있지 아니한가 딸 내 백성이 치료를 받지 못함은 어찜인고"
          and x822.get("he", "").startswith("הַצֳרִי֙ אֵ֣ין בְּגִלְעָ֔ד")
          and x822.get("he", "").endswith(SOF_PASUQ),
          str(x822)[:260])
    x91 = vmap.get((9, 1), {})
    check("9:1 = WLC 8:23 (he_ref '8:23', KJV:Jer.9.1) — he is WLC 8:23 מִֽי־יִתֵּ֤ן רֹאשִׁי֙ מַ֔יִם … בַת־עַמִּֽי׃",
          x91.get("he_ref") == "8:23"
          and x91.get("he") == "מִֽי־יִתֵּ֤ן רֹאשִׁי֙ מַ֔יִם וְעֵינִ֖י מְק֣וֹר דִּמְעָ֑ה וְאֶבְכֶּה֙ יוֹמָ֣ם וָלַ֔יְלָה אֵ֖ת חַֽלְלֵ֥י בַת־עַמִּֽי׃"
          and "절 번호 차이: 개역한글 9:1 = 히브리어 WLC 8:23" in x91.get("he_note", "")
          and x91.get("ko") == "어찌하면 내 머리는 물이 되고 내 눈은 눈물 근원이 될꼬 그렇게 되면 살륙 당한 딸 내 백성을 위하여 주야로 곡읍하리로다",
          str(x91)[:300])
    check("chapter 9: 26 slots — 9:1 = WLC 8:23, then 9:2..9:26 = WLC 9:1..9:25 (all 26 he_ref)",
          len(data["chapters"][8]["verses"]) == 26
          and [x.get("he_ref") for x in data["chapters"][8]["verses"]]
          == ["8:23"] + [f"9:{n}" for n in range(1, 26)],
          str([x.get("he_ref") for x in data["chapters"][8]["verses"]]))
    x92 = vmap.get((9, 2), {})
    check("9:2 = WLC 9:1 (he_ref '9:1', he starts מִֽי־יִתְּנֵ֣נִי בַמִּדְבָּ֗ר)",
          x92.get("he_ref") == "9:1"
          and x92.get("he", "").startswith("מִֽי־יִתְּנֵ֣נִי בַמִּדְבָּ֗ר")
          and "절 번호 차이: 개역한글 9:2 = 히브리어 WLC 9:1" in x92.get("he_note", ""),
          str(x92)[:240])
    x926 = vmap.get((9, 26), {})
    check("9:26 = WLC 9:25 (he_ref '9:25', closes the 8→9 shift; next chapter 10:1 is 1:1 again)",
          x926.get("he_ref") == "9:25"
          and x926.get("he", "").startswith("עַל־מִצְרַ֣יִם וְעַל־יְהוּדָ֗ה")
          and x926.get("he", "").endswith(SOF_PASUQ)
          and "he_ref" not in vmap.get((10, 1), {})
          and "절 번호 차이: 개역한글 9:26 = 히브리어 WLC 9:25" in x926.get("he_note", ""),
          str(x926)[:260])
    x98 = vmap.get((9, 8), {})
    check("9:8 = WLC 9:7 with ketiv/qere שוחט → שָׁח֛וּט (the only verse carrying both he_ref and ketiv/qere)",
          x98.get("he_ref") == "9:7"
          and x98.get("ketiv") == "שוחט" and x98.get("qere") == "שָׁח֛וּט"
          and "שָׁח֛וּט" in x98.get("he", "") and "שוחט" not in x98.get("he", "").replace("שָׁח֛וּט", "")
          and "케티브" in x98.get("he_note", "") and "WLC 9:7" in x98.get("he_note", ""),
          str(x98)[:260])
    x81 = vmap.get((8, 1), {})
    check("8:1 ketiv/qere ויציאו → יוֹצִ֣יאוּ (he begins בָּעֵ֣ת הַהִ֣יא … יוֹצִ֣יאוּ)",
          x81.get("ketiv") == "ויציאו" and x81.get("qere") == "יוֹצִ֣יאוּ"
          and x81.get("he", "").startswith("בָּעֵ֣ת הַהִ֣יא נְאֻם־יְהוָ֡ה יוֹצִ֣יאוּ")
          and "he_ref" not in x81,
          str(x81)[:240])
    check("1:18 keeps both commas (견고한 성읍, 쇠기둥, 놋성벽이 되게 하였은즉)",
          vmap.get((1, 18), {}).get("ko", "").count(",") == 2
          and "견고한 성읍, 쇠기둥, 놋성벽이 되게" in vmap.get((1, 18), {}).get("ko", ""),
          str(vmap.get((1, 18), {}).get("ko")))
    check("4:6 keeps all three commas (기호를 세우라, 도피하라, 지체하지 말라,)",
          vmap.get((4, 6), {}).get("ko", "").count(",") == 3
          and vmap.get((4, 6), {}).get("ko", "").startswith("시온을 향하여 기호를 세우라, 도피하라, 지체하지 말라,"),
          str(vmap.get((4, 6), {}).get("ko")))
    check("13:15 keeps all three commas (들을찌어다, 귀를 기울일찌어다, 교만하지 말찌어다,)",
          vmap.get((13, 15), {}).get("ko", "").count(",") == 3
          and vmap.get((13, 15), {}).get("ko") == "너희는 들을찌어다, 귀를 기울일찌어다, 교만하지 말찌어다, 여호와께서 이같이 말씀하시느니라",
          str(vmap.get((13, 15), {}).get("ko")))
    check("20:14–16 keep their trailing commas (20:14 2 · 20:15 1 · 20:16 3)",
          vmap.get((20, 14), {}).get("ko") == "내 생일이 저주를 받았더면, 나의 어미가 나를 생산하던 날이 복이 없었더면,"
          and vmap.get((20, 15), {}).get("ko", "").endswith("저주를 받았더면,")
          and vmap.get((20, 16), {}).get("ko", "").count(",") == 3,
          str(vmap.get((20, 14), {}).get("ko")))
    check("17:6 keeps both commas (광야 간조한 곳, 건건한 땅,)",
          vmap.get((17, 6), {}).get("ko", "").count(",") == 2
          and "광야 간조한 곳, 건건한 땅, 사람이 거하지 않는 땅" in vmap.get((17, 6), {}).get("ko", ""),
          str(vmap.get((17, 6), {}).get("ko")))
    x2018 = vmap.get((20, 18), {})
    check("20:18 is the last verse of batch 1 (chapter 20 has 18 verses, 1:1 with WLC 20:18; 어찌하여 내가 태에서 나와서 고생과 슬픔을 보며)",
          len(data["chapters"][19]["verses"]) == 18
          and "he_ref" not in x2018
          and x2018.get("ko") == "어찌하여 내가 태에서 나와서 고생과 슬픔을 보며 나의 날을 수욕으로 보내는고"
          and x2018.get("he") == "לָ֤מָּה זֶּה֙ מֵרֶ֣חֶם יָצָ֔אתִי לִרְא֥וֹת עָמָ֖ל וְיָג֑וֹן וַיִּכְל֥וּ בְּבֹ֖שֶׁת יָמָֽי׃"
          and x2018.get("he", "").endswith(SOF_PASUQ),
          str(x2018)[:260])
    x211 = vmap.get((21, 1), {})
    check("21:1 = WLC 21:1+21:2 merged (「상동」 21:2; he_ref '21:1+21:2', two sof pasuq, 절 번호 차이 note; begins הַדָּבָר אֲשֶׁר־הָיָה and ends מֵעָלֵינוּ׃)",
          x211.get("he_ref") == "21:1+21:2"
          and "절 번호 차이: 개역한글 21:1 = 히브리어 WLC 21:1+21:2" in x211.get("he_note", "")
          and x211.get("he", "").startswith("הַדָּבָ֛ר אֲשֶׁר־הָיָ֥ה אֶֽל־יִרְמְיָ֖הוּ")
          and x211.get("he", "").endswith("מֵ/עָלֵֽינוּ׃".replace("/", ""))
          and x211.get("he", "").count(SOF_PASUQ) == 2
          and x211.get("ko", "").startswith("시드기야왕이 말기야의 아들 바스훌과")
          and (21, 2) not in vmap and (21, 3) in vmap,
          str(x211)[:300])
    x213 = vmap.get((21, 3), {})
    check("21:3 is 1:1 with WLC 21:3 again (the skipped 21:2 is not a slot; 21..40 have 13 slots in chapter 21)",
          "he_ref" not in x213 and len(data["chapters"][20]["verses"]) == 13
          and [x["v"] for x in data["chapters"][20]["verses"]] == [1] + list(range(3, 15))
          and x213.get("ko", "").startswith("예레미야가 그들에게 대답하되"),
          str(x213)[:200])
    x323 = vmap.get((32, 3), {})
    check("32:3 = WLC 32:3+32:4+32:5 merged (「상동」 32:4·32:5; he_ref '32:3+32:4+32:5', three sof pasuq) with ketiv/qere עינו → עֵינָ֥יו (WLC 32:4) and both notes",
          x323.get("he_ref") == "32:3+32:4+32:5"
          and x323.get("ketiv") == "עינו" and x323.get("qere") == "עֵינָ֥יו"
          and "עֵינָ֥יו" in x323.get("he", "") and "עינו" not in x323.get("he", "").replace("עֵינָ֥יו", "")
          and x323.get("he", "").count(SOF_PASUQ) == 3
          and "절 번호 차이: 개역한글 32:3 = 히브리어 WLC 32:3+32:4+32:5" in x323.get("he_note", "")
          and "케티브" in x323.get("he_note", "")
          and (32, 4) not in vmap and (32, 5) not in vmap
          and len(data["chapters"][31]["verses"]) == 42
          and [x["v"] for x in data["chapters"][31]["verses"]] == [1, 2, 3] + list(range(6, 45)),
          str(x323)[:300])
    x326 = vmap.get((32, 6), {})
    check("32:6 is 1:1 with WLC 32:6 again (예레미야가 가로되 여호와의 말씀이 내게 임하였느니라 이르시기를)",
          "he_ref" not in x326 and x326.get("ko") == "예레미야가 가로되 여호와의 말씀이 내게 임하였느니라 이르시기를",
          str(x326)[:200])
    x3310 = vmap.get((33, 10), {})
    check("33:10 = WLC 33:10+33:11 merged (「상동」 33:11; he_ref '33:10+33:11', two sof pasuq, 4 commas kept) — slots 1..10, 12..26 (25)",
          x3310.get("he_ref") == "33:10+33:11"
          and "절 번호 차이: 개역한글 33:10 = 히브리어 WLC 33:10+33:11" in x3310.get("he_note", "")
          and x3310.get("he", "").count(SOF_PASUQ) == 2
          and x3310.get("ko", "").count(",") == 4
          and (33, 11) not in vmap and (33, 12) in vmap
          and [x["v"] for x in data["chapters"][32]["verses"]] == list(range(1, 11)) + list(range(12, 27))
          and len(data["chapters"][32]["verses"]) == 25,
          str(x3310)[:300])
    x3913 = vmap.get((39, 13), {})
    check("39:13 carries the book's only small letter (WLC x-small <seg>): וּנְבֽוּשַׁזְבָּן֙ kept as one word, no he_ref",
          "וּנְבֽוּשַׁזְבָּן֙" in x3913.get("he", "")
          and "he_ref" not in x3913
          and x3913.get("he", "").count(SOF_PASUQ) == 1,
          str(x3913.get("he", ""))[:200])
    check("31:38 qere-only (qere בָּאִ֖ים inserted in the reading text — no ketiv word in L): he carries it and no ketiv/qere/he_note fields",
          "בָּאִ֖ים" in vmap.get((31, 38), {}).get("he", "")
          and "ketiv" not in vmap.get((31, 38), {}) and "qere" not in vmap.get((31, 38), {})
          and "he_note" not in vmap.get((31, 38), {}),
          str(vmap.get((31, 38), {}))[:260])
    x3816 = vmap.get((38, 16), {})
    check("38:16 ketiv-only (ketiv את with empty qere reading stays in he, ketiv field + he_note, no qere field)",
          x3816.get("ketiv") == "את" and "qere" not in x3816
          and " חַי־יְהוָ֞ה את אֲשֶׁר֩ " in x3816.get("he", "")
          and "읽는 말(케레) 표기 없음" in x3816.get("he_note", ""),
          str(x3816)[:260])
    x3912 = vmap.get((39, 12), {})
    check("39:12 ketiv-only (ketiv אם with empty qere reading stays in he, ketiv field + he_note, no qere field)",
          x3912.get("ketiv") == "אם" and "qere" not in x3912
          and " כִּ֗י אם כַּֽאֲשֶׁר֙ " in x3912.get("he", "")
          and "읽는 말(케레) 표기 없음" in x3912.get("he_note", ""),
          str(x3912)[:260])
    x403 = vmap.get((40, 3), {})
    check("40:3 ketiv/qere דבר → הַדָּבָ֥ר and 40:16 ketiv/qere תעש → תַּעֲשֵׂ֖ה close batch 2",
          x403.get("ketiv") == "דבר" and x403.get("qere") == "הַדָּבָ֥ר"
          and vmap.get((40, 16), {}).get("ketiv") == "תעש" and vmap.get((40, 16), {}).get("qere") == "תַּעֲשֵׂ֖ה",
          str(x403)[:200])
    x4016 = vmap.get((40, 16), {})
    check("40:16 is the last verse of batch 2 (chapter 40 has 16 verses, 1:1 with WLC 40:16)",
          len(data["chapters"][39]["verses"]) == 16 and "he_ref" not in x4016
          and x4016.get("v") == 16 and x4016.get("he", "").endswith(SOF_PASUQ)
          and x4016.get("ko", "").startswith("그러나 아히감의 아들 그다랴가"),
          str(x4016)[:260])
    x411 = vmap.get((41, 1), {})
    check("batch 3 opens at 41:1 (chapter 41 has 18 verses, 1:1 with WLC 41:1, no he_ref)",
          len(data["chapters"][40]["verses"]) == 18 and "he_ref" not in x411
          and x411.get("v") == 1 and x411.get("he", "").endswith(SOF_PASUQ)
          and not x411.get("ko", "").startswith("그의 쓸 것은"),
          str(x411)[:200])
    x4117 = vmap.get((41, 17), {})
    check("41:17 ketiv/qere כמוהם → כִּמְהָ֔ם (he carries the qere reading, ketiv/qere/he_note fields)",
          x4117.get("ketiv") == "כמוהם" and x4117.get("qere") == "כִּמְהָ֔ם"
          and "כִּמְהָ֔ם" in x4117.get("he", "")
          and "כמוהם" not in x4117.get("he", "").replace("כִּמְהָ֔ם", "")
          and "케티브" in x4117.get("he_note", "") and "he_ref" not in x4117,
          str(x4117)[:240])
    x4220 = vmap.get((42, 20), {})
    check("42:20 ketiv/qere התעתים → הִתְעֵיתֶם֮ (he begins כִּ֣י הִתְעֵיתֶם֮)",
          x4220.get("ketiv") == "התעתים" and x4220.get("qere") == "הִתְעֵיתֶם֮"
          and x4220.get("he", "").startswith("כִּ֣י הִתְעֵיתֶם֮"),
          str(x4220)[:200])
    x487 = vmap.get((48, 7), {})
    check("48:7 ketiv/qere two pairs כמיש → כְמוֹשׁ֙ and יחד → יַחְדָּֽיו",
          x487.get("ketiv") == "כמיש יחד" and x487.get("qere") == "כְמוֹשׁ֙ יַחְדָּֽיו"
          and "כְמוֹשׁ֙" in x487.get("he", "") and "יַחְדָּֽיו" in x487.get("he", ""),
          str(x487)[:240])
    x4844 = vmap.get((48, 44), {})
    check("48:44 ketiv/qere הניס → הַנָּ֞ס (he begins הַנָּ֞ס מִפְּנֵ֤י הַפַּ֨חַד֙)",
          x4844.get("ketiv") == "הניס" and x4844.get("qere") == "הַנָּ֞ס"
          and x4844.get("he", "").startswith("הַנָּ֞ס מִפְּנֵ֤י הַפַּ֨חַד֙")
          and "הניס" not in x4844.get("he", "").replace("הַנָּ֞ס", ""),
          str(x4844)[:200])
    check("48:17 keeps all three commas (그의 사면에 있는 모든 자여, 그 이름을 아는 모든 자여, … 강한 막대기, 아름다운 지팡이)",
          vmap.get((48, 17), {}).get("ko", "").count(",") == 3
          and vmap.get((48, 17), {}).get("ko", "").startswith("그의 사면에 있는 모든 자여, 그 이름을 아는 모든 자여,")
          and "강한 막대기, 아름다운 지팡이" in vmap.get((48, 17), {}).get("ko", ""),
          str(vmap.get((48, 17), {}).get("ko")))
    x5011 = vmap.get((50, 11), {})
    check("50:11 ketiv/qere four pairs תשמחי·תעלזי·תפושי·ותצהלי → תִשְׂמְחוּ֙·תַֽעֲלְז֔וּ·תָפ֨וּשׁוּ֙·וְתִצְהֲל֖וּ",
          x5011.get("ketiv") == "תשמחי תעלזי תפושי ותצהלי"
          and x5011.get("qere") == "תִשְׂמְחוּ֙ תַֽעֲלְז֔וּ תָפ֨וּשׁוּ֙ וְתִצְהֲל֖וּ"
          and x5011.get("he", "").startswith("כִּ֤י תִשְׂמְחוּ֙ כִּ֣י תַֽעֲלְז֔וּ"),
          str(x5011)[:240])
    x5029 = vmap.get((50, 29), {})
    check("50:29 qere-only (note n=\"a\"): qere לָהּ֙ sits after the maqqef of יְהִי־ (אַל־יְהִי־לָהּ֙ פְּלֵטָ֔ה), no ketiv/qere/he_note fields",
          "אַל־יְהִי־לָהּ֙ פְּלֵטָ֔ה" in x5029.get("he", "")
          and "ketiv" not in x5029 and "qere" not in x5029 and "he_note" not in x5029,
          str(x5029)[:260])
    x513 = vmap.get((51, 3), {})
    check("51:3 ketiv-only (empty qere reading): ketiv ידרך stays in he after the pointed יִדְרֹ֤ךְ, ketiv field + he_note, no qere field",
          x513.get("ketiv") == "ידרך" and "qere" not in x513
          and " ידרך הַדֹּרֵךְ֙" in x513.get("he", "")
          and x513.get("he", "").startswith("אֶֽל־")
          and "읽는 말(케레) 표기 없음" in x513.get("he_note", ""),
          str(x513)[:260])
    x5134 = vmap.get((51, 34), {})
    check("51:34 ketiv/qere five pairs אכלנו·הממנו·הציגנו·בלענו·הדיחנו → אֲכָלַ֣נִי·הֲמָמַ֗נִי·הִצִּיגַ֨נִי֙·בְּלָעַ֨נִי֙·הֱדִיחָֽנִי",
          x5134.get("ketiv") == "אכלנו הממנו הציגנו בלענו הדיחנו"
          and x5134.get("qere") == "אֲכָלַ֣נִי הֲמָמַ֗נִי הִצִּיגַ֨נִי֙ בְּלָעַ֨נִי֙ הֱדִיחָֽנִי"
          and x5134.get("he", "").startswith("אֲכָלַ֣נִי הֲמָמַ֗נִי")
          and x5134.get("he", "").endswith("הֱדִיחָֽנִי׃"),
          str(x5134)[:240])
    x521 = vmap.get((52, 1), {})
    x5231 = vmap.get((52, 31), {})
    check("52:1 ketiv/qere חמיטל → חֲמוּטַ֥ל and 52:31 ketiv/qere הכליא → הַכְּלֽוּא",
          x521.get("ketiv") == "חמיטל" and x521.get("qere") == "חֲמוּטַ֥ל"
          and x5231.get("ketiv") == "הכליא" and x5231.get("qere") == "הַכְּלֽוּא"
          and "חֲמוּטַ֥ל" in x521.get("he", "") and "הַכְּלֽוּא" in x5231.get("he", ""),
          str(x521)[:200])
    x5234 = vmap.get((52, 34), {})
    check("52:34 is the last verse of Jeremiah (chapter 52 has 34 verses, 1:1 with WLC 52:34, no he_ref; his allowance was a continual allowance)",
          len(data["chapters"][51]["verses"]) == 34 and "he_ref" not in x5234
          and x5234.get("v") == 34 and x5234.get("he", "").endswith("כֹּ֖ל יְמֵ֥י חַיָּֽיו׃")
          and x5234.get("ko") == "그의 쓸 것은 날마다 바벨론 왕에게서 받는 정수가 있어서 죽는 날까지 곧 종신토록 끊이지 아니하였더라",
          str(x5234)[:260])
    check(f"chapters 1..{loaded_n}: {loaded_n} chapter slot counts match ({expected_slots} slots; KRV {expected_krv_total}; WLC {expected_wlc_total})",
          [c["verse_count"] for c in data["chapters"]] == EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n]
          and [c["ko_count"] for c in data["chapters"]] == EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n]
          and [c["he_count"] for c in data["chapters"]] == EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n]
          and sum(c["verse_count"] for c in data["chapters"]) == expected_slots
          and sum(c["ko_count"] for c in data["chapters"]) == expected_slots
          and all(c["omitted_ko_verses"] == [] for c in data["chapters"]),
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check(f"chapters 1..{loaded_n}: he_count equals the slot counts ({sum(c['he_count'] for c in data['chapters'])} he slots over {expected_wlc_total} WLC verses)",
          sum(c["he_count"] for c in data["chapters"]) == expected_slots,
          f"total {total_he}")
    expected_he_ref_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check(f"he_ref verses in Jeremiah 1..{loaded_n} = {len(expected_he_ref_refs)} slots: 9:1 → '8:23', 9:2..9:26 → '9:1'..'9:25', 21:1 → '21:1+21:2', 32:3 → '32:3+32:4+32:5', 33:10 → '33:10+33:11'",
          [(c["chapter"], x["v"]) for c in data["chapters"] for x in c["verses"] if "he_ref" in x]
          == expected_he_ref_refs
          and vmap[(9, 1)]["he_ref"] == "8:23"
          and [vmap[(9, v)]["he_ref"] for v in range(2, 27)] == [f"9:{n}" for n in range(1, 26)]
          and (loaded_n < 40 or (vmap[(21, 1)]["he_ref"] == "21:1+21:2"
                                 and vmap[(32, 3)]["he_ref"] == "32:3+32:4+32:5"
                                 and vmap[(33, 10)]["he_ref"] == "33:10+33:11")),
          str([(c["chapter"], x["v"]) for c in data["chapters"] for x in c["verses"] if "he_ref" in x]))
    exp_qere_loaded = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}
    multi_qere = {r: len(v) for r, v in exp_qere_loaded.items() if len(v) > 1}
    check(f"ketiv/qere verses in Jeremiah 1..{loaded_n} = {len(exp_qere_loaded)} verses / {sum(len(v) for v in exp_qere_loaded.values())} pairs (53/58 in 1..20 + 34/35 in 21..40 + 32/43 in 41..52; multi-pair verses {len(multi_qere)}: {sorted(multi_qere.items())})",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x) == sorted(exp_qere_loaded.keys())
          and multi_qere == ({(3, 19): 2, (4, 19): 2, (6, 25): 2, (13, 20): 2, (14, 14): 2}
                             if loaded_n < 40 else
                             ({(3, 19): 2, (4, 19): 2, (6, 25): 2, (13, 20): 2, (14, 14): 2, (22, 23): 2}
                              if loaded_n < 52 else
                              {(3, 19): 2, (4, 19): 2, (6, 25): 2, (13, 20): 2, (14, 14): 2, (22, 23): 2,
                               (48, 7): 2, (48, 20): 2, (49, 39): 2, (50, 6): 2, (50, 11): 4, (51, 34): 5})),
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x))[:200])
    exp_qere_pairs = sum(len(v) for v in exp_qere_loaded.values())
    check(f"ketiv/qere pair total in data == {exp_qere_pairs} (qere words {exp_qere_pairs + 1} — 6:29 carries two for one pair; ketiv words {exp_qere_pairs + 1} — 29:23 carries two for one pair)",
          sum(len(vmap[r]["qere"].split(" ")) for r in exp_qere_loaded) == exp_qere_pairs + 1
          and sum(len(vmap[r]["ketiv"].split(" ")) for r in exp_qere_loaded) == exp_qere_pairs + 1,
          str(sum(len(vmap[r]["qere"].split(" ")) for r in exp_qere_loaded)))
    exp_qere_only = {k: v for k, v in EXPECTED_QERE_ONLY.items() if k[0] <= loaded_n}
    check(f"qere-only verses in Jeremiah 1..{loaded_n}: {len(exp_qere_only)} (31:38 בָּאִ֖ים · 50:29 לָהּ֙; none in 1..20 or 21..40 except 31:38) — he carries the qere reading, no ketiv/qere/he_note fields",
          all(q in vmap.get(ref, {}).get("he", "") and "ketiv" not in vmap.get(ref, {})
              and "qere" not in vmap.get(ref, {}) and "he_note" not in vmap.get(ref, {})
              for ref, q in exp_qere_only.items())
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    exp_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= loaded_n}
    check(f"ketiv-only verses in Jeremiah 1..{loaded_n}: {len(exp_ketiv_only)} (38:16 את · 39:12 אם · 51:3 ידרך; none in 1..20) — ketiv stays in he, no qere field",
          {ref: x.get("ketiv") for ref, x in vmap.items() if "ketiv" in x and "qere" not in x} == exp_ketiv_only
          and all(v in vmap[ref].get("he", "") and "qere" not in vmap[ref]
                  and "케티브" in vmap[ref].get("he_note", "") for ref, v in exp_ketiv_only.items()),
          str({ref: x.get("ketiv") for ref, x in vmap.items() if "ketiv" in x and "qere" not in x}))
    exp_he_note = (set(k for k in EXPECTED_QERE if k[0] <= loaded_n)
                   | set(k for k in EXPECTED_HE_REF if k[0] <= loaded_n)
                   | set(k for k in EXPECTED_KETIV_ONLY if k[0] <= loaded_n))
    exp_overlap = sorted(set(k for k in EXPECTED_HE_REF if k[0] <= loaded_n) & set(k for k in EXPECTED_QERE if k[0] <= loaded_n))
    check(f"he_note present only at he_ref ∪ ketiv/qere ∪ ketiv-only, {len(exp_overlap)} overlapping {exp_overlap} = {len(exp_he_note)} verses, none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x) == sorted(exp_he_note)
          and len([ref for ref, x in vmap.items() if "he_note" in x]) == len(exp_he_note)
          and [ref for ref, x in vmap.items() if "he_ref" in x and "qere" in x] == exp_overlap,
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ exp_he_note)[:5]))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check(f"he_ref verses in Jeremiah 1..{loaded_n} = {len(he_ref_in_data)} slots",
          he_ref_in_data == expected_he_ref_refs,
          f"{len(he_ref_in_data)}")
    check(f"no ko_omitted slot in 1..{loaded_n}; 「상동」 skipped numbers (21:2 · 32:4 · 32:5 · 33:11) are not slots — slot numbers follow the printed KRV numbers",
          all(not x.get("ko_omitted") for ch in data["chapters"] for x in ch["verses"])
          and all((c, v) not in vmap for c, v in [(21, 2), (32, 4), (32, 5), (33, 11)] if c <= loaded_n)
          and all([x["v"] for x in data["chapters"][c - 1]["verses"]] == slot_verse_numbers(c) for c in range(1, loaded_n + 1)),
          str([x["v"] for x in data["chapters"][8]["verses"]])[:80])
    check(f"book state: {loaded_n}/52 chapters, is_partial {loaded_n < TOTAL_CHAPTERS} (complete at 52), total_chapters 52 in data and index",
          loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS)
          and data["book"]["chapters"] == loaded_n and data["book"]["total_chapters"] == 52
          and jer_entries and jer_entries[0].get("is_partial") is (loaded_n < TOTAL_CHAPTERS)
          and jer_entries[0].get("chapters") == loaded_n
          and jer_entries[0].get("total_chapters") == 52,
          f"{loaded_n} / {data['book']}")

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
