#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Isaiah sequential data (data/books/isa.json).

Loaded state: chapters 1..66 — COMPLETE Isaiah (is_partial false, total_chapters
66 — 1,289 slots, 1,289 KRV rows, 1,291 WLC verses mapped onto the 1,289 slots;
batch 1 = 1..20 at 380 slots / 381 WLC verses, batch 2 = 21..40 adds 415 slots /
416 WLC verses, batch 3 = 41..66 adds 494 slots / 494 WLC verses and completes
the book). This file audits the loaded 1..N state (currently N = 66, complete).

Versification:
  * chapters 1..6, 8 (8:1..22), 10..29, 31..47, 49..62 and 65..66 are 1:1 with WLC.
  * chapter 7 — 개역한글 prints 7:9 as 「상동」 (no sqlite row; slots 1..8,
    10..25 = 24) and KRV 7:8 carries KJV 7:8+7:9 = WLC 7:8+7:9 →
    slot 7:8 = WLC 7:8+7:9 (he_ref "7:8+7:9", 2 sof pasuq).
  * chapter 8→9 boundary — 개역한글 9:1 = WLC 8:23 (WLC carries KJV:Isa.9.1),
    개역한글 9:2..21 = WLC 9:1..9:20 (WLC 9:1..9:20 carry KJV:Isa.9.2..21).
  * chapter 30 (batch 2) — 개역한글 prints 30:2 as 「상동」 (no sqlite row;
    slots 1, 3..33 = 32; KLCCL prints 30:2 as "[1절과 같음]") and KRV 30:1
    carries KJV 30:1+30:2 = WLC 30:1+30:2 → slot 30:1 = WLC 30:1+30:2
    (he_ref "30:1+30:2", 2 sof pasuq), slots 30:3..33 = WLC 30:3..33 1:1.
  * chapter 48 (batch 3) — 개역한글 prints 48:2 as 「상동」 (no sqlite row;
    slots 1, 3..22 = 21; KLCCL prints 48:2 as "[1절과 같음]") and KRV 48:1
    carries KJV 48:1+48:2 = WLC 48:1+48:2 → slot 48:1 = WLC 48:1+48:2
    (he_ref "48:1+48:2", 2 sof pasuq), slots 48:3..22 = WLC 48:3..22 1:1.
  * chapters 63..64 (batch 3) — WLC 63:19 carries the KJV marker KJV:Isa.64.1
    mid-verse: slot 63:19 = first half (ends עֲלֵיהֶ֑ם, no sof pasuq — the only
    slot without it), slot 64:1 = second half (starts לוּא־קָרַ֤עְתָּ, ends with
    sof pasuq) — both he_ref "63:19" with 앞부분/뒷부분 split notes — and
    slots 64:2..12 = WLC 64:1..11 (he_ref "64:1".."64:11"; WLC 64:1..11 carry
    KJV:Isa.64.2..64.12).
  → 37 he_ref slots in 1..66: 7:8, 9:1..9:21, 30:1, 48:1, 63:19, 64:1..64:12.

Batch 2 (21..40) specifics:
  * KRV 415 rows (chapter counts 17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9,
    20, 24, 17, 10, 22, 38, 22, 8, 31) and WLC 416 verses (same except ch30
    = 33 vs KRV 32). ketiv/qere 21..40: 14 verses / 17 pairs — 23:12, 23:13,
    25:10, 26:20 (two pairs), 28:15 (two pairs), 29:11, 30:5, 30:32, 30:33,
    32:7, 32:15, 36:12 (two pairs), 37:30, 39:2. WLC notes 21..40: 27 = 17
    variant + 10 editorial + 0 KJV. Commas 24 verses / 33 commas.

Batch 3 (41..66) specifics:
  * KRV 494 rows and WLC 494 verses over 494 slots — chapter counts 29, 25,
    28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
    11, 12, 19, 12, 25, 24 (WLC 48 = 22 but slot 48:1 merges WLC 48:1+48:2;
    WLC 63 = 19 but WLC 63:19 splits over slots 63:19·64:1; WLC 64 = 11 over
    slots 64:2..12). ko_omitted 0, he_omitted 0.
  * ketiv/qere 41..66: 23 verses / 24 pairs — 41:23, 42:20, 42:24, 44:17,
    44:24, 45:2, 46:11, 47:13, 49:5, 49:6, 49:13, 52:2, 52:5 (two pairs),
    54:16, 55:13, 56:10, 57:19, 60:21, 62:3, 63:9, 65:4, 65:7, 66:17.
    Whole 1..66: 49 verses / 53 pairs (1..20 12/12 + 21..40 14/17 + 41..66
    23/24). No ketiv-only / qere-only verse in 1..66.
  * WLC marks 41..66: every WLC verse ends with sof pasuq (494/494; whole
    1,291/1,291) · data slots without sof pasuq: only 63:19 (first half) ·
    paseq 30 slots / 32 marks (by chapter 1, 1, 0, 0, 1, 0, 1, 1, 4, 4, 0, 1,
    0, 1, 0, 1, 1, 0, 0, 1, 2, 0, 5, 0, 2, 3) · maqqef 343 slots / 693 marks
    (by chapter 13, 13, 18, 21, 19, 7, 11, 15, 19, 8, 19, 13, 8, 13, 8, 10,
    16, 12, 13, 12, 5, 12, 10, 9, 19, 20 — slot counts differ from WLC chapter
    counts at 48:1 merged and 63:19 split; the ketiv maqqef <seg subType=
    "x-ketiv"> at 52:5 is not part of the qere reading) · no reversed nun
    (U+05C6) · puncta extraordinaria only WLC 44:9 (הֵׄ֗מָּׄהׄ — 3 upper dots
    U+05C4, no U+05C5) · small letter only WLC 44:14 (x-small nun ן in אֹ֖רֶן,
    kept in the reading text) · no large / suspended letter.
    x-pe 14 (41:16·41:20·41:29·42:4·42:9·42:25·44:5·44:23·45:13·45:17·48:16·
    49:21·50:11·65:12) and x-samekh 68 are paragraph markers (not verse text,
    skipped). Whole 1..66: x-pe 41, x-samekh 168.
  * WLC `<note>` 41..66: 50 = 24 variant + 14 editorial (6 `n="1"`, 2 `c`,
    1 `k`, 1 `4`, 1 `6`, 1 `p`, 1 `n`, 1 `q`) + 12 KJV markers (WLC 63:19
    KJV:Isa.64.1 + WLC 64:1..11 KJV:Isa.64.2..64.12). Whole 1..66: 120 =
    33 KJV + 53 variant + 34 editorial (33 plain + 1 exegesis). The only
    mid-verse KJV marker split in the book is WLC 63:19.
  * 개역한글(1961) punctuation 41..66: commas in 47 verses (54 commas: 41:2·
    41:12·41:14·41:25·42:1·42:8·43:3·43:10·43:16·43:20·44:1·44:2·44:3·44:6·
    44:22·45:4·47:12·49:7·49:12·51:7·51:10·51:22·51:23·55:1·55:7·56:2·56:5·
    57:3·57:4·57:5·58:1·58:13·59:3·60:3·60:6·60:8·60:14·60:16·60:18·61:1·
    61:9·62:1·62:2·62:3·62:8·63:7·66:12); parenthesis in 47:4 (the whole
    verse "(우리의 구속자는 … 거룩한 자시니라)"); `셀라` at 42:11 (place name
    "셀라의 거민들" = Sela/Petra, not musical Selah); no period, square
    bracket, ellipsis or 낫표.
    Whole 1..66: commas 90 verses / 116 commas (19+24+47 / 29+33+54);
    parenthesis only 47:4; `셀라` twice as place names (16:1 "셀라에서부터" ·
    42:11 "셀라의 거민들").

Checks (exit non-zero on any failure):
  1. index.json ISA entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 66, total_chapters 66, is_partial
     false, verse_slots 1289) + isa.json structure, chapters 1..66, slot verse
     numbers (chapter 7 skips 7:9, chapter 30 skips 30:2, chapter 48 skips
     48:2); GEN .. SNG (first twenty-two OT books) unchanged, ISA
     twenty-third (index 22, after SNG, before the New Testament); the 27 NT
     entries (MAT .. REV) present, in order and untouched; index has 50 book
     entries (23 OT + 27 NT).
  2. No "undefined"/"null"/"empty-string leaks"; no ko_omitted and no
     he_omitted verse anywhere in Isaiah 1..66.
  3. Every verse carries Hebrew letters and niqqud/cantillation marks;
     every slot ends with sof pasuq except 63:19; paseq/maqqef slot counts by
     chapter; puncta only 44:9, small letter only 44:14, no reversed nun /
     large / suspended letter.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has 1,289 Isaiah rows (no row for 7:9 · 30:2 · 48:2).
  5. Hebrew text is verbatim identical to the reading text parsed from the
     pinned WLC Isa.xml (openscriptures/morphhb, when --wlc is given) under
     the versification-aware slot → WLC mapping. Every WLC verse 1..66
     (1,291) is used over 1,289 slots: slots 7:8 · 30:1 · 48:1 carry two
     each and WLC 63:19 is split over slots 63:19 · 64:1.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (1,289 slots = KRV 1,289 rows = he 1,289
     texts over WLC 1,291 verses; 66 chapters; ko_omitted 0, he_omitted 0);
     he_ref 37 slots; paseq 87 slots / 95 marks; maqqef 904 slots / 1,833
     marks; ketiv/qere 49 verses / 53 pairs.
  8. Punctuation printed in the 1961 text is kept verbatim: comma in 90
     verses (116 commas: 1..20 19/29 · 21..40 24/33 · 41..66 47/54);
     parenthesis only 47:4; no square brackets, periods, 낫표 or ellipsis;
     `셀라` appears twice as place names (16:1, 42:11, not musical Selah).
  9. Ketiv/qere: 49 slots carry 53 ketiv/qere pairs (12+12 in 1..20; 14+17
     in 21..40; 23+24 in 41..66); `he` carries the qere reading and the verse
     keeps ketiv, qere and he_note fields. No qere-only and no ketiv-only verse.
 10. Versification: 37 slots carry a he_ref verse-number note — 7:8
     (WLC 7:8+7:9), 9:1 = WLC 8:23, 9:2..9:21 = WLC 9:1..9:20, 30:1
     (WLC 30:1+30:2), 48:1 (WLC 48:1+48:2), 63:19·64:1 (halves of WLC 63:19),
     64:2..12 = WLC 64:1..11. Everything else is 1:1 with WLC.
 11. Special marks: puncta 44:9 (3 × U+05C4) and small letter 44:14 (the
     nun ן in אֹ֖רֶן) kept verbatim; no reversed nun / large / suspended
     letter; x-pe 14 + x-samekh 68 in 41..66 are paragraph markers (skipped);
     WLC <note> 1..66 = 120 = 33 KJV + 53 variant + 34 editorial (33 plain +
     1 exegesis); the only mid-verse KJV split in the book is WLC 63:19.

Usage:
  python3 scripts/verify_isa_data.py \\
      --data data/books/isa.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Isa.xml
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
EXPECTED_WLC_ISA_SHA256 = "0807678de609bdef284bed5400b94ddab570d101b593c7f59ae1939015572fa2"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1291      # whole book (Isa.xml)
EXPECTED_KRV_VERSES = 1289      # whole book (pinned sqlite)
TOTAL_CHAPTERS = 66
BATCH_CHAPTERS = 66
BATCH_BOUNDARIES = (20, 40, 66)
# WLC Isa.xml chapter verse counts (WLC numbering, all 66 chapters, 1291 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    31, 22, 26, 6, 30, 13, 25, 23, 20, 34,
    16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
    17, 25, 18, 23, 12, 21, 13, 29, 24, 33,
    9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
    29, 25, 28, 28, 25, 13, 15, 22, 26, 11,
    23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
    11, 12, 19, 11, 25, 24,
]
# KRV 1961 chapter verse counts (pinned sqlite, all 66 chapters, 1289 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    31, 22, 26, 6, 30, 13, 24, 22, 21, 34,
    16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
    17, 25, 18, 23, 12, 21, 13, 29, 24, 32,
    9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
    29, 25, 28, 28, 25, 13, 15, 21, 26, 11,
    23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
    11, 12, 19, 12, 25, 24,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS
# 개역한글(1961) verse numbers that are not slots (「상동」, no sqlite row).
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {7: (9,), 30: (2,), 48: (2,)}

# Slots that do NOT end with sof pasuq: only slot 63:19 — the first half of
# WLC 63:19, split at the mid-verse KJV:Isa.64.1 marker (slot 64:1 = second half).
# Every other slot (1,288/1,289) ends with sof pasuq.
EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = [(63, 19)]

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# ---------------------------------------------------------------------------
# Versification mapping (개역한글 slot -> WLC part)
#   chapters 1..6              1:1 with WLC
#   chapter 7                  slot 7:8 = WLC 7:8+7:9 (KRV 7:9 is 「상동」);
#                              slots 1..8, 10..25 otherwise 1:1
#   chapter 8                  8:1..22 = WLC 8:1..22 (1:1)
#   chapter 9                  개역한글 9:1 = WLC 8:23; slot v (2..21) = WLC 9:(v-1)
#   chapters 10..20            1:1 with WLC
#   chapters 21..29            1:1 with WLC
#   chapter 30                 slot 30:1 = WLC 30:1+30:2 (KRV 30:2 is 「상동」);
#                              slots 1, 3..33 otherwise 1:1
#   chapters 31..40            1:1 with WLC
#   chapters 41..47            1:1 with WLC
#   chapter 48                 slot 48:1 = WLC 48:1+48:2 (KRV 48:2 is 「상동」);
#                              slots 1, 3..22 otherwise 1:1
#   chapters 49..62            1:1 with WLC
#   chapters 63..64            WLC 63:19 split at the mid-verse KJV:Isa.64.1
#                              marker: slot 63:19 = first half, slot 64:1 =
#                              second half (both he_ref "63:19"); slots
#                              64:2..12 = WLC 64:1..11 (slot v = WLC v-1)
#   chapters 65..66            1:1 with WLC
# ---------------------------------------------------------------------------
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    (7, 8): ((7, 8), (7, 9)),
    (30, 1): ((30, 1), (30, 2)),
    (48, 1): ((48, 1), (48, 2)),
}
SPLIT_SLOTS: dict[tuple[int, int], tuple[int, int, str]] = {
    (63, 19): (63, 19, "first"),
    (64, 1): (63, 19, "second"),
}
CHAPTER_SHIFT: dict[int, int] = {64: -1}
NINTH_CHAPTER_SHIFT = 1

EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {(8, 23): "KJV:Isa.9.1"}
for _n in range(1, 21):
    EXPECTED_KJV_NOTES[(9, _n)] = f"KJV:Isa.9.{_n + 1}"
EXPECTED_KJV_NOTES[(63, 19)] = "KJV:Isa.64.1"
for _n in range(1, 12):
    EXPECTED_KJV_NOTES[(64, _n)] = f"KJV:Isa.64.{_n + 1}"
EXPECTED_WLC_NOTES_TOTAL = 120
EXPECTED_WLC_KJV_NOTES = 33
EXPECTED_WLC_VARIANT_NOTES = 53
EXPECTED_WLC_EDITORIAL_NOTES = 34
EXPECTED_WLC_EXEGESIS_NOTES = 1


def slot_verse_numbers(ch: int) -> list[int]:
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


def wlc_parts_for(ch: int, v: int) -> tuple:
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if (ch, v) in SPLIT_SLOTS:
        return (SPLIT_SLOTS[(ch, v)],)
    if (ch, v) in MERGED_VERSE_SLOTS:
        return MERGED_VERSE_SLOTS[(ch, v)]
    if ch == 9:
        if v == 1:
            return ((8, 23),)
        return ((9, v - NINTH_CHAPTER_SHIFT),)
    if ch in CHAPTER_SHIFT:
        return ((ch, v + CHAPTER_SHIFT[ch]),)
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

# Verse-number differences: 23 slots — 7:8 (WLC 7:8+7:9), 9:1..21 (WLC 8:23,
# WLC 9:1..9:20) and 30:1 (WLC 30:1+30:2).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere in Isaiah 1..40 (slot = 개역한글 chapter:verse): 26 verses / 29 pairs
# (1..20 = 12 / 12, 21..40 = 14 / 17).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (3, 15): [("מלכם", "מַה־לָּכֶם֙")],
    (3, 16): [("נטוות", "נְטוּי֣וֹת")],
    (5, 29): [("ושאג", "יִשְׁאַ֨ג")],
    (9, 3): [("לא", "ל֖וֹ")],
    (9, 7): [("לםרבה", "לְמַרְבֵּ֨ה")],
    (10, 6): [("ולשימו", "וּלְשׂוּמ֥וֹ")],
    (10, 13): [("ועתידתיהם", "וַעֲתוּדֽוֹתֵיהֶם֙")],
    (10, 32): [("בית", "בַּת")],
    (12, 5): [("מידעת", "מוּדַ֥עַת")],
    (13, 16): [("תשגלנה", "תִּשָּׁכַֽבְנָה")],
    (16, 3): [("הביאו", "הָבִ֤יאִי")],
    (18, 4): [("אשקוטה", "אֶשְׁקֳטָ֖ה")],
    # --- batch 2 (21..40): 14 verses / 17 pairs ---
    (23, 12): [("כתיים", "כִּתִּים֙")],
    (23, 13): [("בחיניו", "בַחוּנָ֗יו")],
    (25, 10): [("במי", "בְּמ֥וֹ")],
    (26, 20): [("דלתיך", "דְּלָתְךָ֖"), ("יעבור", "יַעֲבָר")],
    (28, 15): [("שיט", "שׁ֣וֹט"), ("עבר", "יַֽעֲבֹר֙")],
    (29, 11): [("הספר", "סֵ֛פֶר")],
    (30, 5): [("הבאיש", "הֹבִ֔ישׁ")],
    (30, 32): [("בה", "בָּֽם")],
    (30, 33): [("הוא", "הִ֛יא")],
    (32, 7): [("ענוים", "עֲנִיִּים֙")],
    (32, 15): [("וכרמל", "וְהַכַּרְמֶ֖ל")],
    (36, 12): [("חראיהם", "צוֹאָתָ֗ם"), ("שיניהם", "מֵימֵ֥י רַגְלֵיהֶ֖ם")],
    (37, 30): [("ואכול", "וְאִכְל֥וּ")],
    (39, 2): [("נכתה", "נְכֹת֡וֹ")],
    # --- batch 3 (41..66): 23 verses / 24 pairs ---
    (41, 23): [("ונרא", "וְנִרְאֶ֥ה")],
    (42, 20): [("ראית", "רָא֥וֹת")],
    (42, 24): [("למשוסה", "לִמְשִׁסָּ֧ה")],
    (44, 17): [("יסגוד", "יִסְגָּד")],
    (44, 24): [("מי אתי", "מֵאִתִּֽי")],
    (45, 2): [("אושר", "אֲיַשֵּׁ֑ר")],
    (46, 11): [("עצתו", "עֲצָתִ֑י")],
    (47, 13): [("הברו", "הֹבְרֵ֣י")],
    (49, 5): [("לא", "ל֣וֹ")],
    (49, 6): [("ונצירי", "וּנְצוּרֵ֥י")],
    (49, 13): [("יפצחו", "וּפִצְח֥וּ")],
    (52, 2): [("התפתחו", "הִֽתְפַּתְּחִי֙")],
    (52, 5): [("מי לי", "מַה־לִּי"), ("משלו", "מֹשְׁלָ֤יו")],
    (54, 16): [("הן", "הִנֵּ֤ה")],
    (55, 13): [("תחת", "וְתַ֥חַת")],
    (56, 10): [("צפו", "צֹפָ֞יו")],
    (57, 19): [("נוב", "נִ֣יב")],
    (60, 21): [("מטעו", "מַטָּעַ֛י")],
    (62, 3): [("וצנוף", "וּצְנִ֥יף")],
    (63, 9): [("לא", "ל֣וֹ")],
    (65, 4): [("ופרק", "וּמְרַ֥ק")],
    (65, 7): [("על", "אֶל")],
    (66, 17): [("אחד", "אַחַת֙")],
}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
# KRV 47:4 is printed entirely in parentheses: "(우리의 구속자는 … 거룩한 자시니라)".
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(47, 4)]
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 8), (1, 26), (3, 5), (3, 16), (3, 25), (4, 3), (4, 5), (5, 24),
    (6, 13), (8, 4), (8, 14), (9, 6), (9, 21), (13, 5), (16, 9), (18, 3),
    (19, 20), (19, 25), (20, 4),
    (21, 1), (21, 7), (22, 2), (23, 18), (28, 2), (28, 8), (28, 10), (28, 13),
    (28, 28), (29, 7), (30, 14), (30, 25), (31, 7), (32, 2), (32, 13),
    (33, 15), (34, 1), (35, 4), (37, 27), (38, 14), (40, 4), (40, 12),
    (40, 17), (40, 28),
    (41, 2), (41, 12), (41, 14), (41, 25), (42, 1), (42, 8), (43, 3),
    (43, 10), (43, 16), (43, 20), (44, 1), (44, 2), (44, 3), (44, 6),
    (44, 22), (45, 4), (47, 12), (49, 7), (49, 12), (51, 7), (51, 10),
    (51, 22), (51, 23), (55, 1), (55, 7), (56, 2), (56, 5), (57, 3),
    (57, 4), (57, 5), (58, 1), (58, 13), (59, 3), (60, 3), (60, 6),
    (60, 8), (60, 14), (60, 16), (60, 18), (61, 1), (61, 9), (62, 1),
    (62, 2), (62, 3), (62, 8), (63, 7), (66, 12),
]
EXPECTED_COMMA_MARKS = 116
# `셀라` appears twice as a place name: 16:1 "셀라에서부터" and 42:11 "셀라의 거민들"
# (Sela / Petra) — neither is musical Selah.
EXPECTED_SELA_VERSES: list[tuple[int, int]] = [(16, 1), (42, 11)]

# Per-chapter slot counts carrying paseq / maqqef (slot chapters 1..40, data).
EXPECTED_PASEQ_BY_CHAPTER = [
    1, 2, 1, 3, 1, 2, 1, 1, 2, 4, 1, 0, 1, 0, 1, 0, 1, 2, 1, 0,
    3, 4, 3, 1, 1, 1, 2, 1, 0, 1, 1, 0, 1, 0, 0, 1, 8, 0, 3, 1,
    1, 1, 0, 0, 1, 0, 1, 1, 4, 4, 0, 1, 0, 1, 0, 1, 1, 0, 0, 1,
    2, 0, 5, 0, 2, 3,
]
EXPECTED_MAQQEF_BY_CHAPTER = [
    17, 12, 12, 4, 17, 10, 18, 17, 14, 24, 10, 4, 17, 27, 8, 12, 6, 7, 20, 5,
    12, 18, 11, 17, 7, 15, 9, 19, 15, 29, 7, 14, 9, 11, 6, 22, 35, 20, 7, 17,
    13, 13, 18, 21, 19, 7, 11, 15, 19, 8, 19, 13, 8, 13, 8, 10, 16, 12, 13, 12,
    5, 12, 10, 9, 19, 20,
]
EXPECTED_PASEQ_MARKS = 95
EXPECTED_MAQQEF_MARKS = 1833
# Puncta extraordinaria (U+05C4): only WLC 44:9 ("הֵׄ֗מָּׄהׄ", 3 upper dots, no U+05C5).
EXPECTED_PUNCTA_VERSES: list[tuple[int, int]] = [(44, 9)]
# Small letters (WLC x-small <seg> inside a word): only WLC 44:14 (the nun ן in אֹ֖רֶן).
EXPECTED_SMALL_LETTERS: list[tuple[int, int, str]] = [(44, 14, "ן")]
EXPECTED_LARGE_LETTERS: list[tuple[int, int, str]] = []
EXPECTED_SPLIT_WLC_VERSES: list[tuple[int, int]] = [(63, 19)]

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

    Same rules as build_isa_data.py: qere at the ketiv slot, "/" dropped,
    notes not verse text; a KJV marker after text starts a new part (none in
    Isaiah 1..20 — all 21 KJV notes sit at the head of their verse).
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


def wlc_text_for_slot(ch: int, v: int, wlc_whole: dict, split_parts: dict | None = None) -> str:
    parts = wlc_parts_for(ch, v)
    out: list[str] = []
    for p in parts:
        if len(p) == 3:
            pieces = (split_parts or {}).get((p[0], p[1]))
            if not pieces or len(pieces) != 2:
                raise SystemExit(f"WLC {p[0]}:{p[1]} is not split into two parts")
            out.append(pieces[0] if p[2] == "first" else pieces[1])
        else:
            out.append(wlc_whole.get((p[0], p[1]), ""))
    return " ".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/isa.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Isa.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_puncta = [(c, v) for (c, v) in EXPECTED_PUNCTA_VERSES if c <= loaded_n]
    expected_reversed: list[tuple[int, int]] = []  # none in Isaiah 1..66
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    isa_entries = [b for b in entries if b.get("code") == "ISA" or b.get("slug") == "isa"]
    check("index has exactly one ISA entry", len(isa_entries) == 1, str(len(isa_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES_HEAD):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("SNG is the twenty-second entry (after ECC, before ISA) and unchanged",
          len(entries) > 21 and entries[21] == EXPECTED_OT_ENTRIES_HEAD[21],
          str(entries[21]) if len(entries) > 21 else None)
    check("ISA is the twenty-third entry (after SNG, before NT)",
          len(entries) > 22 and entries[22] == EXPECTED_ISA_ENTRY,
          str(entries[22]) if len(entries) > 22 else None)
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
    if isa_entries:
        entry = isa_entries[0]
        check("index ISA path", entry.get("path") == "data/books/isa.json")
        check("index ISA slug", entry.get("slug") == "isa")
        check("index ISA name", entry.get("name") == "이사야")
        check("index ISA name_en", entry.get("name_en") == "Isaiah")
        check("index ISA testament OT", entry.get("testament") == "OT")
        check("index ISA chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index ISA total_chapters == 66", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index ISA is_partial matches loaded chapters (true at 20·40, false at 66)", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index ISA editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index ISA he_is_translation = false", entry.get("he_is_translation") is False)
        check("index ISA verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index ISA ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index ISA he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index ISA entry equals expected (66 chapters loaded, 1,289 slots, complete)", entry == EXPECTED_ISA_ENTRY, str(entry))

    check("book code ISA", data["book"]["code"] == "ISA")
    check("book slug isa", data["book"]["slug"] == "isa")
    check("book name 이사야", data["book"]["name"] == "이사야")
    check("book name_en Isaiah", data["book"].get("name_en") == "Isaiah")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 66", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (20·40 partial · 66 complete)",
          loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded complete: is_partial false (66/66)", loaded_n == 66 and data["book"]["is_partial"] is False,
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='ISA'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    split_wlc_verses: list[tuple[int, int]] = []
    split_parts_src: dict[tuple[int, int], list[str]] = {}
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
        check("WLC Isa.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_ISA_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Isa"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                if len(parts) > 1 and cn <= loaded_n:
                    split_wlc_verses.append((cn, vn))
                    split_parts_src[(cn, vn)] = parts
                if pairs and cn <= loaded_n:
                    qere_wlc_verses += 1
                    qere_wlc_pairs += len(pairs)
                if cn <= loaded_n:
                    for el in v_el.iter():
                        if el.tag.endswith("seg"):
                            st = el.attrib.get("type") or el.attrib.get("subType")
                            if st in ("x-large", "x-small"):
                                (large_letters if st == "x-large" else small_letters).append((cn, vn, el.text or ""))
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
                expected_he = wlc_text_for_slot(i, x.get("v"), wlc_src, split_parts_src)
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
                if "+" in expected_ref_str and "이어 실었습니다" not in (note or ""):
                    notes.append(f"merged he_note missing at {ref}")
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
    check("verse-number difference verses (he_ref + he_note) match expected (37 slots: 7:8 = WLC 7:8+7:9, 9:1..9:21 = WLC 8:23 · 9:1..9:20, 30:1 = WLC 30:1+30:2, 48:1 = WLC 48:1+48:2, 63:19·64:1 = split WLC 63:19, 64:2..12 = WLC 64:1..11)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapters 7, 9, 30, 48, 63 and 64",
          all(c in (7, 9, 30, 48, 63, 64) for c, _v in he_ref_found),
          str([r for r in he_ref_found if r[0] not in (7, 9, 30, 48, 63, 64)][:5]))
    check("chapters 1..6, 8 (8:1..22), 10..29, 31..47, 49..62 and 65..66 are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (7, 9, 30, 48, 63, 64) for x in ch["verses"]),
          str([r for r in he_ref_found if r[0] not in (7, 9, 30, 48, 63, 64)][:5]))
    check("chapter 7 slots are 1..8 and 10..25 (printed 「상동」 7:9 skipped, 24 slots)",
          [x["v"] for x in data["chapters"][6]["verses"]] == [1, 2, 3, 4, 5, 6, 7, 8] + list(range(10, 26)),
          str([x["v"] for x in data["chapters"][6]["verses"]]))
    check("chapter 30 slots are 1, 3..33 (printed 「상동」 30:2 skipped, 32 slots)",
          [x["v"] for x in data["chapters"][29]["verses"]] == [1] + list(range(3, 34)),
          str([x["v"] for x in data["chapters"][29]["verses"]]))
    check("chapter 48 slots are 1, 3..22 (printed 「상동」 48:2 skipped, 21 slots)",
          [x["v"] for x in data["chapters"][47]["verses"]] == [1] + list(range(3, 23)),
          str([x["v"] for x in data["chapters"][47]["verses"]]))
    check("chapter 64 slots are 1..12 (second half of WLC 63:19 + WLC 64:1..11)",
          [x["v"] for x in data["chapters"][63]["verses"]] == list(range(1, 13)),
          str([x["v"] for x in data["chapters"][63]["verses"]]))
    check("WLC verse count matches slots (1,289 he texts over 1,291 WLC verses; slots 7:8·30:1·48:1 carry two each, WLC 63:19 split over 63:19·64:1)",
          total_he == total_slots and expected_wlc_total == total_slots + 2,
          f"{total_he} vs {total_slots} (WLC {expected_wlc_total})")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Isaiah 1..66: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Isaiah 1..66", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (1,289, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every slot ends with sof pasuq except slot 63:19 (1,288/1,289 — first half of split WLC 63:19)", sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq exception list is [(63, 19)] and exactly slot 63:19 fell into it", no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("no reversed nun (U+05C6) anywhere in Isaiah 1..66", reversed_found == [], str(reversed_found))
    check("puncta extraordinaria match expected (only WLC 44:9 — 3 upper dots U+05C4)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    check("chapters 1..66: paseq by chapter matches EXPECTED_PASEQ_BY_CHAPTER (1..20 25 + 21..40 32 + 41..66 30 = 87 slots)",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == EXPECTED_PASEQ_BY_CHAPTER,
          str([sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]]))
    check("chapters 1..66: maqqef by chapter matches EXPECTED_MAQQEF_BY_CHAPTER (1..20 261 + 21..40 300 + 41..66 343 = 904 slots)",
          [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == EXPECTED_MAQQEF_BY_CHAPTER,
          str([sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]]))
    if wlc_src is not None:
        check("chapters 1..66: large letters none, small letter only 44:14 (the small nun ן in אֹ֖רֶן) — kept in the reading text",
              large_letters == EXPECTED_LARGE_LETTERS and small_letters == EXPECTED_SMALL_LETTERS,
              str(large_letters) + " / " + str(small_letters))
    else:
        _ch44 = next((ch for ch in data["chapters"] if ch["chapter"] == 44), {})
        _x4414 = next((x for x in _ch44.get("verses", []) if x["v"] == 14), {})
        check("44:14 carries the small-letter word אֹ֖רֶן in the reading text (no x-small flag in JSON — verbatim letters)",
              "נָטַ֥ע אֹ֖רֶן וְגֶ֥שֶׁם" in _x4414.get("he", ""), str(_x4414.get("he", ""))[-80:])
    if wlc_src is not None:
        check("WLC x-suspended <seg> (suspended letter inside a word): none in Isaiah 1..66",
              suspended_wlc == [], str(suspended_wlc))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite ISA rows == 1289 (whole book)", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
        check("sqlite has no ISA 7:9 · 30:2 · 48:2 rows (printed 「상동」)",
              (7, 9) not in krv_src and (30, 2) not in krv_src and (48, 2) not in krv_src)
    if wlc_src is not None:
        check("WLC text verbatim vs Isa.xml (reading text, qere at the ketiv slot, merged 7:8·30:1·48:1, split 63:19)", he_mismatch == 0, str(he_mismatch))
        check("Isa.xml WLC verses == 1291 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (p[0], p[1])
            for c in range(1, loaded_n + 1)
            for v in slot_verse_numbers(c)
            for p in wlc_parts_for(c, v)
        ]
        check("every WLC verse 1..66 is used (slots 7:8·30:1·48:1 carry two each, WLC 63:19 split over slots 63:19·64:1; 1,291 distinct WLC verses)",
              set(wlc_used) == set(exp_used)
              and len(wlc_used) == len(exp_used)
              and len(set(wlc_used)) == expected_wlc_total
              and sorted(r for r in set(wlc_used) if wlc_used.count(r) > 1) == EXPECTED_SPLIT_WLC_VERSES,
              f"used {len(wlc_used)} (distinct {len(set(wlc_used))}) expected {len(exp_used)} (distinct {expected_wlc_total})")
        check("mapped WLC refs cover WLC Isaiah 1..66 source exactly (1,291 verses; WLC 63:19 used by both split slots)",
              sorted(set(wlc_used)) == sorted(k for k in wlc_src if k[0] <= loaded_n),
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        check("slot 7:8 rejoins WLC 7:8 and WLC 7:9 with one space (2 sof pasuq)",
              (7, 8) in wlc_src and (7, 9) in wlc_src
              and wlc_src[(7, 8)] + " " + wlc_src[(7, 9)] == data["chapters"][6]["verses"][7]["he"]
              and data["chapters"][6]["verses"][7]["he"].count(SOF_PASUQ) == 2,
              str(data["chapters"][6]["verses"][7]["he"])[:120])
        x301w = data["chapters"][29]["verses"][0]
        x303w = data["chapters"][29]["verses"][1]
        check("30:1 = WLC 30:1+30:2 (he_ref '30:1+30:2', 2 sof pasuq, merged note, 2 maqqef from WLC 30:1 only)",
              x301w.get("v") == 1 and x301w.get("he_ref") == "30:1+30:2"
              and x301w.get("he", "").count(SOF_PASUQ) == 2
              and x301w.get("he", "").count(MAQQEF) == 2
              and "이어 실었습니다" in x301w.get("he_note", "")
              and x301w.get("he") == wlc_src[(30, 1)] + " " + wlc_src[(30, 2)]
              and x301w.get("ko", "").endswith("죄에 죄를 더하도다"),
              str(x301w)[:300])
        check("30:3 is aligned 1:1 again after the merged 30:1 (no he_ref, WLC 30:3)",
              x303w.get("v") == 3 and "he_ref" not in x303w
              and x303w.get("he") == wlc_src[(30, 3)]
              and x303w.get("he", "").startswith("וְהָיָ֥ה לָכֶ֛ם מָע֥וֹז"),
              str(x303w)[:160])
        check("WLC mid-verse KJV marker split: only WLC 63:19 (KJV:Isa.64.1) — the book's only one",
              split_wlc_verses == EXPECTED_SPLIT_WLC_VERSES, str(split_wlc_verses))
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check("source Isaiah 1..66: KRV 1,289 rows and WLC 1,291 verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check("source WLC chapter counts 1..66 match pinned counts (31, ..., 24 — 1,291)",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check("source KRV chapter counts 1..66 match pinned counts (31, ..., 24 — 1,289)",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check("source WLC verses 1..66 all end with sof pasuq (1,291/1,291)",
                  all(ends_with_sof_pasuq(t) for k, t in wlc_src.items() if k[0] <= loaded_n))
            check("whole Isa.xml: 1291/1291 WLC verses end with sof pasuq",
                  all(ends_with_sof_pasuq(t) for t in wlc_src.values()))
            check("WLC notes 1..66: 120 total = 33 KJV markers + 53 variant + 34 editorial (33 plain + 1 exegesis)",
                  (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial, wlc_exegesis)
                  == (EXPECTED_WLC_NOTES_TOTAL, EXPECTED_WLC_KJV_NOTES, EXPECTED_WLC_VARIANT_NOTES,
                      EXPECTED_WLC_EDITORIAL_NOTES, EXPECTED_WLC_EXEGESIS_NOTES),
                  f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial} (exegesis {wlc_exegesis})")
            check("WLC KJV note map: WLC 8:23 KJV:Isa.9.1 + WLC 9:1..9:20 KJV:Isa.9.2..9.21 + WLC 63:19 KJV:Isa.64.1 + WLC 64:1..11 KJV:Isa.64.2..64.12 (33 notes)",
                  kjv_seen == EXPECTED_KJV_NOTES,
                  str(sorted(kjv_seen.items())[:5]))
            check("WLC ketiv/qere in 1..66: 49 verses / 53 pairs (1..20 12/12 + 21..40 14/17 + 41..66 23/24)",
                  (qere_wlc_verses, qere_wlc_pairs) == (49, 53)
                  and (qere_wlc_verses, qere_wlc_pairs) == (
                      sum(1 for k in EXPECTED_QERE if k[0] <= loaded_n),
                      sum(len(v) for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n)),
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_isa = json.dumps(data, ensure_ascii=False)
    check("isa.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_isa and '"badge":"번역본"' not in raw_isa)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_ISA_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == EXPECTED_KRV_SOURCE_SHA256)
    check("isa.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (3, 15), (7, 8), (7, 10), (8, 22), (9, 1), (9, 2), (9, 3),
        (9, 6), (9, 7), (9, 21), (16, 1), (20, 6),
        (21, 1), (23, 12), (26, 20), (28, 15), (30, 1), (30, 3), (30, 5),
        (30, 32), (30, 33), (33, 15), (36, 12), (37, 27), (39, 2), (40, 31),
        (41, 1), (41, 23), (42, 11), (44, 9), (44, 14), (44, 17), (45, 2),
        (47, 4), (48, 1), (48, 3), (49, 5), (52, 5), (57, 19), (63, 9),
        (63, 19), (64, 1), (64, 2), (64, 12), (65, 7), (66, 17), (66, 24),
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
    check("bracketed verses in loaded Isaiah chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (only 47:4 — the whole verse in parentheses)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (90 verses = 1..20 19 + 21..40 24 + 41..66 47)",
          comma_found == expected_commas, f"{comma_found} vs {expected_commas}")
    check("comma count total == 116 (1..20 29 + 21..40 33 + 41..66 54)", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma counts per verse match (1:8 2 · 1:26 2 · 8:14 2 · 9:6 4 · 16:9 3 · 19:25 3 · 28:2 2 · 33:15 6 · 35:4 2 · 37:27 3 · 41..66 each 1 · the rest 1)",
          vmap.get((1, 8), {}).get("ko", "").count(",") == 2
          and vmap.get((1, 26), {}).get("ko", "").count(",") == 2
          and vmap.get((8, 14), {}).get("ko", "").count(",") == 2
          and vmap.get((9, 6), {}).get("ko", "").count(",") == 4
          and vmap.get((16, 9), {}).get("ko", "").count(",") == 3
          and vmap.get((19, 25), {}).get("ko", "").count(",") == 3
          and vmap.get((28, 2), {}).get("ko", "").count(",") == 2
          and vmap.get((33, 15), {}).get("ko", "").count(",") == 6
          and vmap.get((35, 4), {}).get("ko", "").count(",") == 2
          and vmap.get((37, 27), {}).get("ko", "").count(",") == 3,
          str({r: x.get("ko", "").count(",") for r, x in vmap.items() if "," in x.get("ko", "")}))
    check("ellipsis verses in loaded Isaiah chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Isaiah chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Isaiah chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 appears twice as place names (16:1 '셀라에서부터', 42:11 '셀라의 거민들') — kept verbatim, not musical Selah", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")
    check("42:11 셀라 is the place name Sela ('셀라의 거민들은 노래하며'), not a musical Selah",
          vmap.get((42, 11), {}).get("ko") == '광야와 거기 있는 성읍들과 게달 사람의 거하는 촌락들은 소리를 높이라 셀라의 거민들은 노래하며 산 꼭대기에서 즐거이 부르라'
          and "יֹ֣שְׁבֵי סֶ֔לַע" in vmap.get((42, 11), {}).get("he", ""),
          str(vmap.get((42, 11), {}))[:220])
    check("47:4 is printed entirely in parentheses in the 1961 text (kept verbatim)",
          vmap.get((47, 4), {}).get("ko") == "(우리의 구속자는 그 이름이 만군의 여호와 이스라엘의 거룩한 자시니라)",
          str(vmap.get((47, 4), {}).get("ko")))
    check("16:1 셀라 is the place name in the verse text (너희는 이 땅 치리자에게 … 셀라에서부터 광야를 지나 …)",
          vmap.get((16, 1), {}).get("ko") == '너희는 이 땅 치리자에게 어린 양들을 드리되 셀라에서부터 광야를 지나 딸 시온산으로 보낼찌니라'
          and vmap.get((16, 1), {}).get("he") == 'שִׁלְחוּ־כַ֥ר מֹשֵֽׁל־אֶ֖רֶץ מִסֶּ֣לַע מִדְבָּ֑רָה אֶל־הַ֖ר בַּת־צִיּֽוֹן׃',
          str(vmap.get((16, 1), {}))[:200])

    check("1:1 Korean text (유다 왕 웃시야와 요담과 아하스와 히스기야 시대에 … 본 이상이라)",
          vmap.get((1, 1), {}).get("ko") == '유다 왕 웃시야와 요담과 아하스와 히스기야 시대에 아모스의 아들 이사야가 유다와 예루살렘에 대하여 본 이상이라',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (חֲזוֹן֙ יְשַֽׁעְיָ֣הוּ … מַלְכֵ֥י יְהוּדָֽה׃)",
          vmap.get((1, 1), {}).get("he") == 'חֲזוֹן֙ יְשַֽׁעְיָ֣הוּ בֶן־אָמ֔וֹץ אֲשֶׁ֣ר חָזָ֔ה עַל־יְהוּדָ֖ה וִירוּשָׁלִָ֑ם בִּימֵ֨י עֻזִּיָּ֧הוּ יוֹתָ֛ם אָחָ֥ז יְחִזְקִיָּ֖הוּ מַלְכֵ֥י יְהוּדָֽה׃',
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 31 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 31 and data["chapters"][0]["ko_count"] == 31
          and data["chapters"][0]["he_count"] == 31
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses")}))
    x78 = vmap.get((7, 8), {})
    check("7:8 carries KJV 7:8+7:9 (= WLC 7:8+7:9): he_ref '7:8+7:9', he has 2 sof pasuq, merged note",
          x78.get("he_ref") == "7:8+7:9"
          and x78.get("he", "").count(SOF_PASUQ) == 2
          and "이어 실었습니다" in x78.get("he_note", "")
          and x78.get("ko", "").endswith("정녕히 굳게 서지 못하리라 하셨다 할찌니라"),
          str(x78)[:260])
    check("7:8 HE = WLC 7:8 + ' ' + WLC 7:9",
          x78.get("he") == 'כִּ֣י רֹ֤אשׁ אֲרָם֙ דַּמֶּ֔שֶׂק וְרֹ֥אשׁ דַּמֶּ֖שֶׂק רְצִ֑ין וּבְע֗וֹד שִׁשִּׁ֤ים וְחָמֵשׁ֙ שָׁנָ֔ה יֵחַ֥ת אֶפְרַ֖יִם מֵעָֽם׃ וְרֹ֤אשׁ אֶפְרַ֨יִם֙ שֹׁמְר֔וֹן וְרֹ֥אשׁ שֹׁמְר֖וֹן בֶּן־רְמַלְיָ֑הוּ אִ֚ם לֹ֣א תַאֲמִ֔ינוּ כִּ֖י לֹ֥א תֵאָמֵֽנוּ׃',
          str(x78.get("he")))
    check("7:10 is aligned 1:1 again after the merged 7:8 (no he_ref, WLC 7:10)",
          "he_ref" not in vmap.get((7, 10), {})
          and vmap.get((7, 10), {}).get("he") == 'וַיּ֣וֹסֶף יְהוָ֔ה דַּבֵּ֥ר אֶל־אָחָ֖ז לֵאמֹֽר׃',
          str(vmap.get((7, 10), {}))[:160])
    check("chapter 7: 24 slots (1..8, 10..25), only 7:8 carries he_ref, 0 ketiv/qere verses",
          len(data["chapters"][6]["verses"]) == 24
          and [x.get("he_ref") for x in data["chapters"][6]["verses"]]
          == [None] * 7 + ["7:8+7:9"] + [None] * 16
          and sorted(x["v"] for x in data["chapters"][6]["verses"] if "qere" in x) == [],
          str([x.get("he_ref") for x in data["chapters"][6]["verses"]]))
    check("chapter 8: 22 slots, all 1:1 with WLC 8:1..8:22 (no he_ref)",
          len(data["chapters"][7]["verses"]) == 22
          and not any("he_ref" in x for x in data["chapters"][7]["verses"]),
          str([x.get("he_ref") for x in data["chapters"][7]["verses"]]))
    x91 = vmap.get((9, 1), {})
    check("9:1 = WLC 8:23 (he_ref '8:23', KJV:Isa.9.1) — he is WLC 8:23 כִּ֣י לֹ֣א מוּעָף֮ … הַגּוֹיִֽם׃",
          x91.get("he_ref") == "8:23"
          and x91.get("he") == 'כִּ֣י לֹ֣א מוּעָף֮ לַאֲשֶׁ֣ר מוּצָ֣ק לָהּ֒ כָּעֵ֣ת הָרִאשׁ֗וֹן הֵקַ֞ל אַ֤רְצָה זְבֻלוּן֙ וְאַ֣רְצָה נַפְתָּלִ֔י וְהָאַחֲר֖וֹן הִכְבִּ֑יד דֶּ֤רֶךְ הַיָּם֙ עֵ֣בֶר הַיַּרְדֵּ֔ן גְּלִ֖יל הַגּוֹיִֽם׃'
          and "절 번호 차이: 개역한글 9:1 = 히브리어 WLC 8:23" in x91.get("he_note", ""),
          str(x91)[:300])
    check("chapter 9: 21 slots — 9:1 = WLC 8:23, then 9:2..9:21 = WLC 9:1..9:20 (all 21 he_ref)",
          len(data["chapters"][8]["verses"]) == 21
          and [x.get("he_ref") for x in data["chapters"][8]["verses"]]
          == ["8:23"] + [f"9:{n}" for n in range(1, 21)],
          str([x.get("he_ref") for x in data["chapters"][8]["verses"]]))
    x93 = vmap.get((9, 3), {})
    check("9:3 = WLC 9:2 with ketiv/qere לא → ל֖וֹ (he carries qere, he_ref + both notes)",
          x93.get("he_ref") == "9:2"
          and x93.get("ketiv") == "לא" and x93.get("qere") == "ל֖וֹ"
          and "ל֖וֹ" in x93.get("he", "") and "לא" not in x93.get("he", "").replace("ל֖וֹ", "")
          and "케티브" in x93.get("he_note", "") and "WLC 9:2" in x93.get("he_note", ""),
          str(x93)[:260])
    x97 = vmap.get((9, 7), {})
    check("9:7 = WLC 9:6 with the anomalous final-mem ketiv לםרבה → לְמַרְבֵּ֨ה (he carries qere)",
          x97.get("he_ref") == "9:6"
          and x97.get("ketiv") == "לםרבה" and x97.get("qere") == "לְמַרְבֵּ֨ה"
          and x97.get("he", "").startswith("לְמַרְבֵּ֨ה הַמִּשְׂרָ֜ה"),
          str(x97)[:260])
    check("8:22 is the last verse of chapter 8 and 1:1 with WLC 8:22 (no he_ref)",
          "he_ref" not in vmap.get((8, 22), {})
          and vmap.get((8, 22), {}).get("he", "").startswith("וְאֶל־אֶ֖רֶץ יַבִּ֑יט")
          and vmap.get((8, 22), {}).get("he", " "),
          str(vmap.get((8, 22), {}))[:160])
    check("9:6 keeps all four commas (그 이름은 기묘자라, 모사라, 전능하신 하나님이라, 영존하시는 아버지라, 평강의 왕이라 할것임이라)",
          vmap.get((9, 6), {}).get("ko") == '이는 한 아기가 우리에게 났고 한 아들을 우리에게 주신바 되었는데 그 어깨에는 정사를 메었고 그 이름은 기묘자라, 모사라, 전능하신 하나님이라, 영존하시는 아버지라, 평강의 왕이라 할것임이라'
          and vmap.get((9, 6), {}).get("ko", "").count(",") == 4,
          str(vmap.get((9, 6), {}).get("ko")))
    check("9:6 WLC 9:5 is aligned to the KJV numbering (he = WLC 9:5, he_ref '9:5')",
          vmap.get((9, 6), {}).get("he_ref") == "9:5"
          and vmap.get((9, 6), {}).get("he", "").startswith("כִּי־יֶ֣לֶד יֻלַּד־לָ֗נוּ"),
          str(vmap.get((9, 6), {}))[:200])
    x206 = vmap.get((20, 6), {})
    check("20:6 is the last verse of batch 1 (chapter 20 has 6 verses, 1:1 with WLC 20:6)",
          len(data["chapters"][19]["verses"]) == 6
          and "he_ref" not in x206
          and x206.get("ko") == '그 날에 이 해변 거민이 말하기를 우리가 믿던 나라 곧 우리가 앗수르 왕에게서 벗어나기를 바라고 달려가서 도움을 구하던 나라가 이같이 되었은즉 우리가 어찌 능히 피하리요 하리라'
          and x206.get("he", "").endswith(SOF_PASUQ),
          str(x206)[:260])
    check("chapters 1..66: 66 chapter slot counts match (1..20 380 + 21..40 415 + 41..66 494 = 1,289; KRV 1,289)",
          [c["verse_count"] for c in data["chapters"]]
          == [31, 22, 26, 6, 30, 13, 24, 22, 21, 34, 16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
              17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
              29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
              11, 12, 19, 12, 25, 24]
          and [c["ko_count"] for c in data["chapters"]]
          == [31, 22, 26, 6, 30, 13, 24, 22, 21, 34, 16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
              17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
              29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
              11, 12, 19, 12, 25, 24]
          and sum(c["verse_count"] for c in data["chapters"]) == 1289
          and sum(c["ko_count"] for c in data["chapters"]) == 1289,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..66: he_count equals the slot counts (1,289 he slots over 1,291 WLC verses)",
          sum(c["he_count"] for c in data["chapters"]) == 1289,
          f"total {total_he}")
    check("batch 2 (21..40): 415 slots, KRV 415, he 415 over 416 WLC verses; chapter counts 17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31",
          [c["verse_count"] for c in data["chapters"][20:40]]
          == [17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31]
          and [c["ko_count"] for c in data["chapters"][20:40]]
          == [17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31]
          and [c["he_count"] for c in data["chapters"][20:40]]
          == [17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17, 10, 22, 38, 22, 8, 31]
          and sum(c["verse_count"] for c in data["chapters"][20:40]) == 415
          and sum(c["ko_count"] for c in data["chapters"][20:40]) == 415
          and all(c["omitted_ko_verses"] == [] for c in data["chapters"][20:40]),
          f"{[c['verse_count'] for c in data['chapters'][20:]]} / {sum(c['verse_count'] for c in data['chapters'][20:])}")
    check("21..40: only 30:1 carries he_ref ('30:1+30:2'); chapters 21..29 and 31..40 are 1:1 (no he_ref)",
          [(c["chapter"], x["v"]) for c in data["chapters"][20:40] for x in c["verses"] if "he_ref" in x] == [(30, 1)]
          and vmap[(30, 1)]["he_ref"] == "30:1+30:2",
          str([(c["chapter"], x["v"]) for c in data["chapters"][20:40] for x in c["verses"] if "he_ref" in x]))
    check("ketiv/qere verses in Isaiah 1..66 = 49 verses / 53 pairs (1..20 12/12 + 21..40 14/17 + 41..66 23/24 — 23:12·23:13·25:10·26:20(2)·28:15(2)·29:11·30:5·30:32·30:33·32:7·32:15·36:12(2)·37:30·39:2 + 41:23·42:20·42:24·44:17·44:24·45:2·46:11·47:13·49:5·49:6·49:13·52:2·52:5(2)·54:16·55:13·56:10·57:19·60:21·62:3·63:9·65:4·65:7·66:17)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x) == sorted(EXPECTED_QERE.keys())
          and len(EXPECTED_QERE) == 49 and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 53
          and len([r for r in EXPECTED_QERE if 21 <= r[0] <= 40]) == 14
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if 21 <= r[0] <= 40) == 17
          and len([r for r in EXPECTED_QERE if r[0] >= 41]) == 23
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE if r[0] >= 41) == 24,
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check("qere-only verses in Isaiah 1..66: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Isaiah 1..66: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at he_ref (37) ∪ ketiv/qere (49), 2 overlapping (9:3·9:7) = 84 verses, none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()))
          and len([ref for ref, x in vmap.items() if "he_note" in x]) == 84,
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())))[:5]))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Isaiah 1..66 = 37 slots: 7:8 → '7:8+7:9', 9:1 → '8:23', 9:2..9:21 → '9:1'..'9:20', 30:1 → '30:1+30:2', 48:1 → '48:1+48:2', 63:19·64:1 → '63:19', 64:2..12 → '64:1'..'64:11'",
          he_ref_in_data == [(7, 8)] + [(9, v) for v in range(1, 22)] + [(30, 1), (48, 1), (63, 19), (64, 1)]
          + [(64, v) for v in range(2, 13)]
          and vmap[(7, 8)]["he_ref"] == "7:8+7:9"
          and vmap[(9, 1)]["he_ref"] == "8:23"
          and [vmap[(9, v)]["he_ref"] for v in range(2, 22)] == [f"9:{n}" for n in range(1, 21)]
          and vmap[(30, 1)]["he_ref"] == "30:1+30:2"
          and vmap[(48, 1)]["he_ref"] == "48:1+48:2"
          and vmap[(63, 19)]["he_ref"] == "63:19" and vmap[(64, 1)]["he_ref"] == "63:19"
          and [vmap[(64, v)]["he_ref"] for v in range(2, 13)] == [f"64:{n}" for n in range(1, 12)],
          f"{len(he_ref_in_data)}")
    check("no slot drops the 「상동」 lines into ko_omitted entries (7:9 · 30:2 · 48:2 are skipped numbers, not slots)",
          all(x["v"] != 9 for x in data["chapters"][6]["verses"])
          and all(x["v"] != 2 for x in data["chapters"][29]["verses"])
          and all(x["v"] != 2 for x in data["chapters"][47]["verses"])
          and all(not x.get("ko_omitted") for ch in data["chapters"] for x in ch["verses"]),
          str([x["v"] for x in data["chapters"][29]["verses"]])[:80])
    check("complete state: 66/66 chapters, is_partial false, total_chapters 66 in data and index",
          loaded_n == 66 and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 66 and data["book"]["total_chapters"] == 66
          and isa_entries and isa_entries[0].get("is_partial") is False
          and isa_entries[0].get("chapters") == 66,
          f"{loaded_n} / {data['book']}")
    # --- batch 2 spot checks (21..40) ---
    x301 = vmap.get((30, 1), {})
    check("30:1 = WLC 30:1+WLC 30:2 merged (he_ref '30:1+30:2', 2 sof pasuq, 2 maqqef, merged note, Korean ends '죄에 죄를 더하도다')",
          x301.get("he_ref") == "30:1+30:2"
          and x301.get("he", "").count(SOF_PASUQ) == 2
          and x301.get("he", "").count(MAQQEF) == 2
          and "이어 실었습니다" in x301.get("he_note", "")
          and x301.get("ko", "").endswith("죄에 죄를 더하도다")
          and x301.get("he", "").startswith("ה֣וֹי בָּנִ֤ים סֽוֹרְרִים֙")
          and x301.get("he", "").endswith("בְּצֵ֥ל מִצְרָֽיִם׃"),
          str(x301)[:300])
    x303 = vmap.get((30, 3), {})
    check("30:3 is 1:1 with WLC 30:3 after the merged 30:1 (no he_ref; 시작 '그러므로 바로의 세력이')",
          "he_ref" not in x303
          and x303.get("he") == 'וְהָיָ֥ה לָכֶ֛ם מָע֥וֹז פַּרְעֹ֖ה לְבֹ֑שֶׁת וְהֶחָס֥וּת בְּצֵל־מִצְרַ֖יִם לִכְלִמָּֽה׃'
          and x303.get("ko", "").startswith("그러므로 바로의 세력이 너희의 수치가 되며"),
          str(x303)[:240])
    check("chapter 30: 32 slots (1, 3..33), only 30:1 carries he_ref, ketiv/qere at 30:5·30:32·30:33",
          len(data["chapters"][29]["verses"]) == 32
          and [x.get("he_ref") for x in data["chapters"][29]["verses"]]
          == ["30:1+30:2"] + [None] * 31
          and sorted(x["v"] for x in data["chapters"][29]["verses"] if "qere" in x) == [5, 32, 33],
          str([x.get("he_ref") for x in data["chapters"][29]["verses"]])[:80])
    x305 = vmap.get((30, 5), {})
    check("30:5 ketiv/qere הבאיש → הֹבִ֔ישׁ (he carries qere only, Standard WLC ketiv with slash removed)",
          x305.get("ketiv") == "הבאיש" and x305.get("qere") == "הֹבִ֔ישׁ"
          and "הֹבִ֔ישׁ" in x305.get("he", "") and "הבאיש" not in x305.get("he", "").replace("הֹבִ֔ישׁ", ""),
          str(x305)[:220])
    x3032 = vmap.get((30, 32), {})
    check("30:32 ketiv/qere בה (slash removed from ב/ה) → בָּֽם",
          x3032.get("ketiv") == "בה" and x3032.get("qere") == "בָּֽם"
          and "בָּֽם" in x3032.get("he", "") and "בה" not in x3032.get("he", "").replace("בָּֽם", ""),
          str(x3032)[:220])
    x3033 = vmap.get((30, 33), {})
    check("30:33 ketiv/qere הוא → הִ֛יא (he carries qere)",
          x3033.get("ketiv") == "הוא" and x3033.get("qere") == "הִ֛יא"
          and "הִ֛יא" in x3033.get("he", "") and "הוא" not in x3033.get("he", "").replace("הִ֛יא", ""),
          str(x3033)[:220])
    x2620 = vmap.get((26, 20), {})
    check("26:20 two pairs דלתיך→דְּלָתְךָ֖ · יעבור→יַעֲבָר (ketiv 'דלתיך יעבור', qere 'דְּלָתְךָ֖ יַעֲבָר')",
          x2620.get("ketiv") == "דלתיך יעבור" and x2620.get("qere") == "דְּלָתְךָ֖ יַעֲבָר"
          and "דְּלָתְךָ֖" in x2620.get("he", "") and "יַעֲבָר" in x2620.get("he", ""),
          str(x2620)[:240])
    x2815 = vmap.get((28, 15), {})
    check("28:15 two pairs שיט→שׁ֣וֹט · עבר→יַֽעֲבֹר֙ (ketiv 'שיט עבר', qere 'שׁ֣וֹט יַֽעֲבֹר֙')",
          x2815.get("ketiv") == "שיט עבר" and x2815.get("qere") == "שׁ֣וֹט יַֽעֲבֹר֙"
          and "שׁ֣וֹט" in x2815.get("he", "") and "יַֽעֲבֹר֙" in x2815.get("he", ""),
          str(x2815)[:240])
    x3612 = vmap.get((36, 12), {})
    check("36:12 two pairs חראיהם→צוֹאָתָ֗ם · שיניהם→מֵימֵ֥י רַגְלֵיהֶ֖ם",
          x3612.get("ketiv") == "חראיהם שיניהם"
          and x3612.get("qere") == "צוֹאָתָ֗ם מֵימֵ֥י רַגְלֵיהֶ֖ם"
          and "צוֹאָתָ֗ם" in x3612.get("he", "") and "מֵימֵ֥י רַגְלֵיהֶ֖ם" in x3612.get("he", ""),
          str(x3612)[:240])
    check("33:15 keeps all six commas (오직 의롭게 행하는 자, 정직히 말하는 자, 토색한 재물을 가증히 여기는 자, 손을 흔들어 뇌물을 받지 아니하는 자, 귀를 막아 피 흘리려는 꾀를 듣지 아니하는 자, 눈을 감아 악을 보지 아니하는 자,)",
          vmap.get((33, 15), {}).get("ko", "").count(",") == 6
          and vmap.get((33, 15), {}).get("ko", "").endswith("악을 보지 아니하는 자,"),
          str(vmap.get((33, 15), {}).get("ko")))
    check("37:27 keeps all three commas (들의 풀 같이, 푸른 나물 같이, 지붕의 풀 같이, 자라지 못한 곡초 같았었느니라)",
          vmap.get((37, 27), {}).get("ko", "").count(",") == 3
          and "들의 풀 같이, 푸른 나물 같이, 지붕의 풀 같이," in vmap.get((37, 27), {}).get("ko", ""),
          str(vmap.get((37, 27), {}).get("ko")))
    x4031 = vmap.get((40, 31), {})
    check("40:31 is the last verse of batch 2 (chapter 40 has 31 verses, 1:1 with WLC 40:31; 독수리의 날개치며 올라감 같을 것이요)",
          len(data["chapters"][39]["verses"]) == 31
          and "he_ref" not in x4031
          and x4031.get("ko") == '오직 여호와를 앙망하는 자는 새 힘을 얻으리니 독수리의 날개치며 올라감 같을 것이요 달음박질하여도 곤비치 아니하겠고 걸어가도 피곤치 아니하리로다'
          and x4031.get("he") == 'וְקוֹיֵ֤ יְהוָה֙ יַחֲלִ֣יפוּ כֹ֔חַ יַעֲל֥וּ אֵ֖בֶר כַּנְּשָׁרִ֑ים יָר֨וּצוּ֙ וְלֹ֣א יִיגָ֔עוּ יֵלְכ֖וּ וְלֹ֥א יִיעָֽפוּ׃'
          and x4031.get("he", "").endswith(SOF_PASUQ),
          str(x4031)[:260])
    x211 = vmap.get((21, 1), {})
    check("21:1 (batch 2 first verse) = WLC 21:1 1:1 (no he_ref), Korean '해변 광야에 관한 경고라 … 남방 회리바람 같이 몰려 왔도다'",
          "he_ref" not in x211
          and x211.get("ko") == '해변 광야에 관한 경고라 적병이 광야에서, 두려운 땅에서 남방 회리바람 같이 몰려 왔도다'
          and x211.get("he") == 'מַשָּׂ֖א מִדְבַּר־יָ֑ם כְּסוּפ֤וֹת בַּנֶּ֨גֶב֙ לַֽחֲלֹ֔ף מִמִּדְבָּ֣ר בָּ֔א מֵאֶ֖רֶץ נוֹרָאָֽה׃',
          str(x211)[:260])

    # --- batch 3 checks (41..66, completes Isaiah 66/66) ---
    check("batch 3 (41..66): 494 slots, KRV 494, he 494 over 494 WLC verses; chapter counts 29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24",
          [c["verse_count"] for c in data["chapters"][40:]]
          == [29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24]
          and [c["ko_count"] for c in data["chapters"][40:]]
          == [29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24]
          and [c["he_count"] for c in data["chapters"][40:]]
          == [29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17, 13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24]
          and sum(c["verse_count"] for c in data["chapters"][40:]) == 494
          and sum(c["ko_count"] for c in data["chapters"][40:]) == 494
          and all(c["omitted_ko_verses"] == [] for c in data["chapters"][40:]),
          f"{[c['verse_count'] for c in data['chapters'][40:]]} / {sum(c['verse_count'] for c in data['chapters'][40:])}")
    check("41..66: he_ref only at 48:1 ('48:1+48:2'), 63:19·64:1 ('63:19') and 64:2..12 ('64:1'..'64:11'); chapters 41..47, 49..62, 65..66 are 1:1 (no he_ref)",
          [(c["chapter"], x["v"], x["he_ref"]) for c in data["chapters"][40:] for x in c["verses"] if "he_ref" in x]
          == [(48, 1, "48:1+48:2"), (63, 19, "63:19"), (64, 1, "63:19")]
          + [(64, v, f"64:{v - 1}") for v in range(2, 13)],
          str([(c["chapter"], x["v"], x["he_ref"]) for c in data["chapters"][40:] for x in c["verses"] if "he_ref" in x]))
    x481 = vmap.get((48, 1), {})
    check("48:1 = WLC 48:1+48:2 merged (he_ref '48:1+48:2', 2 sof pasuq, merged note, Korean ends '너희는 이를 들을지어다')",
          x481.get("he_ref") == "48:1+48:2"
          and x481.get("he", "").count(SOF_PASUQ) == 2
          and "이어 실었습니다" in x481.get("he_note", "")
          and "개역한글 48:1 = 히브리어 WLC 48:1+48:2" in x481.get("he_note", "")
          and x481.get("ko", "").endswith("너희는 이를 들을지어다")
          and x481.get("he", "").startswith("שִׁמְעוּ־זֹ֣את בֵּֽית־יַעֲקֹ֗ב")
          and x481.get("he", "").endswith("יְהוָ֥ה צְבָא֖וֹת שְׁמֽוֹ׃"),
          str(x481)[:300])
    x483 = vmap.get((48, 3), {})
    check("48:3 is 1:1 with WLC 48:3 after the merged 48:1 (no he_ref; 시작 '여호와께서 가라사대 내가 옛적에 장래사를 고하였고')",
          "he_ref" not in x483
          and x483.get("he") == 'הָרִֽאשֹׁנוֹת֙ מֵאָ֣ז הִגַּ֔דְתִּי וּמִפִּ֥י יָצְא֖וּ וְאַשְׁמִיעֵ֑ם פִּתְאֹ֥ם עָשִׂ֖יתִי וַתָּבֹֽאנָה׃'
          and x483.get("ko", "").startswith("여호와께서 가라사대 내가 옛적에 장래사를 고하였고"),
          str(x483)[:240])
    check("chapter 48: 21 slots (1, 3..22), only 48:1 carries he_ref",
          len(data["chapters"][47]["verses"]) == 21
          and [x.get("he_ref") for x in data["chapters"][47]["verses"]] == ["48:1+48:2"] + [None] * 20,
          str([x.get("he_ref") for x in data["chapters"][47]["verses"]])[:80])
    x6319 = vmap.get((63, 19), {})
    check("63:19 = first half of split WLC 63:19 (he_ref '63:19', 앞부분 note, no sof pasuq — the only such slot — starts 'הָיִ֗ינוּ', ends 'עֲלֵיהֶ֑ם')",
          x6319.get("he_ref") == "63:19"
          and "앞부분" in x6319.get("he_note", "")
          and "개역한글 63:19 = 히브리어 WLC 63:19" in x6319.get("he_note", "")
          and not x6319.get("he", "").endswith(SOF_PASUQ)
          and SOF_PASUQ not in x6319.get("he", "")
          and x6319.get("he", "").startswith("הָיִ֗ינוּ מֵֽעוֹלָם֙")
          and x6319.get("he", "").endswith("עֲלֵיהֶ֑ם")
          and x6319.get("ko", "") == "우리는 주의 다스림을 받지 못하는 자 같으며 주의 이름으로 칭함을 받지 못하는 자 같이 되었나이다",
          str(x6319)[:300])
    x641 = vmap.get((64, 1), {})
    check("64:1 = second half of split WLC 63:19 (he_ref '63:19', 뒷부분 note, ends with sof pasuq, 'לוּא־קָרַ֤עְתָּ … נָזֹֽלּוּ׃')",
          x641.get("he_ref") == "63:19"
          and "뒷부분" in x641.get("he_note", "")
          and "개역한글 64:1 = 히브리어 WLC 63:19" in x641.get("he_note", "")
          and x641.get("he", "").endswith(SOF_PASUQ)
          and x641.get("he") == 'לוּא־קָרַ֤עְתָּ שָׁמַ֨יִם֙ יָרַ֔דְתָּ מִפָּנֶ֖יךָ הָרִ֥ים נָזֹֽלּוּ׃'
          and x641.get("ko", "") == "원컨대 주는 하늘을 가르고 강림하시고 주의 앞에서 산들로 진동하기를",
          str(x641)[:300])
    x642 = vmap.get((64, 2), {})
    check("64:2 = WLC 64:1 (he_ref '64:1'; KJV:Isa.64.2 heads WLC 64:1) and 64:12 = WLC 64:11 (he_ref '64:11'; KJV:Isa.64.12)",
          x642.get("he_ref") == "64:1"
          and x642.get("he", "").startswith("כִּקְדֹ֧חַ אֵ֣שׁ")
          and vmap.get((64, 12), {}).get("he_ref") == "64:11"
          and vmap.get((64, 12), {}).get("he", "").startswith("הַעַל־אֵ֥לֶּה תִתְאַפַּ֖ק"),
          str(x642)[:200])
    check("chapter 64: 12 slots, slots 1..12 carry he_ref ('63:19' then '64:1'..'64:11')",
          len(data["chapters"][63]["verses"]) == 12
          and [x.get("he_ref") for x in data["chapters"][63]["verses"]]
          == ["63:19"] + [f"64:{n}" for n in range(1, 12)],
          str([x.get("he_ref") for x in data["chapters"][63]["verses"]]))
    if wlc_src is not None:
        check("63:19 + ' ' + 64:1 rejoin to the whole WLC 63:19 source verse",
              x6319.get("he", "") + " " + x641.get("he", "") == wlc_src.get((63, 19)),
              (x6319.get("he", "") + " " + x641.get("he", ""))[-60:])
    else:
        check("63:19 and 64:1 are the two halves of WLC 63:19 (no overlap, 64:1 ends with sof pasuq)",
              x6319.get("he", "").endswith("עֲלֵיהֶ֑ם") and x641.get("he", "").startswith("לוּא־קָרַ֤עְתָּ")
              and SOF_PASUQ not in x6319.get("he", "") and x641.get("he", "").endswith(SOF_PASUQ),
              str(x6319.get("he", ""))[-30:])
    x4414 = vmap.get((44, 14), {})
    check("44:14 keeps the small-letter word אֹ֖רֶן (WLC x-small nun ן inside the word) verbatim in the reading text",
          "נָטַ֥ע אֹ֖רֶן וְגֶ֥שֶׁם יְגַדֵּֽל׃" in x4414.get("he", ""),
          str(x4414.get("he", ""))[-70:])
    x449 = vmap.get((44, 9), {})
    _w449 = [w for w in x449.get("he", "").split(" ") if PUNCTUM in w or "\u05C5" in w]
    check("44:9 keeps the puncta extraordinaria word הֵׄ֗מָּׄהׄ verbatim (3 × U+05C4, no U+05C5)",
          len(_w449) == 1 and _w449[0] == "הֵׄ֗מָּׄהׄ"
          and _w449[0].count(PUNCTUM) == 3 and "\u05C5" not in _w449[0]
          and x449.get("he", "").count(PUNCTUM) == 3,
          str(_w449))
    x525 = vmap.get((52, 5), {})
    check("52:5 two ketiv/qere pairs מי לי→מַה־לִּי · משלו→מֹשְׁלָ֤יו; the ketiv maqqef (subType x-ketiv) is not in the reading text ('וְעַתָּ֤ה מַה־לִּי־פֹה֙')",
          x525.get("ketiv") == "מי לי משלו" and x525.get("qere") == "מַה־לִּי מֹשְׁלָ֤יו"
          and x525.get("he", "").startswith("וְעַתָּ֤ה מַה־לִּי־פֹה֙")
          and "וְעַתָּ֤ה־מַה" not in x525.get("he", "")
          and "מַה־לִּי" in x525.get("he", "") and "מֹשְׁלָ֤יו" in x525.get("he", ""),
          str(x525)[:280])
    check("41..66 ketiv/qere 23 verses / 24 pairs; 41:23 ונרא→וְנִרְאֶ֥ה · 66:17 אחד→אַחַת֙ spot values",
          sorted(r for r, x in vmap.items() if r[0] >= 41 and "ketiv" in x and "qere" in x)
          == sorted(r for r in EXPECTED_QERE if r[0] >= 41)
          and vmap.get((41, 23), {}).get("ketiv") == "ונרא" and vmap.get((41, 23), {}).get("qere") == "וְנִרְאֶ֥ה"
          and vmap.get((66, 17), {}).get("ketiv") == "אחד" and vmap.get((66, 17), {}).get("qere") == "אַחַת֙",
          str(sorted(r for r, x in vmap.items() if r[0] >= 41 and "ketiv" in x)))
    x411 = vmap.get((41, 1), {})
    check("41:1 (batch 3 first verse) = WLC 41:1 1:1 (no he_ref), Korean '섬들아 내 앞에 잠잠하라 … 서로 변론하자'",
          "he_ref" not in x411
          and x411.get("ko") == "섬들아 내 앞에 잠잠하라 민족들아 힘을 새롭게 하라 가까이 나아오라 그리하고 말하라 우리가 가까이 하여 서로 변론하자"
          and x411.get("he") == 'הַחֲרִ֤ישׁוּ אֵלַי֙ אִיִּ֔ים וּלְאֻמִּ֖ים יַחֲלִ֣יפוּ כֹ֑חַ יִגְּשׁוּ֙ אָ֣ז יְדַבֵּ֔רוּ יַחְדָּ֖ו לַמִּשְׁפָּ֥ט נִקְרָֽבָה׃',
          str(x411)[:260])
    x6624 = vmap.get((66, 24), {})
    check("66:24 is the last verse of Isaiah (chapter 66 has 24 verses, 1:1 with WLC 66:24; '그 벌레가 죽지 아니하며 그 불이 꺼지지 아니하여')",
          len(data["chapters"][65]["verses"]) == 24
          and "he_ref" not in x6624
          and x6624.get("ko") == "그들이 나가서 내게 패역한 자들의 시체들을 볼 것이라 그 벌레가 죽지 아니하며 그 불이 꺼지지 아니하여 모든 혈육에게 가증함이 되리라"
          and x6624.get("he") == 'וְיָצְא֣וּ וְרָא֔וּ בְּפִגְרֵי֙ הָאֲנָשִׁ֔ים הַפֹּשְׁעִ֖ים בִּ֑י כִּ֣י תוֹלַעְתָּ֞ם לֹ֣א תָמ֗וּת וְאִשָּׁם֙ לֹ֣א תִכְבֶּ֔ה וְהָי֥וּ דֵרָא֖וֹן לְכָל־בָּשָֽׂר׃'
          and x6624.get("he", "").endswith(SOF_PASUQ),
          str(x6624)[:260])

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
