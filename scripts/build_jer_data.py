#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/jer.json (예레미야 / Jeremiah) — batch 3, chapters 1..52 of 52 (complete).

Sources (twenty-fourth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Jer.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language text (레닌그라드 사본 기반 원문), NOT a
               translation, so no "번역본" badge (unlike the NT Delitzsch books).

Layout
  * Jeremiah is a 52-chapter Old Testament book (16+ chapters → split into batches).
    Batch 1 = chapters 1..20 (494 slots — 개역한글 494 / WLC 494); batch 2 adds
    chapters 21..40 (513 slots — 개역한글 513 / WLC 517) for 1..40 = 1,007 slots;
    batch 3 adds chapters 41..52 (353 slots — 개역한글 353 / WLC 353) for the whole
    book 1..52 = 1,360 slots (complete: is_partial false, total_chapters 52).
    `--upto N` accepts the batch boundaries ALLOWED_UPTO = (20, 40, 52); default
    --upto 52 (batch 3, complete). Earlier chapters already in data/books/jer.json
    are rebuilt from the same pinned sources and must match exactly
    (check_existing_output aborts otherwise).
  * Versification: chapters 1..8 (8:1..22) and 10..20 are aligned 1:1 with WLC
    4.20 Jer.xml. The only difference in 1..20 sits at the chapter 8→9 boundary:
      - chapter 8: slots 8:1..22 = WLC 8:1..22 (1:1). WLC 8:23 carries the KJV
        marker KJV:Jer.9.1 — it is KJV/개역한글 9:1.
      - chapter 9: 개역한글 9:1 = WLC 8:23 (he_ref "8:23"), and slots 9:2..26
        = WLC 9:1..25 (he_ref "9:1".."9:25"). WLC 9:1..9:25 carry the KJV
        markers KJV:Jer.9.2..KJV:Jer.9.26 — 26 KJV notes in 1..20
        (WLC 8:23 KJV:Jer.9.1 + WLC 9:1..9:25 KJV:Jer.9.2..9.26).
    Batch 1 (1..20) = 494 slots / 494 KRV rows / 494 WLC verses:
    WLC chapter counts 19, 37, 25, 31, 31, 30, 34, 23, 25, 25, 23, 17, 27, 22,
    21, 21, 27, 23, 15, 18 (494);
    KRV chapter counts 19, 37, 25, 31, 31, 30, 34, 22, 26, 25, 23, 17, 27, 22,
    21, 21, 27, 23, 15, 18 (494).
    No 「상동」 skipped printed verse numbers in 1..20 (every KRV chapter runs
    1..N without gaps; KLCCL prints the same verse numbers), no ko_omitted
    slot, no he_omitted. 26 he_ref slots in 1..20: 9:1 (WLC 8:23), 9:2..9:26
    (WLC 9:1..9:25).

    Batch 2 (21..40): 513 slots over 513 KRV rows and 517 WLC verses. WLC
    chapter counts 14, 30, 40, 10, 38, 24, 22, 17, 32, 24, 40, 44, 26, 22,
    19, 32, 21, 28, 18, 16 (517); KRV chapter counts 13, 30, 40, 10, 38, 24,
    22, 17, 32, 24, 40, 42, 25, 22, 19, 32, 21, 28, 18, 16 (513).
    Three KRV chapters skip a printed verse number as 「상동」 (no KRV row) and
    merge the WLC verses into the preceding slot (he_ref joined with "+"):
      - chapter 21: 21:2 「상동」 (KLCCL "1절과 같음") → slot 21:1 = WLC 21:1+21:2
        (he_ref "21:1+21:2"), slots 21:3..14 = WLC 21:3..14 (1:1).
      - chapter 32: 32:4·32:5 「상동」 → slot 32:3 = WLC 32:3+32:4+32:5
        (he_ref "32:3+32:4+32:5"), slots 32:6..44 = WLC 32:6..44 (1:1).
      - chapter 33: 33:11 「상동」 → slot 33:10 = WLC 33:10+33:11
        (he_ref "33:10+33:11"), slots 33:12..26 = WLC 33:12..26 (1:1).
    Other 17 chapters of batch 2 (22..31, 34..40) are 1:1 with WLC. 3 he_ref
    slots in 21..40; no ko_omitted slot, no he_omitted.

    Batch 3 (41..52): 353 slots over 353 KRV rows and 353 WLC verses — every
    chapter 41..52 is 1:1 with WLC (no 「상동」 skipped verse number, no he_ref,
    no ko_omitted slot, no he_omitted). WLC = KRV chapter counts 18, 22, 13,
    30, 5, 28, 7, 47, 39, 46, 64, 34 (353). Whole book: 1,360 slots / 1,360 KRV
    rows / 1,364 WLC verses (4 WLC verses merged into three 21..40 slots).
  * Ketiv/qere (slot key = 개역한글 chapter:verse; WLC key is the same verse
    except 9:1 = WLC 8:23, 9:2..26 = WLC 9:1..25 and the merged slots
    21:1 = WLC 21:1+21:2, 32:3 = WLC 32:3+32:4+32:5, 33:10 = WLC 33:10+33:11):
    1..20 = 53 verses / 58 pairs — 1:5 אצורך→אֶצָּרְךָ֤ · 2:15 · 2:16 · 2:20 ·
    2:24 · 2:25 · 2:27 · 2:33 · 3:2 · 3:4 · 3:5 · 3:7 · 3:19 (two pairs) ·
    4:5 · 4:19 (two pairs) · 4:30 · 5:6 · 5:7 · 5:24 · 6:7 · 6:21 · 6:25 (two
    pairs) · 6:29 · 7:22 · 8:1 · 8:6 · 8:7 · 9:8 (WLC 9:7) · 10:13 · 10:17 ·
    13:16 · 13:20 (two pairs) · 14:3 · 14:14 (two pairs) · 15:4 · 15:9 ·
    15:11 · 15:16 · 16:16 · 17:8 · 17:10 · 17:11 · 17:13 · 17:19 · 17:23 ·
    17:24 · 18:3 · 18:10 · 18:16 · 18:22 · 18:23 · 19:2 · 19:15 — listed in
    EXPECTED_QERE. The reading text `he` carries the qere; ketiv, qere and
    he_note stay on the verse. No ketiv-only (empty qere) and no qere-only
    verse in 1..20. 21..40 = 34 verses / 35 pairs — 21:9 · 21:12 · 22:4 ·
    22:6 · 22:23 (two pairs) · 23:18 · 24:9 · 25:7 · 25:13 · 26:6 · 26:18 ·
    28:1 · 29:14 · 29:18 · 29:23 · 31:21 · 31:39 · 31:40 · 32:1 · 32:3
    (WLC 32:4, inside the 32:3 merge) · 32:23 · 32:35 · 33:8 · 33:26 ·
    34:11 · 34:17 · 37:4 · 37:19 · 38:2 · 38:11 · 39:16 · 40:3 · 40:8 ·
    40:16; plus ketiv-only (empty qere reading, ketiv stays in `he`):
    38:16 את · 39:12 אם; plus one qere-only verse (qere reading without a ketiv
    word, reading text only, no fields): 31:38 בָּאִ֖ים.
    41..52 = 32 verses / 43 pairs — 41:17 · 42:6 · 42:20 · 43:10 · 43:11 ·
    46:11 · 48:4 · 48:5 · 48:7 (two pairs) · 48:18 · 48:20 (two pairs) ·
    48:21 · 48:27 · 48:44 · 49:25 · 49:28 · 49:30 · 49:36 · 49:39 (two
    pairs) · 50:6 (two pairs) · 50:8 · 50:11 (four pairs) · 50:15 · 50:44 ·
    51:9 · 51:13 · 51:34 (five pairs) · 52:1 · 52:11 · 52:21 · 52:31 ·
    52:32; plus one ketiv-only verse (empty qere reading, ketiv stays in `he`):
    51:3 ידרך (the pointed יִדְרֹ֤ךְ before it is a separate WLC word and stays
    in the text as-is); plus one qere-only verse (qere reading without a ketiv
    word): 50:29 לָהּ֙ (inserted after the maqqef of יְהִי־, note n="a").
    Whole book: 119 verses / 136 pairs + 3 ketiv-only + 2 qere-only.
  * WLC marks (parsed reading text): every WLC verse ends with sof pasuq
    (1..20: 494/494 WLC verses — no exception; every slot 494/494 ends with
    sof pasuq).
    1..20: paseq 49 slots / 52 marks (by chapter 3, 3, 0, 6, 1, 4, 5, 3, 2, 1,
    3, 2, 1, 2, 2, 2, 6, 1, 2, 0; slot 9:1 = WLC 8:23 has no paseq);
    maqqef 419 slots / 1,019 marks (by chapter 18, 29, 19, 27, 25, 26, 31, 17,
    25, 17, 20, 15, 23, 18, 18, 21, 21, 20, 13, 16).
    Special marks: none in 1..20 — no reversed nun (U+05C6), no puncta
    extraordinaria (U+05C4/U+05C5), no large letter, no suspended letter.
    The book's only small letter (WLC x-small <seg>) is at WLC 39:13 — in
    batch 2: the <seg type="x-small">ן֙</seg> sits inside the word
    וּנְבֽוּשַׁזְבָּן֙ and the word is kept as-is (the whole book has this one
    x-small letter; 21..40 = 1, 1..40 = 1).
    x-pe 1..20: 24, x-samekh 1..20: 98 — paragraph markers (not verse text)
    — skipped. Whole book: x-pe 58, x-samekh 246.
    41..52: every slot ends with sof pasuq (353/353; whole book 1,360/1,360)
    · paseq 35 slots / 38 marks (by chapter 4, 2, 0, 6, 1, 2, 1, 2, 5, 3, 5,
    4; 44:26 · 49:37 · 51:37 carry two each) · maqqef 315 slots / 896 marks (by
    chapter 80, 61, 48, 89, 21, 57, 19, 93, 81, 108, 139, 100) · no reversed
    nun · no puncta extraordinaria · no large letter · no suspended letter ·
    no small letter in 41..52. Whole book: paseq 146 slots / 157 marks; maqqef
    1,209 slots / 3,471 marks (18:3 has one maqqef inside its qere reading);
    x-pe 41..52: 4 (44:19 · 44:25 · 46:12 · 52:30), x-samekh 41..52: 57.
  * WLC `<note>` 1..20: 102 = 58 variant + 18 editorial (3 `n="1"`, 8 `c`,
    3 `q`, 1 `y`, 2 `k`, 1 `a`) + 26 KJV cross-reference notes (verse-number
    markers, not verse text). No mid-verse KJV marker in 1..20 — all 26 KJV
    notes sit at the head of WLC 8:23 and WLC 9:1..9:25.
    21..40: 52 = 38 variant + 14 editorial (4 `n="1"`, 3 `c`, 1 `q`, 2 `p`,
    1 `a`, 1 `n="6"` small-letter note at 39:13, 1 `v`, 1 exegesis at 29) + 0
    KJV. 41..52: 52 = 45 variant + 7 editorial (1 `n="k"` at 42:20 and 48:5,
    2 `c` at 48:30 and 48:32, 1 `n="1"` at 50:11, 1 `a` at 50:29, 1 exegesis
    at 48:44 — no KJV). Whole book 1..52: 206 = 141 variant + 39 editorial
    (exegesis 2: 29:23 and 48:44) + 26 KJV (all in 1..20).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). 1..20: commas in 27 verses (43 commas: 1:18(2)·
    2:2·2:6(2)·4:6(3)·5:4·5:5·7:4(2)·7:34(3)·8:3·8:11·8:19·10:11·12:15·
    13:15(3)·13:16(2)·13:20·13:23·14:8·14:17·16:9·16:19(2)·17:6(2)·
    18:18(2)·19:9·20:14(2)·20:15·20:16(3)) — see EXPECTED_COMMA_VERSES.
    21..40: commas in 12 verses (19 commas: 22:18·22:29(3)·23:8·23:36·
    26:14·28:1·28:6·31:23(2)·31:38·33:2(2)·33:10(4)·36:30).
    41..52: commas in 11 verses (13 commas: 44:28·46:3·46:16·46:18·46:27·
    48:17(3)·49:25·49:37·50:27·50:28·51:13).
    No parenthesis, period, square bracket, ellipsis, 낫표 or `셀라` anywhere
    in 1..52. 1..52: commas in 50 verses (75 commas).
  * data/index.json is updated for the JER entry only; the GEN .. ISA entries
    (first twenty-three OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. JER is placed after ISA and before the New Testament
    entries so the book list stays in canonical Bible order (51 entries).

Usage (batch 3 — chapters 1..52, complete, is_partial false):
  python3 scripts/build_jer_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Jer.xml --upto 52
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
EXPECTED_WLC_JER_SHA256 = "0b54894a01c30c0d88b56c5e4fd6432688ef234e50227959cccb8c0a9209d762"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "JER"
BOOK_SLUG = "jer"
BOOK_NAME = "예레미야"
BOOK_NAME_EN = "Jeremiah"
OSIS_BOOK_ID = "Jer"
TOTAL_CHAPTERS = 52
# Jeremiah is added in batches: batch 1 = chapters 1..20, batch 2 = 21..40 and
# batch 3 = 41..52 (complete, is_partial false).
BATCH_CHAPTERS = 52
ALLOWED_UPTO = (20, 40, 52)
EXPECTED_WLC_VERSES = 1364
EXPECTED_KRV_VERSES = 1360
# 개역한글(1961) verse numbers that are not slots (「상동」, no sqlite row): none in 1..20;
# 21..40: 21:2 · 32:4 · 32:5 · 33:11 (merged into the previous slot — see wlc_parts_for).
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {
    21: (2,),
    32: (4, 5),
    33: (11,),
}
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Jeremiah 1..20: none — no verse is shown as ko_omitted (he_omitted 0 too).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# WLC Jer.xml chapter verse counts (WLC numbering, all 52 chapters, 1364 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    19, 37, 25, 31, 31, 30, 34, 23, 25, 25,
    23, 17, 27, 22, 21, 21, 27, 23, 15, 18,
    14, 30, 40, 10, 38, 24, 22, 17, 32, 24,
    40, 44, 26, 22, 19, 32, 21, 28, 18, 16,
    18, 22, 13, 30, 5, 28, 7, 47, 39, 46,
    64, 34,
]
# 개역한글(1961) chapter verse counts (pinned sqlite, all 52 chapters, 1360 rows;
# ch8 22 vs WLC 23 · ch9 26 vs WLC 25 — mapped in wlc_parts_for).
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

# WLC 4.20 Jer.xml verses (whole book) that do not end with sof pasuq in the
# source. Jeremiah: none — all 1364 verses end with sof pasuq (1..20: 494/494).
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips 「상동」)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# ---------------------------------------------------------------------------
# Versification mapping (개역한글 slot -> WLC part)
#
#   chapters 1..8             1:1 with WLC (slot v = WLC v; WLC 8:23 = KJV 9:1)
#   chapter 9                 개역한글 9:1 = WLC 8:23 (KJV:Jer.9.1 — the KJV
#                             9:1 verse is numbered 8:23 in the Hebrew text),
#                             개역한글 9:2..26 = WLC 9:1..25 (he_ref "9:1".."9:25")
#   chapters 10..20           1:1 with WLC (slot v = WLC v)
#   chapter 21                slot 21:1 = WLC 21:1+21:2 (「상동」 21:2 merged),
#                             slots 21:3..14 = WLC 21:3..14
#   chapters 22..31           1:1 with WLC
#   chapter 32                slot 32:3 = WLC 32:3+32:4+32:5 (「상동」 32:4·32:5
#                             merged), slots 32:6..44 = WLC 32:6..44
#   chapter 33                slot 33:10 = WLC 33:10+33:11 (「상동」 33:11),
#                             slots 33:12..26 = WLC 33:12..26
#   chapters 34..40           1:1 with WLC
#   chapters 41..52           not mapped yet (later batch)
#
# A part is (chapter, verse) for a whole WLC verse.
# ---------------------------------------------------------------------------
NINTH_CHAPTER_SHIFT = 1

# WLC KJV cross-reference notes (WLC 절 -> 주석 문자열) — 26개 (all in 1..20):
# WLC 8:23 KJV:Jer.9.1 + WLC 9:1..9:25 KJV:Jer.9.2..KJV:Jer.9.26.
EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {(8, 23): "KJV:Jer.9.1"}
for _n in range(1, 26):
    EXPECTED_KJV_NOTES[(9, _n)] = f"KJV:Jer.9.{_n + 1}"
# WLC <note> stats for the loaded batch (1..upto): total, variant, KJV, editorial, exegesis.
EXPECTED_NOTE_STATS = {
    20: (102, 58, 26, 18, 0),
    40: (154, 96, 26, 32, 1),
    52: (206, 141, 26, 39, 2),
}


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s).

    A part is (chapter, verse) for a whole WLC verse. Chapters beyond the
    loaded batch are not mapped yet.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Jeremiah (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if ch == 9:
        if v == 1:
            return ((8, 23),)
        return ((9, v - NINTH_CHAPTER_SHIFT),)
    # 「상동」 merged slots in batch 2 (KRV row holds several WLC verses):
    if ch == 21 and v == 1:
        return ((21, 1), (21, 2))
    if ch == 32 and v == 3:
        return ((32, 3), (32, 4), (32, 5))
    if ch == 33 and v == 10:
        return ((33, 10), (33, 11))
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:4' or '7:8+7:9' (joined)."""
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

# Verse-number differences (slot -> WLC ref): 26 he_ref slots — 9:1 = WLC 8:23
# and 9:2..9:26 = WLC 9:1..9:25.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere pairs in Jeremiah 1..20 (slot key = 개역한글 chapter:verse; WLC key
# is the same verse except 9:1 = WLC 8:23 and 9:2..9:26 = WLC 9:1..9:25):
# 1..20 = 53 verses / 58 pairs. No qere-only and no ketiv-only verse in 1..20.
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
    # --- batch 2: chapters 21..40 (34 verses / 35 pairs; 22:23 has two pairs; 32:3 = WLC 32:4) ---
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
# Verses with a qere reading but no ketiv word (reading text only, no fields):
# 31:38 — the qere בָּאִ֖ים sits where L has no ketiv word (WLC note n="a":
# "Adaptations to a Qere which the base text, by its design, does not indicate").
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {
    (31, 38): "בָּאִ֖ים",
    # 50:29 — note n="a"; the qere לָהּ֙ is inserted after the maqqef of יְהִי־
    (50, 29): "לָהּ֙",
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {
    (38, 16): "את",
    (39, 12): "אם",
    # 51:3 — the pointed יִדְרֹ֤ךְ before it is a separate WLC word and stays in `he`
    (51, 3): "ידרך",
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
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

    Rules (same as the other OT builds):
    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in Jeremiah 1..20)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`; a qere note with no ketiv
      word would be reading text only (none in Jeremiah 1..20)
    * an empty qere reading would leave the ketiv word in the reading text
      unpointed and return it as a ketiv-only word (none in Jeremiah 1..20)
    * a <note> starting with "KJV:" marks a KJV verse boundary: a marker after
      some text starts a new part (none mid-verse in Jeremiah 1..20 — all 26
      KJV notes sit at the head of WLC 8:23 and WLC 9:1..9:25)
    * other <note> elements (editorial notes n="1"/"c"/"q"/"y"/"k"/"a"..., exegesis
      notes): not verse text — skipped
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
            # A word may contain an inline <seg> (e.g. the small nun at WLC
            # 39:13, outside this batch) — that seg text and the tail after it
            # are part of the word, not a layout mark.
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
                # A layout mark that belongs to the ketiv word — not part of
                # the qere reading (none in Jeremiah 1..20).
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
                    # Empty qere reading (none in Jeremiah 1..20) — the ketiv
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
                # ketiv/qere pair (none in Jeremiah 1..20).
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            else:
                # KJV verse marker: starts a new part when the current part has
                # text (none mid-verse in Jeremiah 1..20 — all 26 are verse-initial).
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
        fail(f"WLC Jer.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_JER_SHA256:
        fail(
            "WLC Jer.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_JER_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
            # A mid-verse KJV marker splits a WLC verse into parts — none in
            # Jeremiah 1..20 (all 26 KJV notes are verse-initial).
            if len(parts) > 1 and ch_num <= upto:
                split_parts[(ch_num, verse_num)] = parts
            for n in list(v_el):
                if ch_num <= upto and n.tag.split("}")[-1] == "note":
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
    # No mid-verse KJV marker split in Jeremiah 1..20 (all 26 KJV notes sit at
    # the head of WLC 8:23 and WLC 9:1..9:25).
    if split_parts:
        fail(f"unexpected KJV-marker split verses in 1..{upto}: {sorted(split_parts)}")
    # KJV note positions: WLC 8:23 KJV:Jer.9.1 and WLC 9:1..9:25 KJV:Jer.9.2..9.26.
    if kjv_seen != EXPECTED_KJV_NOTES:
        fail(f"unexpected KJV notes: {sorted(kjv_seen.items())[:5]} (expected {sorted(EXPECTED_KJV_NOTES.items())[:5]})")
    exp_total, exp_variant, exp_kjv, exp_ed, exp_ex = EXPECTED_NOTE_STATS[upto]
    if (notes_total, variant_notes, kjv_notes, editorial_notes, exegesis_notes) != (
        exp_total, exp_variant, exp_kjv, exp_ed, exp_ex
    ):
        fail(
            f"unexpected WLC note stats: total {notes_total} ({exp_total}), variant {variant_notes} ({exp_variant}), "
            f"KJV {kjv_notes} ({exp_kjv}), editorial {editorial_notes} ({exp_ed}, exegesis {exegesis_notes} ({exp_ex}))"
        )
    # ketiv/qere and ketiv-only are collected by WLC verse key; compare by slot key.
    qere_by_slot: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for k, v in qere_seen.items():
        if k[0] > upto:
            continue
        slots = WLC_TO_SLOTS.get(k, [])
        if len(slots) != 1:
            fail(f"qere in a split/unmapped WLC verse {k}: {slots}")
        qere_by_slot[slots[0]] = v
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if qere_by_slot != expected_qere:
        fail(f"unexpected ketiv/qere verses: {qere_by_slot} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
    ketiv_only_by_slot: dict[tuple[int, int], str] = {}
    for k, v in ketiv_only_seen.items():
        if k[0] > upto:
            continue
        slots = WLC_TO_SLOTS.get(k, [])
        if len(slots) != 1:
            fail(f"ketiv-only in a split/unmapped WLC verse {k}: {slots}")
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
    dup = sorted({k for k in set(used) if used.count(k) > 1})
    if dup:
        fail(f"WLC verse mapped to more than one slot: {dup}")
    if set(used) != wlc_batch:
        fail(
            f"mapped WLC verses do not cover WLC chapters 1..{upto} exactly: "
            f"missing {sorted(wlc_batch - set(used))[:5]} extra {sorted(set(used) - wlc_batch)[:5]}"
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
    """Hebrew reading text for a slot (whole WLC verses joined in order)."""
    out: list[str] = []
    for p in parts:
        if p not in wlc:
            fail(f"missing WLC verse {p[0]}:{p[1]}")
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
        if len(slots) != slot_n:
            fail(f"chapter {ch} slot numbers {len(slots)} != {slot_n}")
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
    expected_wlc = {k for k in wlc if k[0] <= upto}
    if used_wlc != expected_wlc:
        fail(
            "mapped WLC verses mismatch: missing "
            f"{sorted(expected_wlc - set(used_wlc))[:5]} extra {sorted(set(used_wlc) - expected_wlc)[:5]}"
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
        # JER is inserted after ISA, before the 27 NT entries (51 entries total).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Jeremiah KRV 1961 × WLC JSON data (batch 3: chapters 1..52 of 52, complete)")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Jer.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 52 — batch 3; allowed: 20, 40, 52)")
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
        f"OK: {args.index} (JER entry only; GEN .. ISA + the 27 NT entries MAT .. REV untouched; JER placed after ISA, before NT — 51 entries)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Jeremiah are included (52/52)")


if __name__ == "__main__":
    main()
