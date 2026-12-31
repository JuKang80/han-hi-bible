#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/ezk.json (에스겔 / Ezekiel) — full book, chapters 1..48 (complete).

Sources (twenty-sixth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Ezek.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language text (레닌그라드 사본 기반 원문), NOT a
               translation, so no "번역본" badge (unlike the NT Delitzsch books).

Layout
  * Ezekiel is a 48-chapter Old Testament book, added in 3 batches: batch 1 =
    chapters 1..20 (480 verse slots), batch 2 = chapters 1..40 (1,060 slots),
    batch 3 = chapters 1..48 (1,271 slots — complete, is_partial false).
    `--upto 20`, `--upto 40` and `--upto 48` are the batch boundaries
    (ALLOWED_UPTO = (20, 40, 48); default 48).
  * Versification (slot key = 개역한글 chapter:verse; he_ref when the slot is not 1:1):
      - chapters 1..19: 1:1 with WLC 4.20 Ezek.xml.
      - chapter 20→21 boundary: WLC 20 has 44 verses, WLC 21 has 37.
        개역한글 20:1..44 = WLC 20:1..44 (1:1);
        개역한글 20:45..49 = WLC 21:1..5 (WLC 21:1..5 carry the KJV markers
        KJV:Ezek.20.45..KJV:Ezek.20.49; he_ref "21:1".."21:5");
        개역한글 21:1..32 = WLC 21:6..37 (WLC 21:6..37 carry KJV:Ezek.21.1..
        KJV:Ezek.21.32; he_ref "21:6".."21:37").
      - chapters 22..23: 1:1 with WLC.
      - chapter 24: 개역한글 prints 24:5 as 「상동」 (pinned sqlite has 26 rows:
        1..4, 6..27; KLCCL prints 24:5 as "[4절과 같음]"). 개역한글 24:4 carries
        KJV 24:4+24:5 = WLC 24:4+24:5 → slot 24:4 = WLC 24:4+24:5 (he_ref
        "24:4+24:5", two sof pasuq), slot 24:5 is not a slot; 24:1..3 and
        24:6..27 are 1:1.
      - chapter 25: 개역한글 prints 25:3 as 「상동」 (pinned sqlite has 16 rows:
        1, 2, 4..17; KLCCL prints KJV 25:2 and 25:3 as two verses whose joined
        text is 개역한글 25:2). 개역한글 25:2 carries KJV 25:2+25:3 = WLC
        25:2+25:3 → slot 25:2 = WLC 25:2+25:3 (he_ref "25:2+25:3", two sof
        pasuq), slot 25:3 is not a slot; 25:1 and 25:4..17 are 1:1.
      - chapters 26..48: 1:1 with WLC.
    Full book (1..48) = 1,271 slots / 1,271 KRV rows / 1,273 WLC verses used
    (WLC 1..48 = 1,273 verses, every one used once: two merged slots 24:4 and
    25:2 take 2 verses each). 39 he_ref slots in 1..48: 20:45..49 (5) · 21:1..32
    (32) · 24:4 · 25:2. No ko_omitted slot, no he_omitted.
  * Ketiv/qere (slot key = 개역한글 chapter:verse; the WLC verse is the same in
    the whole book except WLC 21:28 = slot 21:23): 98 verses / 133 pairs in
    1..48 (1..20: 31/38, 21..40: 44/69, 41..48: 23/26) — listed in EXPECTED_QERE.
    The reading text `he` carries the qere; ketiv, qere and he_note stay on the
    verse. One ketiv-only verse in 41..48: WLC 48:16 (empty qere reading — the
    ketiv חמש stays in `he` unpointed, `ketiv` and `he_note` only, no `qere`).
    No qere-only verse anywhere in 1..48.
  * WLC marks (parsed reading text): every slot ends with sof pasuq except
    WLC 33:20 = slot 33:20 (the whole book's only verse without sof pasuq in
    the source — 1,270/1,271 slots). paseq 121 slots / 136 marks in 1..48
    (1..20: 38/41; 21..40: 47/54; 41..48: 36/41, by chapter 10, 4, 2, 0, 1, 0,
    4, 15 — 41:16 · 42:13 · 47:12 carry two each and 48:21 carries three);
    maqqef 1,039 slots / 2,352 marks in 1..48 (1..20: 398/916; 21..40: 472/1,016;
    41..48: 169/420, by chapter 18, 16, 21, 28, 19, 17, 21, 29).
    Special marks: puncta extraordinaria (U+05C4/U+05C5) at WLC 41:20
    (5 × U+05C4) and WLC 46:22 (7 × U+05C4) — the book's only two, both U+05C4
    (no U+05C5). No reversed nun (U+05C6), no large letter, no small letter,
    no suspended letter anywhere in Ezek.xml (seg types are only x-maqqef ·
    x-sof-pasuq · x-paseq · x-pe · x-samekh; ketiv words are <w type="x-ketiv">).
    x-pe 71 and x-samekh 113 over the used WLC verses 1..48 (41..48: x-pe 4,
    x-samekh 11) are paragraph markers (not verse text) — skipped.
  * WLC `<note>` over the used WLC verses 1..48: 211 = 134 variant + 40
    editorial (n="1" 13 · "c" 6 · "q" 8 · "v" 3 · "a" 3 · "k" 2 · "n" 2 ·
    "4" 2 · "p" 1) + 37 KJV cross-reference notes (WLC 21:1..5
    KJV:Ezek.20.45..20.49 · WLC 21:6..37 KJV:Ezek.21.1..21.32 — all
    verse-initial, no mid-verse KJV marker split). 41..48: 36 = 27 variant +
    9 editorial (n="q" 3 · "4" 2 · "n" 2 · "k" 1 · "1" 1) + 0 KJV.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). 1..48: commas in 26 verses (38 commas: 1..20 ten
    verses 19 commas; 21..40 fifteen verses 17 commas; 41..48 one verse — 43:7
    carries two); parentheses in 4 verses — 20:29 · 41:16 · 43:13 · 45:14.
    No square bracket, period, ellipsis, 낫표 or `셀라` in 1..48.
  * data/index.json is updated for the EZK entry only; the GEN .. LAM entries
    (first twenty-five OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. EZK is placed after LAM and before the New Testament
    entries so the book list stays in canonical Bible order (53 entries = OT 26 +
    NT 27; all 53 books complete, no partial book).

Usage (full book — chapters 1..48, complete, is_partial false):
  python3 scripts/build_ezk_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Ezek.xml --upto 48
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

EXPECTED_WLC_COMMIT = "2408955b1f3a1ea8acfdf5f51155674917e491b0"
EXPECTED_WLC_EZK_SHA256 = "90bf8adfa66b2f6695c702263fe668755c99c6afc386202c12de4f704f5d4e46"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "EZK"
BOOK_SLUG = "ezk"
BOOK_NAME = "에스겔"
BOOK_NAME_EN = "Ezekiel"
OSIS_BOOK_ID = "Ezek"
TOTAL_CHAPTERS = 48
# Ezekiel is added in batches: batch 1 = chapters 1..20 (480 slots), batch 2 =
# chapters 1..40 (1,060 slots), batch 3 = chapters 1..48 (1,271 slots — the
# complete book, is_partial false).
BATCH_CHAPTERS = 48
ALLOWED_UPTO = (20, 40, 48)
EXPECTED_WLC_VERSES = 1273
EXPECTED_KRV_VERSES = 1271
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Ezekiel 1..48: none — every slot has its KRV row (no ko_omitted); the two
# 「상동」 printed numbers (24:5, 25:3) are skipped numbers, not slots.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# WLC Ezek.xml chapter verse counts (WLC numbering, all 48 chapters, 1273 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    28, 10, 27, 17, 17, 14, 27, 18, 11, 22,
    25, 28, 23, 23, 8, 63, 24, 32, 14, 44,
    37, 31, 49, 27, 17, 21, 36, 26, 21, 26,
    18, 32, 33, 31, 15, 38, 28, 23, 29, 49,
    26, 20, 27, 31, 25, 24, 23, 35,
]
# 개역한글(1961) chapter verse counts (pinned sqlite, all 48 chapters, 1271 rows;
# ch20 49 vs WLC 44 · ch21 32 vs WLC 37 — the 20→21 and 21:1→21:6 shifts mapped
# in wlc_parts_for; ch24 26 vs WLC 27 (prints 24:5 「상동」) and ch25 16 vs WLC
# 17 (prints 25:3 「상동」) are 「상동」 skips mapped in wlc_parts_for).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    28, 10, 27, 17, 17, 14, 27, 18, 11, 22,
    25, 28, 23, 23, 8, 63, 24, 32, 14, 49,
    32, 31, 49, 26, 16, 21, 36, 26, 21, 26,
    18, 32, 33, 31, 15, 38, 28, 23, 29, 49,
    26, 20, 27, 31, 25, 24, 23, 35,
]
# 개역한글(1961) verse numbers that are not slots: chapter 24 prints 24:5 as
# 「상동」 (pinned sqlite has 26 rows: 1..4, 6..27; KLCCL prints 24:5 as
# "[4절과 같음]") and chapter 25 prints 25:3 as 「상동」 (16 rows: 1, 2, 4..17).
# KRV 24:4 carries KJV 24:4+24:5 = WLC 24:4+24:5 and KRV 25:2 carries KJV
# 25:2+25:3 = WLC 25:2+25:3 (MERGED_VERSE_SLOTS), so every other slot is 1:1.
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {24: (5,), 25: (3,)}
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips 「상동」)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# WLC 4.20 Ezek.xml verses (whole book) that do not end with sof pasuq in the
# source: 33:20 only (batch 2 — slot 33:20 has no sof pasuq in the source).
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = [(33, 20)]

# Merged slots (slot = WLC part list): 개역한글 carries two KJV verses in one
# printed verse (the next printed number is 「상동」).
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    # KRV 24:4 carries KJV 24:4+24:5 = WLC 24:4+24:5; KRV 24:5 is 「상동」 (no row).
    (24, 4): ((24, 4), (24, 5)),
    # KRV 25:2 carries KJV 25:2+25:3 = WLC 25:2+25:3; KRV 25:3 is 「상동」 (no row).
    (25, 2): ((25, 2), (25, 3)),
}


def expected_wlc_extra_used(upto: int) -> set[tuple[int, int]]:
    """WLC verses outside chapters 1..upto that the slot mapping still uses."""
    if upto < 21:
        # 개역한글 20:45..49 = WLC 21:1..5 (KJV:Ezek.20.45..20.49).
        return {(21, n) for n in range(1, 6)}
    return set()


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s).

    Chapters 1..19 are aligned 1:1 with WLC. At the chapter 20→21 boundary
    개역한글 20:1..44 = WLC 20:1..44 and 개역한글 20:45..49 = WLC 21:1..5
    (WLC 21:1..5 carry KJV:Ezek.20.45..20.49); 개역한글 21:1..32 = WLC 21:6..37
    (WLC 21:6..37 carry KJV:Ezek.21.1..21.32). Chapters 22..23 are 1:1.
    Chapter 24: slot 24:4 = WLC 24:4+24:5 (KRV 24:5 「상동」), 24:1..3 and
    24:6..27 are 1:1. Chapter 25: slot 25:2 = WLC 25:2+25:3 (KRV 25:3 「상동」),
    25:1 and 25:4..17 are 1:1. Chapters 26..48 are 1:1 with WLC.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Ezekiel (chapters 1..{TOTAL_CHAPTERS})")
    if ch <= 19:
        return ((ch, v),)
    if ch == 20:
        if v <= 44:
            return ((20, v),)
        return ((21, v - 44),)
    if ch == 21:
        if v > 32:
            fail(f"slot 21:{v} is outside the 개역한글 chapter 21 (32 slots)")
        return ((21, v + 5),)
    if (ch, v) in MERGED_VERSE_SLOTS:
        return MERGED_VERSE_SLOTS[(ch, v)]
    if ch <= 23 or 24 <= ch <= TOTAL_CHAPTERS:
        return ((ch, v),)
    fail(f"chapter {ch} is not mapped (chapters 1..{TOTAL_CHAPTERS} only)")


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:4' or '24:4+24:5' (joined)."""
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# WLC verse (2-tuple) → slots that use it (1:1 — one slot per WLC verse,
# except the two merged slots 24:4 and 25:2 which take two WLC verses each).
WLC_TO_SLOTS: dict[tuple[int, int], list[tuple[int, int]]] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        for _p in wlc_parts_for(_ch, _v):
            _ref = (_p[0], _p[1])
            _slot = (_ch, _v)
            if _slot not in WLC_TO_SLOTS.setdefault(_ref, []):
                WLC_TO_SLOTS[_ref].append(_slot)

# Verse-number differences (slot -> WLC ref): the full book has 39 he_ref slots
# — 20:45..49 = WLC 21:1..5 (5) · 21:1..32 = WLC 21:6..37 (32) · 24:4 = WLC
# 24:4+24:5 · 25:2 = WLC 25:2+25:3. Everything else in 1..48 (41..48 included)
# is 1:1, so batch 3 adds no he_ref.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if _parts != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# WLC KJV cross-reference notes (WLC 절 -> 주석 문자열) — 37 notes, all in WLC 21:
# WLC 21:1..5 KJV:Ezek.20.45..20.49 (the 20→21 boundary slots 20:45..49) and
# WLC 21:6..37 KJV:Ezek.21.1..21.32 (the slots 21:1..32).
EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {
    (21, n): f"KJV:Ezek.20.{n + 44}" for n in range(1, 6)
}
for _n in range(1, 33):
    EXPECTED_KJV_NOTES[(21, _n + 5)] = f"KJV:Ezek.21.{_n}"
# WLC <note> stats over the WLC verses used by the loaded batch:
# upto -> (total, variant, KJV, editorial, exegesis).
#   20 = WLC 1..20 (51) + WLC 21:1..5 (5 KJV) = 56 = 38 variant + 13 editorial + 5 KJV
#   40 = WLC 1..40 = 175 = 107 variant + 31 editorial + 37 KJV (21..40 adds 69
#        variant + 18 editorial (n="1" 7 · "c" 5 · "q" 4 · "a" 1 · "p" 1) + 32 KJV)
#   48 = WLC 1..48 = 211 = 134 variant + 40 editorial + 37 KJV (41..48 adds 27
#        variant + 9 editorial (n="q" 3 · "4" 2 · "n" 2 · "k" 1 · "1" 1) + 0 KJV)
EXPECTED_NOTE_STATS: dict[int, tuple[int, int, int, int, int]] = {
    20: (56, 38, 5, 13, 0),
    40: (175, 107, 37, 31, 0),
    48: (211, 134, 37, 40, 0),
}

# Ketiv/qere pairs (slot key = 개역한글 chapter:verse; the WLC verse is the same
# verse in 1..40 except WLC 21:28 = slot 21:23; the merged slots 24:4 and 25:2
# carry no ketiv/qere):
# (chapter, verse) -> [(ketiv, qere), ...]. Batch 1: 31 verses / 38 pairs —
# 9:5 · 16:13 · 16:31 · 16:43 · 16:51 have two pairs each, 16:53 has three.
# Batch 2 (21..40): 44 verses / 69 pairs — 23:43 · 36:13 · 36:14 · 37:16 ·
# 40:24 · 40:31 have two pairs each, 40:21 · 40:26 · 40:34 · 40:36 · 40:37 three,
# 40:22 · 40:29 · 40:33 four each. Cumulative 1..40: 75 verses / 107 pairs.
# Batch 3 (41..48): 23 verses / 26 pairs — 42:9 · 43:11 · 44:24 have two pairs
# each. Cumulative 1..48: 98 verses / 133 pairs. No qere-only verse; one
# ketiv-only verse (WLC 48:16, EXPECTED_KETIV_ONLY).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 8): [("וידו", "וִידֵ֣י")],
    (3, 15): [("ואשר", "וָֽאֵשֵׁ֔ב")],
    (4, 6): [("הימיני", "הַיְמָנִי֙")],
    (4, 15): [("צפועי", "צְפִיעֵ֣י")],
    (6, 3): [("ולגאית", "וְלַגֵּאָי֗וֹת")],
    (7, 2): [("ארבעת", "אַרְבַּ֖ע")],
    (7, 21): [("וחללה", "וְחִלְּלֽוּהוּ")],
    (8, 6): [("מהם", "מָ֣ה הֵ֣ם")],
    (9, 4): [("אלו", "אֵלָ֔יו")],
    (9, 5): [("על", "אַל"), ("עיניכם", "עֵינְכֶ֖ם")],
    (9, 11): [("כאשר", "כְּכֹ֖ל אֲשֶׁ֥ר")],
    (12, 14): [("עזרה", "עֶזְר֛וֹ")],
    (14, 4): [("בה", "בָ֖א")],
    (14, 14): [("דנאל", "דָּנִיֵּ֣אל")],
    (14, 20): [("דנאל", "דָּנִיֵּ֣אל")],
    (16, 13): [("ששי", "שֵׁ֤שׁ"), ("אכלתי", "אָכָ֑לְתְּ")],
    (16, 18): [("נתתי", "נָתַ֖תְּ")],
    (16, 20): [("מתזנתך", "מִתַּזְנוּתָֽיִךְ")],
    (16, 22): [("זכרתי", "זָכַ֖רְתְּ")],
    (16, 25): [("תזנתך", "תַּזְנוּתָֽיִךְ")],
    (16, 31): [("עשיתי", "עָשִׂ֖ית"), ("הייתי", "הָיִ֥ית")],
    (16, 43): [("זכרתי", "זָכַרְתְּ֙"), ("עשיתי", "עָשִׂית֙")],
    (16, 47): [("עשיתי", "עָשִׂ֑ית")],
    (16, 51): [("אחותך", "אֲחוֹתַ֔יִךְ"), ("עשיתי", "עָשִֽׂית")],
    (16, 53): [("שבית", "שְׁב֤וּת"), ("שבית", "שְׁב֥וּת"), ("ושבית", "וּשְׁב֥וּת")],
    (16, 59): [("ועשית", "וְעָשִׂ֥יתִי")],
    (17, 21): [("מברחו", "מִבְרָחָ֤יו")],
    (18, 20): [("רשע", "הָרָשָׁ֖ע")],
    (18, 21): [("חטאתו", "חַטֹּאתָיו֙")],
    (18, 24): [("צדקתו", "צִדְקֹתָ֤יו")],
    (18, 28): [("וישוב", "וַיָּ֔שָׁב")],
    # ---- batch 2: 21..40 (44 verses / 69 pairs) ----
    (21, 23): [("כקסום", "כִּקְסָם")],
    (22, 18): [("לסוג", "לְסִ֑יג")],
    (23, 14): [("כשדיים", "כַשְׂדִּ֔ים")],
    (23, 16): [("ותעגב", "וַתַּעְגְּבָ֥ה")],
    (23, 42): [("סובאים", "סָבָאִ֖ים")],
    (23, 43): [("עת", "עַתָּ֛ה"), ("יזנה", "יִזְנ֥וּ")],
    (24, 2): [("כתוב", "כְּתָב")],
    (25, 7): [("לבג", "לְבַז֙")],
    (25, 9): [("וקריתמה", "וְקִרְיָתָֽיְמָה")],
    (27, 3): [("הישבתי", "הַיֹּשֶׁ֨בֶת֙")],
    (27, 6): [("כתים", "כִּתִּיִּֽים")],
    (27, 15): [("והובנים", "וְהָבְנִ֔ים")],
    (28, 3): [("מדנאל", "מִדָּֽנִיֵּ֑אל")],
    (29, 4): [("חחיים", "חַחִים֙")],
    (29, 7): [("בכפך", "בַכַּף֙")],
    (30, 16): [("תחיל", "תָּחוּל֙")],
    (31, 5): [("פארתו", "פֹארֹתָ֛יו")],
    (32, 31): [("המונה", "הֲמוֹנ֑וֹ")],
    (32, 32): [("חתיתו", "חִתִּיתִ֖י")],
    (33, 13): [("צדקתו", "צִדְקֹתָיו֙")],
    (33, 16): [("חטאתו", "חַטֹּאתָיו֙")],
    (35, 9): [("תישבנה", "תָשֹׁ֑בְנָה")],
    (35, 12): [("שממה", "שָׁמֵ֑מוּ")],
    (36, 13): [("אתי", "אָ֑תְּ"), ("גויך", "גּוֹיַ֖יִךְ")],
    (36, 14): [("וגויך", "וְגוֹיַ֖יִךְ"), ("תכשלי", "תְשַׁכְּלִי")],
    (36, 15): [("וגויך", "וְגוֹיַ֨יִךְ֙")],
    (37, 16): [("חברו", "חֲבֵרָ֑יו"), ("חברו", "חֲבֵרָֽיו")],
    (37, 19): [("חברו", "חֲבֵרָ֑יו")],
    (37, 22): [("יהיה", "יִֽהְיוּ")],
    (39, 25): [("שבית", "שְׁב֣וּת")],
    (40, 6): [("במעלותו", "בְּמַֽעֲלוֹתָ֑יו")],
    (40, 9): [("ואילו", "וְאֵילָ֖יו")],
    (40, 15): [("היאתון", "הָֽאִית֔וֹן")],
    (40, 21): [("ותאו", "וְתָאָ֗יו"), ("ואילו", "וְאֵילָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙")],
    (40, 22): [("וחלונו", "וְחַלּוֹנָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ותמרו", "וְתִ֣מֹרָ֔יו"), ("ואילמו", "וְאֵֽילַמָּ֖יו")],
    (40, 24): [("אילו", "אֵילָיו֙"), ("ואילמו", "וְאֵ֣ילַמָּ֔יו")],
    (40, 25): [("ולאילמו", "וּלְאֵֽילַמָּיו֙")],
    (40, 26): [("עלותו", "עֹֽלוֹתָ֔יו"), ("ואלמו", "וְאֵֽלַמָּ֖יו"), ("אילו", "אֵילָֽיו")],
    (40, 29): [("ותאו", "וְתָאָ֞יו"), ("ואילו", "וְאֵילָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ולאלמו", "וּלְאֵלַמָּ֖יו")],
    (40, 31): [("אילו", "אֵילָ֑יו"), ("מעלו", "מַעֲלָֽיו")],
    (40, 33): [("ותאו", "וְתָאָ֞יו"), ("ואלו", "וְאֵלָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ולאלמו", "וּלְאֵלַמָּ֖יו")],
    (40, 34): [("ואלמו", "וְאֵלַמָּ֗יו"), ("אלו", "אֵלָ֖יו"), ("מעלו", "מַעֲלָֽיו")],
    (40, 36): [("תאו", "תָּאָיו֙"), ("אלו", "אֵלָ֣יו"), ("ואלמו", "וְאֵֽלַמָּ֔יו")],
    (40, 37): [("ואילו", "וְאֵילָ֗יו"), ("אילו", "אֵילָ֖יו"), ("מעלו", "מַעֲלָֽיו")],
    # ---- batch 3: 41..48 (23 verses / 26 pairs) ----
    (41, 8): [("מיסדות", "מוּסְד֤וֹת")],
    (41, 15): [("ואתוקיהא", "וְאַתִּיקֶ֛יהָא")],
    (42, 9): [("ומתחתה לשכות", "וּמִתַּ֖חַת הַלְּשָׁכ֣וֹת"), ("המבוא", "הַמֵּבִיא֙")],
    (42, 14): [("ילבשו", "וְלָבְשׁוּ֙")],
    (42, 16): [("אמות", "מֵא֥וֹת")],
    (43, 11): [("צורתי", "צ֨וּרֹתָ֤יו"), ("תורתו", "תּוֹרֹתָיו֙")],
    (43, 16): [("והאראיל", "וְהָאֲרִיאֵ֗ל")],
    (43, 26): [("ידו", "יָדָֽיו")],
    (44, 5): [("תורתו", "תּֽוֹרֹתָ֑יו")],
    (44, 24): [("לשפט", "לְמִשְׁפָּ֔ט"), ("ושפטהו", "יִשְׁפְּט֑וּהוּ")],
    (45, 3): [("חמש", "חֲמִשָּׁ֤ה")],
    (45, 5): [("יהיה", "וְֽהָיָ֡ה")],
    (46, 9): [("יצאו", "יֵצֵֽא")],
    (46, 15): [("ועשו", "יַעֲשׂ֨וּ")],
    (46, 19): [("בירכתם", "בַּיַּרְכָתַ֖יִם")],
    (47, 8): [("ונרפאו", "וְנִרְפּ֥וּ")],
    (47, 10): [("יעמדו", "עָמְד֨וּ")],
    (47, 11): [("בצאתו", "בִּצֹּאתָ֧יו")],
    (47, 12): [("והיו", "וְהָיָ֤ה")],
    (48, 14): [("יעבור", "יַעֲבִ֖יר")],
    (48, 15): [("בתוכה", "בְּתוֹכֽוֹ")],
    (48, 18): [("תבואתה", "תְבֽוּאָתוֹ֙")],
    (48, 21): [("בתוכה", "בְּתוֹכֽוֹ")],
}
# Verses with a qere reading but no ketiv word (reading text only, no fields).
EXPECTED_QERE_ONLY: list[tuple[int, int]] = []
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`).
# Batch 3 has one: WLC 48:16 — <rdg type="x-qere"/> is empty, so the ketiv word
# חמש stays in `he` unpointed and the verse carries `ketiv` + `he_note` only.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {
    (48, 16): "חמש",
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"

# Prohibited edition names are stored as code points so that this source file
# itself never contains them as literal strings (repo-wide grep stays clean).
FORBIDDEN_CODEPOINTS = [
    [0xAC1C, 0xC5ED, 0xAC1C, 0xC815],  # prohibited Korean revision
    [0xBC14, 0xB978, 0xC131, 0xACBD],  # prohibited Korean edition
    [0x0042, 0x0048, 0x0053],
    [0x0042, 0x0048, 0x0051],
    [0x004E, 0x0041, 0x0032, 0x0038],
    [0x0055, 0x0042, 0x0053, 0x0035],
]
FORBIDDEN_STRINGS = ["".join(chr(c) for c in cps) for cps in FORBIDDEN_CODEPOINTS]

HEBREW_LETTER_RE = re.compile(r"[\u05D0-\u05EA]")


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require_clean_text(text: str, source: str, ref: str) -> None:
    """Reject leading/trailing whitespace or embedded newlines in a verse."""
    if text != text.strip() or "\n" in text:
        fail(f"unexpected whitespace in {source} {ref}")


def ends_with_sof_pasuq(text: str) -> bool:
    """True when the verse ends with sof pasuq (optionally followed by a reversed nun)."""
    if text.endswith(REVERSED_NUN):
        text = text[:-1]
    return text.endswith(SOF_PASUQ)


def load_krv(sqlite_path: str):
    if not os.path.isfile(sqlite_path):
        fail(f"KRV sqlite not found: {sqlite_path}")
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        if meta.get("translation") != "성경전서 개역한글판(1961)":
            fail(f"unexpected KRV translation meta: {meta.get('translation')!r}")
        rows = con.execute(
            "SELECT chapter, verse, text FROM verses WHERE book_code = ? ORDER BY chapter, verse",
            (BOOK_CODE,),
        ).fetchall()
        book = con.execute(
            "SELECT book_no, code, name, testament, chapter_count FROM books WHERE code = ?",
            (BOOK_CODE,),
        ).fetchone()
    finally:
        con.close()
    if not book:
        fail(f"{BOOK_CODE} not found in KRV sqlite")
    if book[3] != "OT":
        fail(f"KRV {BOOK_CODE} testament is {book[3]!r}, expected 'OT'")
    verses = {}
    for chapter, verse, text in rows:
        require_clean_text(text, "KRV", f"{chapter}:{verse}")
        verses[(int(chapter), int(verse))] = text
    return verses, meta, book


def append_word(out: list[str], word: str, after_maqqef: bool) -> None:
    if out and not after_maqqef and out[-1] != " " and not out[-1].endswith(" "):
        out.append(" ")
    out.append(word)


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]], list[str], list[str]]:
    """Return (reading text, ketiv/qere pairs, ketiv-only words, parts) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in Lamentations)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv` (1:6 מן · בת and 4:3 כי ·
      ענים); a <seg subType="x-ketiv"> layout mark (the maqqef between the
      two ketiv words of 1:6) belongs to the ketiv — skipped, not mixed into
      the qere reading
    * a qere note with no ketiv word would be reading text only (none in
      Lamentations)
    * an empty qere reading would leave the ketiv word in the reading text
      unpointed and return it as a ketiv-only word (none in Lamentations)
    * <catchWord> inside a variant note is not verse text — skipped
    * a <note> starting with "KJV:" marks a KJV verse boundary: a marker after
      some text starts a new part (none in Lamentations — 0 KJV notes)
    * other <note> elements (editorial notes n="Q"/"n"/"p"/"y"/"P"/"q"/"v"/
      "a"/"c", exegesis notes): not verse text — skipped
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    parts: list[str] = []
    ref = v_el.attrib.get("osisID", "?")

    def flush_part() -> None:
        s = "".join(out)
        if s:
            parts.append(s)
        out.clear()

    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            # A word may contain an inline <seg> — that seg text and the tail
            # after it are part of the word, not a layout mark.
            word = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "")
                for chd in list(el)
            )
            word = word.strip().replace("/", "")
            if not word:
                fail(f"empty WLC word in {ref}")
            if el.attrib.get("type") == "x-ketiv":
                pending_ketivs.append(word)
                continue  # the qere reading takes this slot
            append_word(out, word, after_maqqef)
            after_maqqef = False
        elif tag == "seg":
            if el.attrib.get("subType") == "x-ketiv":
                # A layout mark that belongs to the ketiv words (the maqqef
                # between ketiv words of 1:6) — not part of the qere reading.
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
            else:
                fail(f"unexpected WLC seg type {typ!r} in {ref}")
        elif tag == "note":
            if el.attrib.get("type") == "variant":
                rdg = el.find(f"{WLC_NS}rdg")
                if rdg is None or rdg.attrib.get("type") != "x-qere":
                    fail(f"unexpected variant note in {ref}")
                qt = "".join(rdg.itertext()).strip().replace("/", "")
                if not qt:
                    # Empty qere reading (none in Lamentations) — the ketiv
                    # word stays in the reading text as written and is
                    # recorded as a ketiv-only word (no `qere` field).
                    if pending_ketivs:
                        kw = " ".join(pending_ketivs)
                        append_word(out, kw, after_maqqef)
                        after_maqqef = False
                        ketiv_only.append(kw)
                        pending_ketivs = []
                    continue
                # A ketiv phrase written as several consecutive ketiv words
                # belongs to its single qere reading.
                # A qere without any ketiv word is reading text only — not a
                # ketiv/qere pair (none in Lamentations).
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            else:
                # KJV verse marker: starts a new part when the current part has
                # text (none in Lamentations — 0 KJV notes).
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
                # editorial / exegesis notes are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    flush_part()
    if not parts:
        fail(f"empty WLC verse text in {ref}")
    text = " ".join(parts)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only, parts


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Ezek.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_EZK_SHA256:
        fail(
            "WLC Ezek.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_EZK_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    split_parts: dict[tuple[int, int], list[str]] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    kjv_seen: dict[tuple[int, int], str] = {}
    notes_total = 0
    kjv_notes = 0
    variant_notes = 0
    editorial_notes = 0
    exegesis_notes = 0
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts_id = v_el.attrib["osisID"].split(".")
            if int(parts_id[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts_id[2])
            text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
            require_clean_text(text, "WLC", f"{ch_num}:{verse_num}")
            if not HEBREW_LETTER_RE.search(text):
                fail(f"no Hebrew letters in WLC {ch_num}:{verse_num}")
            if "  " in text:
                fail(f"double space in WLC {ch_num}:{verse_num}")
            if (ch_num, verse_num) in EXPECTED_NO_SOF_PASUQ_FULL:
                if ends_with_sof_pasuq(text):
                    fail(f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)")
            elif not ends_with_sof_pasuq(text):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            if len(parts) > 1:
                split_parts[(ch_num, verse_num)] = parts
            in_batch = any(s[0] <= upto for s in WLC_TO_SLOTS.get((ch_num, verse_num), []))
            for n in list(v_el):
                if in_batch and n.tag.split("}")[-1] == "note":
                    notes_total += 1
                    ntyp = n.attrib.get("type")
                    ntext = "".join(n.itertext()).strip()
                    if ntyp == "variant":
                        variant_notes += 1
                    elif ntyp == "exegesis":
                        exegesis_notes += 1
                        editorial_notes += 1
                    elif ntext.startswith("KJV:"):
                        kjv_notes += 1
                        kjv_seen[(ch_num, verse_num)] = ntext
                    else:
                        editorial_notes += 1
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    # No mid-verse KJV marker split anywhere in Ezekiel (all KJV notes are
    # verse-initial: WLC 21:1..5 = slots 20:45..49, WLC 21:6..37 = slots 21:1..32).
    if split_parts:
        fail(f"unexpected KJV-marker split verses: {sorted(split_parts)} (expected none)")
    expected_kjv = {k: v for k, v in EXPECTED_KJV_NOTES.items()
                    if any(s[0] <= upto for s in WLC_TO_SLOTS.get(k, []))}
    if kjv_seen != expected_kjv:
        fail(f"unexpected KJV notes: {sorted(kjv_seen.items())[:8]} (expected {sorted(expected_kjv.items())})")
    exp_stats = EXPECTED_NOTE_STATS[upto]
    exp_total, exp_variant, exp_kjv, exp_ed, exp_ex = exp_stats
    if (notes_total, variant_notes, kjv_notes, editorial_notes, exegesis_notes) != exp_stats:
        fail(
            f"unexpected WLC note stats: total {notes_total} ({exp_total}), variant {variant_notes} ({exp_variant}), "
            f"KJV {kjv_notes} ({exp_kjv}), editorial {editorial_notes} ({exp_ed}, exegesis {exegesis_notes} ({exp_ex}))"
        )
    # ketiv/qere and ketiv-only are collected by WLC verse key; compare by slot key.
    qere_by_slot: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for k, v in qere_seen.items():
        slots = [s for s in WLC_TO_SLOTS.get(k, []) if s[0] <= upto]
        if not slots:
            continue
        if len(slots) != 1:
            fail(f"qere in an unmapped WLC verse {k}: {slots}")
        qere_by_slot[slots[0]] = v
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if qere_by_slot != expected_qere:
        fail(f"unexpected ketiv/qere verses: {qere_by_slot} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
    ketiv_only_by_slot: dict[tuple[int, int], str] = {}
    for k, v in ketiv_only_seen.items():
        slots = [s for s in WLC_TO_SLOTS.get(k, []) if s[0] <= upto]
        if not slots:
            continue
        if len(slots) != 1:
            fail(f"ketiv-only in an unmapped WLC verse {k}: {slots}")
        ketiv_only_by_slot[slots[0]] = v
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_by_slot != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_by_slot} (expected {expected_loaded_ketiv_only})")
    note_stats = {
        "notes_total": notes_total, "kjv_notes": kjv_notes,
        "variant_notes": variant_notes, "editorial_notes": editorial_notes,
        "exegesis_notes": exegesis_notes,
    }
    return verses, digest, qere_seen, ketiv_only_seen, split_parts, note_stats


def check_source_counts(krv: dict, wlc: dict, upto: int) -> None:
    if len(krv) != EXPECTED_KRV_VERSES:
        fail(f"KRV verse count {len(krv)} != {EXPECTED_KRV_VERSES}")
    if len(wlc) != EXPECTED_WLC_VERSES:
        fail(f"WLC verse count {len(wlc)} != {EXPECTED_WLC_VERSES}")

    for ch in range(1, TOTAL_CHAPTERS + 1):
        got_w = len([1 for (c, _v) in wlc if c == ch])
        if got_w != EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"WLC chapter {ch} verse count {got_w} != {EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]}")
        got_k = len([1 for (c, _v) in krv if c == ch])
        if got_k != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"KRV chapter {ch} verse count {got_k} != {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}")

    # Versification-aware coverage for the loaded batch (chapters 1..upto).
    krv_batch = {k for k in krv if k[0] <= upto}
    wlc_batch = {k for k in wlc if k[0] <= upto}
    expected_krv_batch = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:upto])
    expected_wlc_batch = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:upto])
    if len(krv_batch) != expected_krv_batch:
        fail(f"KRV batch verse total {len(krv_batch)} != {expected_krv_batch}")
    if len(wlc_batch) != expected_wlc_batch:
        fail(f"WLC batch verse total {len(wlc_batch)} != {expected_wlc_batch}")

    # 개역한글 slot → WLC part mapping for the loaded batch (chapters 1..upto).
    omitted = {(c, v) for (c, v) in EXPECTED_KO_OMITTED if c <= upto}
    slot_batch = {
        (ch, v)
        for ch in range(1, upto + 1)
        for v in slot_verse_numbers(ch)
    }
    if len(slot_batch) != sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:upto]):
        fail("slot batch size mismatch")
    if not omitted.issubset(slot_batch):
        fail(f"omitted KRV verse is not a slot: {sorted(omitted - slot_batch)}")
    if krv_batch != slot_batch - omitted:
        missing = sorted((slot_batch - omitted) - krv_batch)
        extra = sorted(krv_batch - (slot_batch - omitted))
        fail(f"KRV batch does not match slots minus omissions: missing {missing[:5]} extra {extra[:5]}")
    used = [(_p[0], _p[1]) for slot in sorted(slot_batch) for _p in wlc_parts_for(*slot)]
    expected_wlc_used = wlc_batch | expected_wlc_extra_used(upto)
    if set(used) != expected_wlc_used or len(used) != len(set(used)):
        fail(
            f"mapped WLC verses do not cover WLC chapters 1..{upto} (+ extra) exactly: "
            f"missing {sorted(expected_wlc_used - set(used))[:5]} extra {sorted(set(used) - expected_wlc_used)[:5]}"
        )

    for key, text in wlc.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in WLC {key}")
    for key, text in krv.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in KRV {key}")


def verses_by_chapter(verses: dict) -> dict:
    grouped: dict[int, list[int]] = {}
    for chapter, verse in verses:
        grouped.setdefault(chapter, []).append(verse)
    return {chapter: sorted(nums) for chapter, nums in grouped.items()}


def build_he(parts: tuple, wlc: dict, split_parts: dict) -> str:
    """Hebrew reading text for a slot (whole WLC verses joined)."""
    out: list[str] = []
    for p in parts:
        out.append(wlc[p])
    return " ".join(out)


def build_verse(ch: int, v: int, ko: str | None, he: str, pairs: list[tuple[str, str]],
                parts: tuple, ketiv_only: str | None = None) -> dict:
    entry: dict = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    notes: list[str] = []
    if pairs:
        ketiv = " ".join(k for k, _q in pairs)
        qere = " ".join(q for _k, q in pairs)
        entry["ketiv"] = ketiv
        entry["qere"] = qere
        notes.append(QERE_NOTE_TEMPLATE.format(ketiv=ketiv, qere=qere))
    elif ketiv_only:
        entry["ketiv"] = ketiv_only
        notes.append(KETIV_ONLY_NOTE_TEMPLATE.format(ketiv=ketiv_only))
    if not is_plain_1to1(ch, v, parts):
        he_ref = wlc_ref_label(parts)
        entry["he_ref"] = he_ref
        if "+" in he_ref:
            notes.append(MERGED_REF_NOTE_TEMPLATE.format(
                ko_ref=f"{ch}:{v}", wlc_ref=he_ref, wlc_list=he_ref.replace("+", "와 ")))
        else:
            notes.append(VERSE_REF_NOTE_TEMPLATE.format(ko_ref=f"{ch}:{v}", wlc_ref=he_ref))
    if notes:
        entry["he_note"] = " ".join(notes)
    return entry


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int,
                   split_parts: dict, ketiv_only_seen: dict | None = None) -> list[dict]:
    ketiv_only_seen = ketiv_only_seen or {}
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    used_wlc: set[tuple[int, int]] = set()
    for ch in range(1, upto + 1):
        slot_n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
        slots = slot_verse_numbers(ch)
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in slots if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in slots:
            parts = wlc_parts_for(ch, v)
            for p in parts:
                r = (p[0], p[1])
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                used_wlc.add(r)
            he = build_he(parts, wlc, split_parts)
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            refs_whole = [(p[0], p[1]) for p in parts]
            pairs = [q for r in refs_whole for q in qere_seen.get(r, [])]
            ketiv_only = " ".join(ketiv_only_seen[r] for r in refs_whole if r in ketiv_only_seen) or None
            verses.append(build_verse(ch, v, ko, he, pairs, parts, ketiv_only))
        chapters.append(
            {
                "chapter": ch,
                "verse_count": len(verses),
                "ko_count": sum(1 for x in verses if not x["ko_omitted"]),
                "he_count": len(verses),
                "omitted_ko_verses": [x["v"] for x in verses if x["ko_omitted"]],
                "verses": verses,
            }
        )
    expected_wlc = {k for k in wlc if k[0] <= upto} | expected_wlc_extra_used(upto)
    if used_wlc != expected_wlc:
        fail(
            "mapped WLC verses mismatch: missing "
            f"{sorted(expected_wlc - used_wlc)[:5]} extra {sorted(used_wlc - expected_wlc)[:5]}"
        )
    return chapters


def build_editions(krv_meta: dict, wlc_sha: str) -> dict:
    return {
        "ko": {
            "id": "krv1961",
            "name": "성경전서 개역한글판 (1961)",
            "short": "개역한글(1961)",
            "attribution": "대한성서공회 / 개역한글판(1961)",
            "rights": "Public Domain — 저작재산권 소멸 (2011-12-31)",
            "obligations": "성명표시권 · 동일성유지권(본문 임의 수정 금지)",
            "source": krv_meta.get("source", ""),
            "source_commit": krv_meta.get("source_commit", ""),
            "source_sha256": krv_meta.get("source_sha256", ""),
        },
        "he": {
            "id": "wlc",
            "name": "Westminster Leningrad Codex (WLC 4.20)",
            "short": "WLC (원문)",
            "attribution": "Westminster Leningrad Codex (WLC) · Open Scriptures Hebrew Bible (OSHB, openscriptures/morphhb)",
            "rights": "Public Domain (WLC 원문) · Open Scriptures Hebrew Bible (CC BY 4.0 표기) — 레닌그라드 사본(서기 1008년) 기반 학술 표준본",
            "is_translation": False,
            "badge": "원문",
            "badge_note": "구약 히브리어 원문(레닌그라드 사본 기반 Westminster Leningrad Codex)입니다. 번역본이 아닙니다.",
            "source": "https://github.com/openscriptures/morphhb",
            "source_commit": EXPECTED_WLC_COMMIT,
            "source_sha256": wlc_sha,
            "niqqud": True,
            "cantillation": True,
        },
    }


def build_counts(chapters: list[dict], upto: int) -> dict:
    return {
        "chapters": upto,
        "verse_slots": sum(c["verse_count"] for c in chapters),
        "ko_verses": sum(c["ko_count"] for c in chapters),
        "he_verses": sum(c["he_count"] for c in chapters),
        "ko_omitted": [
            {"chapter": c, "verse": v} for (c, v) in EXPECTED_KO_OMITTED if c <= upto
        ],
    }


def build_index_entry(counts: dict) -> dict:
    upto = counts["chapters"]
    return {
        "code": BOOK_CODE,
        "slug": BOOK_SLUG,
        "name": BOOK_NAME,
        "name_en": BOOK_NAME_EN,
        "testament": "OT",
        "chapters": upto,
        "total_chapters": TOTAL_CHAPTERS,
        "is_partial": upto < TOTAL_CHAPTERS,
        "verse_slots": counts["verse_slots"],
        "ko_verses": counts["ko_verses"],
        "he_verses": counts["he_verses"],
        "path": f"data/books/{BOOK_SLUG}.json",
        "editions": {"ko": "krv1961", "he": "wlc"},
        "he_is_translation": False,
    }


def build(krv_path: str, wlc_path: str, upto: int):
    if not (1 <= upto <= TOTAL_CHAPTERS):
        fail(f"--upto must be between 1 and {TOTAL_CHAPTERS}, got {upto}")
    if upto not in ALLOWED_UPTO:
        fail(f"--upto {upto} is not a batch boundary (allowed: {', '.join(str(x) for x in ALLOWED_UPTO)})")
    krv, krv_meta, krv_book = load_krv(krv_path)
    wlc, wlc_sha, qere_seen, ketiv_only_seen, split_parts, note_stats = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto, split_parts, ketiv_only_seen)
    data = {
        "schema_version": 1,
        "book": {
            "code": BOOK_CODE,
            "slug": BOOK_SLUG,
            "name": BOOK_NAME,
            "name_en": BOOK_NAME_EN,
            "testament": "OT",
            "chapters": upto,
            "total_chapters": TOTAL_CHAPTERS,
            "is_partial": upto < TOTAL_CHAPTERS,
        },
        "editions": build_editions(krv_meta, wlc_sha),
        "counts": build_counts(chapters, upto),
        "chapters": chapters,
    }
    return data, note_stats


def check_existing_output(out_path: str, data: dict, upto: int) -> int:
    """Refuse to shrink or silently rewrite chapters already published."""
    if not os.path.isfile(out_path):
        return 0
    with open(out_path, encoding="utf-8") as f:
        old = json.load(f)
    old_chapters = old.get("chapters") or []
    old_n = len(old_chapters)
    if upto < old_n:
        fail(f"--upto {upto} would drop existing chapters (file already has {old_n})")
    for i in range(old_n):
        if old_chapters[i] != data["chapters"][i]:
            fail(f"existing chapter {i + 1} content differs from rebuilt source — aborting")
    return old_n


def update_index(index_path: str, entry: dict) -> None:
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8") as f:
            index = json.load(f)
        if index.get("schema_version") != 1 or not isinstance(index.get("books"), list):
            fail(f"unexpected index.json structure: {index_path}")
    else:
        index = {"schema_version": 1, "books": []}
    books = index["books"]
    hits = [i for i, b in enumerate(books) if b.get("code") == BOOK_CODE or b.get("slug") == BOOK_SLUG]
    if len(hits) > 1:
        fail(f"index.json has duplicate {BOOK_CODE} entries")
    if hits:
        books[hits[0]] = entry
    else:
        # Old Testament books stay before the New Testament entries (canonical Bible order).
        # EZK is inserted after LAM, before the 27 NT entries (53 entries total).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Ezekiel KRV 1961 × WLC JSON data (full book, chapters 1..48, complete)")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Ezek.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 48; boundaries 20, 40 and 48)")
    ap.add_argument("--out", default=f"data/books/{BOOK_SLUG}.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data, note_stats = build(args.krv, args.wlc, args.upto)
    old_n = check_existing_output(args.out, data, args.upto)
    write_json(args.out, data)
    update_index(args.index, build_index_entry(data["counts"]))

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']}/{TOTAL_CHAPTERS} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} (previously {old_n} chapters)"
    )
    print(f"OK: WLC notes {note_stats}")
    print(
        f"OK: {args.index} (EZK entry only; GEN .. LAM + the 27 NT entries MAT .. REV untouched; EZK placed after LAM, before NT — 53 entries)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
        print(f"PARTIAL: Ezekiel chapters 1..{args.upto} of {TOTAL_CHAPTERS} are included (is_partial true)")


if __name__ == "__main__":
    main()
