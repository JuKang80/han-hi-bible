#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/1sa.json (사무엘상) chapter by chapter.

Sources (ninth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/1Sam.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 1 Samuel is a 31-chapter Old Testament book and was added in three batches.
    `--upto N` writes chapters 1..N into data/books/1sa.json and sets
    book.chapters = N, book.total_chapters = 31 and book.is_partial = (N < 31).
    Batch 1 is chapters 1..10 (is_partial true), batch 2 is chapters 11..20
    (cumulative 1..20, is_partial true) and the final batch 3 is chapters
    21..31 (cumulative 1..31 — default `--upto 31`, complete, is_partial false).
  * This file now defines all three batches (default `--upto 31`, complete
    31/31). `--upto 10` still rebuilds batch 1; chapter 20 is no longer a
    standalone rebuild boundary because batch 3 reconciles 개역한글 20:42 with
    WLC 21:1 (see verse alignment below).
  * Earlier chapters already in data/books/1sa.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; the single
    documented exception is the 20:42 boundary reconciliation of batch 3
    (extends 20:42's Hebrew text from WLC 20:42 to WLC 20:42 + WLC 21:1 and
    adds he_ref "20:42+21:1"). Any other mismatch aborts the build instead of
    silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 1SA entry only; the GEN, EXO, LEV, NUM,
    DEU, JOS, JDG, RUT entries and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. 1SA is placed after RUT and before the New Testament
    entries so the book list stays in canonical Bible order. data/books/mat.json
    .. rev.json, gen.json .. rut.json are never read or written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Whole book: WLC 1Sam.xml has 811 verses (31 chapters), the pinned
    개역한글(1961) sqlite has 809 rows, and there are 809 slots (no omission,
    ko_omitted: none). The two extra WLC verses are absorbed by two joined
    slots: 개역한글 20:42 = WLC 20:42 + WLC 21:1 and 개역한글 30:30 =
    WLC 30:30 + WLC 30:31.
  * Chapters 1..20 are aligned 1:1 except 개역한글 20:42: batch 2 published
    20:42 with WLC 20:42 only; batch 3 reconciles it to WLC 20:42 + WLC 21:1
    ("he_ref": "20:42+21:1") because the last clause of 개역한글 20:42
    "다윗은 일어나 떠나고 요나단은 성으로 들어오니라" is WLC 21:1
    (וַיָּקׇם וַיֵּלֶךְ וִיהוֹנָתָן בָּא הָעִיר). The Korean text and verse
    numbering of 20:42 are unchanged.
  * Chapters 21..31: WLC 251 verses (16, 23, 28, 23, 44, 25, 12, 25, 11, 31, 13)
    and 개역한글(1961) 249 rows (15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13)
    → 249 slots. Versification differences (he_ref):
      - 개역한글 21:1..15 = WLC 21:2..16         (15 verses, "21:2".."21:16")
      - 개역한글 23:29    = WLC 24:1             (1 verse, "24:1")
      - 개역한글 24:1..22 = WLC 24:2..23         (22 verses, "24:2".."24:23")
      - 개역한글 30:30    = WLC 30:30 + WLC 30:31 (joined, "30:30+30:31")
    Chapters 22, 25, 26, 27, 28, 29, 31 and 30:1..29 are aligned 1:1.
    Cumulative 1..31: 40 he_ref verses (20:42 · 21:1..15 · 23:29 · 24:1..22 ·
    30:30) and 809 slots (KRV 809 · WLC 811).
  * No 개역한글(1961) omission in the whole book (ko_omitted: none).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 1 Samuel: 810/811 verses end with sof pasuq; the single verse
    without sof pasuq in the whole book is 6:19 (kept verbatim as in WLC).
    232/233 verses end with sof pasuq in chapters 1..10, 327/327 in 11..20
    (559/560 in 1..20) and 249/249 slots in 21..31 (both joined slots 20:42
    and 30:30 end with sof pasuq) — 808/809 slots in 1..31 (6:19 is the
    exception).
  * Ketiv/qere: chapters 1..10 have seventeen ketiv/qere verses (eighteen
    pairs) — 2:3 (ולא / וְל֥וֹ), 2:9 (חסידו / חֲסִידָיו֙), 2:10 two pairs
    (מריבו / מְרִיבָ֗יו · עלו / עָלָיו֙), 2:16 (לו / לֹא֙), 3:2 (ועינו /
    וְעֵינָיו֙), 4:13 (יך / יַ֥ד), 5:6 (בעפלים / בַּטְּחֹרִ֔ים), 5:9 (עפלים /
    טְחֹרִֽים), 5:12 (בעפלים / בַּטְּחֹרִ֑ים), 6:4 (עפלי / טְחֹרֵ֣י),
    6:5 (עפליכם / טְחֹרֵיכֶ֜ם), 7:9 (ויעלה / וַיַּעֲלֵ֧הוּ), 8:3 (בדרכו /
    בִּדְרָכָ֔יו), 9:1 (ketiv phrase מבן ימין / מִבִּנְיָמִ֗ין), 9:26 (הגג /
    הַגָּ֣גָה), 10:7 (תבאינה / תָבֹ֛אנָה), 10:21 (למשפחתו /
    לְמִשְׁפְּחֹתָ֔יו). The reading text (qere) goes into `he`; the verse
    keeps ketiv, qere and he_note so the written form is not lost. A ketiv
    phrase written as several consecutive ketiv words (9:1: מבן ימין) is kept
    as one ketiv phrase for its single qere reading.
    Chapters 11..20 have twenty-two more ketiv/qere verses (twenty-four pairs
    — 14:32 and 19:23 have two pairs each): 11:6 (בשמעו / כְּשָׁמְע֖וֹ), 11:9
    (בחם / כְּחֹ֣ם), 12:10 (ויאמר / וַיֹּאמְר֣וּ), 13:8 (וייחל / וַיּ֣וֹחֶל),
    13:19 (אמר / אָמְר֣וּ), 14:27 (ותראנה / וַתָּאֹ֖רְנָה), 14:32 two pairs
    (ויעש / וַיַּ֤עַט · שלל / הַשָּׁלָ֔ל), 15:16 (ויאמרו / וַיֹּ֥אמֶר),
    17:7 (וחץ / וְעֵ֣ץ), 17:23 (ממערות / מִמַּעַרְכ֣וֹת), 18:1 (ויאהבו /
    וַיֶּאֱהָבֵ֥הוּ), 18:6 (לשור / לָשִׁ֣יר), 18:7 (באלפו /
    בַּאֲלָפָ֔יו), 18:9 (עון / עוֹיֵ֣ן), 19:18 (בנוית / בְּנָֽיוֹת),
    19:19 (בנוית / בְּנָי֖וֹת), 19:22 (בנוית / בְּנָי֥וֹת), 19:23 two pairs
    (נוית / נָי֖וֹת · בנוית / בְּנָי֥וֹת), 20:1 (מנוות / מִנָּי֖וֹת), 20:2
    (ketiv phrase לו עשה / לֹֽא־יַעֲשֶׂ֨ה), 20:24 (על / אֶל), 20:38 (החצי /
    הַ֣חִצִּ֔ים).
    Chapters 21..31 have twenty-four more ketiv/qere verses (twenty-eight
    pairs; 21:12, 22:18 and 25:18 have two pairs each). Keys below are the WLC
    verse; the 개역한글 slot is the same except 21:12 → slot 21:11, 21:14 →
    slot 21:13, 24:5 → slot 24:4, 24:9 → slot 24:8 and 24:19 → slot 24:18:
    21:12 (באלפו / בַּאֲלָפָ֔יו · ברבבתו / בְּרִבְבֹתָֽיו), 21:14 (ויתו /
    וַיְתָיו֙), 22:13 (אלו / אֵלָיו֙), 22:15 (לשאול / לִשְׁאָל), 22:17
    (אזנו / אָזְנִ֑י), 22:18 two pairs (לדויג / לְדוֹאֵ֔ג · דויג /
    דּוֹאֵ֣ג), 22:22 (דויג / דּוֹאֵ֣ג), 23:5 (ואנשו / וַאֲנָשָׁ֨יו), 24:5
    (איביך / אֹֽיִבְךָ֙), 24:9 (מן המערה / מֵֽהַמְּעָרָ֔ה), 24:19 (ואת /
    וְאַתָּה֙), 25:3 (כלבו / כָלִבִּֽי), 25:18 two pairs (אבוגיל /
    אֲבִיגַ֡יִל · עשוות / עֲשׂוּיֹת֙), 25:34 (ותבאתי / וַתָּבֹאת֙), 26:5
    (סביבתו / סְבִיבֹתָֽיו), 26:7 two pairs (מראשתו / מְרַאֲשֹׁתָ֑יו ·
    סביבתו / סְבִיבֹתָֽיו), 26:11 (מראשתו / מְרַאֲשֹׁתָ֛יו), 26:16 (מראשתו
    / מְרַאֲשֹׁתָֽיו), 26:22 (החנית / חֲנִ֣ית), 27:4 (יוסף / יָסַ֥ף), 27:8
    (והגרזי / וְהַגִּזְרִ֖י), 28:8 (קסומי / קָֽסֳמִי), 29:5 (ברבבתו /
    בְּרִבְבֹתָֽיו), 30:6 (בנו / בָּנָ֣יו).
    Cumulative 1..31: 63 verses / 70 pairs.
  * No qere-only verse and no ketiv-only verse in 1 Samuel 1..31.
  * Large/small letters: none anywhere in 1 Samuel (no x-large / x-small <seg>).
  * No reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4) anywhere
    in 1 Samuel. No suspended letter either in 1 Samuel 1..31.
  * <note> elements without type="variant" (editorial notes n="1"/"c"/"p"/"a"/
    "q"/"v"/"k"/"y" ...) are editorial notes, not verse text, so they are
    skipped. The <catchWord> child of a variant note is not verse text.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 2:35, 12:13, 22:7, 28:6,
    28:15 and 30:12 and the parentheses in 6:19, 9:9 and 30:5. There are no
    square brackets, 낫표 or ellipsis printed anywhere in 1 Samuel (1961).
  * WLC paseq / maqqef verse counts by 개역한글 slot chapter (1..31), after the
    batch-3 mapping (23:29 = WLC 24:1 moves one maqqef verse from chapter 24
    to 23, and 30:30 = WLC 30:30 + WLC 30:31 joins two maqqef verses into one):
      paseq  2, 3, 1, 1, 2, 3, 4, 0, 5, 2,  1, 4, 2, 6, 0, 2, 5, 3, 1, 7,
             1, 3, 0, 2, 8, 5, 1, 1, 1, 2, 2
             (23 in 1..10 + 31 in 11..20 + 26 in 21..31 = 80)
      maqqef 25, 34, 20, 18, 11, 20, 17, 21, 24, 24,
             15, 22, 18, 42, 31, 20, 51, 24, 22, 41,
             14, 22, 26, 19, 40, 24, 11, 23, 11, 27, 12
             (214 in 1..10 + 286 in 11..20 + 229 in 21..31 = 729;
              WLC chapter totals for 21..31 are 230 — 30:30+30:31 joins two
              maqqef verses into one slot)

Usage (batch 3 — chapters 1..31, complete state):
  python3 scripts/build_1sa_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Sam.xml --upto 31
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
EXPECTED_WLC_1SA_SHA256 = "960432732c22286b82d80b6b25af8d10dc5f2e82a4e5e48b2e3a1b1eea17f3cb"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "1SA"
BOOK_SLUG = "1sa"
BOOK_NAME = "사무엘상"
BOOK_NAME_EN = "1 Samuel"
OSIS_BOOK_ID = "1Sam"
TOTAL_CHAPTERS = 31
BATCH_STEP = 10
# 1 Samuel was added in three batches: batch 1 = chapters 1..10 (is_partial true),
# batch 2 = cumulative chapters 1..20 (is_partial true), final batch 3 =
# cumulative chapters 1..31 (is_partial false, complete). All three batches are
# defined in this build script (default --upto 31, complete). Chapter 20 is not a
# standalone rebuild boundary any more: batch 3 reconciles 개역한글 20:42 with
# WLC 21:1 (joined 20:42+21:1).
BATCH_CHAPTERS = 31
ALLOWED_UPTO = (10, 31)
EXPECTED_WLC_VERSES = 811
EXPECTED_KRV_VERSES = 809
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 1 Samuel: none — the two-book verse count gap (WLC 811 / KRV 809) comes from
# KRV ↔ WLC versification differences starting at chapter 21, not omission.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 31 chapters (WLC 1Sam.xml, 811 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    16, 23, 28, 23, 44, 25, 12, 25, 11, 31, 13,
]
# Chapter verse counts for all 31 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 809 rows; chapters 1..20 match WLC 1:1).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
# Whole book: 809 slots (KRV 809 rows, no omission); WLC 811 verses are
# covered through the 20:42+21:1 and 30:30+30:31 joined slots and the
# 21/23/24/30 chapter-boundary shifts.
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    28, 36, 21, 22, 12, 21, 17, 22, 27, 27,
    15, 25, 23, 52, 35, 23, 58, 30, 24, 42,
    15, 23, 29, 22, 44, 25, 12, 25, 11, 30, 13,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 1 Samuel: 6:19 only — 810/811 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = [(6, 19)]

# WLC verses joined into a single 개역한글 slot with another WLC verse:
#   개역한글 20:42 = WLC 20:42 + WLC 21:1   (개역한글 20:42 끝구절 "다윗은 일어나
#                   떠나고 요나단은 성으로 들어오니라" = WLC 21:1)
#   개역한글 30:30 = WLC 30:30 + WLC 30:31
# 20:42 was published 1:1 (WLC 20:42 only) in batch 2; batch 3 reconciles it.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (20, 42): ((20, 42), (21, 1)),
    (30, 30): ((30, 30), (30, 31)),
}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = {(21, 1), (30, 31)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..20 are aligned 1:1 with WLC except 개역한글 20:42, which absorbs
    WLC 21:1 (joined; "20:42+21:1").
    In chapters 21..31 the WLC chapter boundaries shift twice:
      * 개역한글 21:1..15 = WLC 21:2..16
      * 개역한글 23:29    = WLC 24:1
      * 개역한글 24:1..22 = WLC 24:2..23
      * 개역한글 30:30    = WLC 30:30 + WLC 30:31 (joined; "30:30+30:31")
    Chapters 22, 25..29, 31 and 30:1..29 are aligned 1:1 with WLC.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 1 Samuel (chapters 1..{TOTAL_CHAPTERS})")
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]
    if ch == 21:
        return ((21, v + 1),)      # 개역한글 21:1..15 = WLC 21:2..16
    if ch == 23 and v == 29:
        return ((24, 1),)          # 개역한글 23:29 = WLC 24:1
    if ch == 24:
        return ((24, v + 1),)      # 개역한글 24:1..22 = WLC 24:2..23
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '21:2' (or '20:42+21:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verses whose WLC reference differs from the 개역한글 slot (1..31: 40 verses).
# Chapters 1..20: only 20:42 (WLC 20:42+21:1). Chapters 21..31: 21:1..15,
# 23:29, 24:1..22, 30:30.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key): (wlc_chapter, wlc_verse) -> [(ketiv, qere), ...].
# Chapters 1..10: 17 verses / 18 pairs — 2:3, 2:9, 2:10 (two pairs), 2:16,
# 3:2, 4:13, 5:6, 5:9, 5:12, 6:4, 6:5, 7:9, 8:3, 9:1 (ketiv phrase מבן ימין),
# 9:26, 10:7, 10:21. Chapters 11..20: 22 verses / 24 pairs — 11:6, 11:9,
# 12:10, 13:8, 13:19, 14:27, 14:32 (two pairs), 15:16, 17:7, 17:23, 18:1,
# 18:6, 18:7, 18:9, 19:18, 19:19, 19:22, 19:23 (two pairs), 20:1, 20:2 (ketiv
# phrase לו עשה), 20:24, 20:38. Chapters 21..31 (WLC keys; slot refs differ at
# 21:12→21:11, 21:14→21:13, 24:5→24:4, 24:9→24:8, 24:19→24:18): 24 verses /
# 28 pairs — 21:12 (two pairs), 21:14, 22:13, 22:15, 22:17, 22:18 (two pairs),
# 22:22, 23:5, 24:5, 24:9, 24:19, 25:3, 25:18 (two pairs), 25:34, 26:5,
# 26:7 (two pairs), 26:11, 26:16, 26:22, 27:4, 27:8, 28:8, 29:5, 30:6.
# Cumulative 1..31: 63 verses / 70 pairs.
# No qere-only verse and no ketiv-only verse in 1..31.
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
    # chapters 21..31: twenty-four verses, twenty-eight pairs (WLC verse keys;
    # 21:12→slot 21:11, 21:14→slot 21:13, 24:5→slot 24:4, 24:9→slot 24:8,
    # 24:19→slot 24:18; 21:12·22:18·25:18 have two pairs each)
    (21, 12): [("באלפו", "בַּאֲלָפָ֔יו"), ("ברבבתו", "בְּרִבְבֹתָֽיו")],
    (21, 14): [("ויתו", "וַיְתָיו֙")],
    (22, 13): [("אלו", "אֵלָיו֙")],
    (22, 15): [("לשאול", "לִשְׁאָל")],
    (22, 17): [("אזנו", "אָזְנִ֑י")],
    (22, 18): [("לדויג", "לְדוֹאֵ֔ג"), ("דויג", "דּוֹאֵ֣ג")],
    (22, 22): [("דויג", "דּוֹאֵ֣ג")],
    (23, 5): [("ואנשו", "וַאֲנָשָׁ֨יו")],
    (24, 5): [("איביך", "אֹֽיִבְךָ֙")],
    (24, 9): [("מן המערה", "מֵֽהַמְּעָרָ֔ה")],
    (24, 19): [("ואת", "וְאַתָּה֙")],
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
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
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


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]]]:
    """Return (reading text, ketiv/qere pairs) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in 1 Samuel)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * x-suspended: a suspended letter <seg> nested inside a word — kept as
      part of that word
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv` (1 Sam 9:1 מבן ימין); a qere
      note with no ketiv word is reading text only
    * other <note> elements (editorial notes n="1"/"c"/"p"/"a"...): not verse text
      — skipped
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ref = v_el.attrib.get("osisID", "?")
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            # A word may contain an inline <seg> (e.g. x-suspended / a large
            # letter) — that seg text and the tail after it are part of the
            # word, not a layout mark.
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
            elif typ in ("x-pe", "x-samekh", "x-suspended"):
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
                    fail(f"empty qere in {ref}")
                # A ketiv phrase written as several consecutive ketiv words
                # (e.g. 1 Sam 9:1 מבן ימין) belongs to its single qere reading.
                # A qere without any ketiv word is reading text only — not a
                # ketiv/qere pair.
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            # editorial notes (n="1"/"c"/"p"/"a"/...) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC 1Sam.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_1SA_SHA256:
        fail(
            "WLC 1Sam.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_1SA_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts = v_el.attrib["osisID"].split(".")
            if int(parts[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts[2])
            text, pairs = parse_wlc_verse(v_el)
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
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if expected_loaded_qere != expected_qere:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {expected_qere})")
    return verses, digest, qere_seen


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

    # 개역한글 slot → WLC verse mapping for the loaded batch (chapters 1..upto).
    omitted = {(c, v) for (c, v) in EXPECTED_KO_OMITTED if c <= upto}
    slot_batch = {
        (ch, v)
        for ch in range(1, upto + 1)
        for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1] + 1)
    }
    if len(slot_batch) != sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:upto]):
        fail("slot batch size mismatch")
    if not omitted.issubset(slot_batch):
        fail(f"omitted KRV verse is not a slot: {sorted(omitted - slot_batch)}")
    if krv_batch != slot_batch - omitted:
        missing = sorted((slot_batch - omitted) - krv_batch)
        extra = sorted(krv_batch - (slot_batch - omitted))
        fail(f"KRV batch does not match slots minus omissions: missing {missing[:5]} extra {extra[:5]}")
    used = [r for slot in sorted(slot_batch) for r in wlc_refs_for(*slot)]
    if len(used) != len(set(used)):
        fail("duplicate WLC verse used by slot mapping")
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


def build_verse(ch: int, v: int, ko: str | None, he: str, pairs: list[tuple[str, str]],
                he_ref: str | None = None) -> dict:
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
    if he_ref is not None:
        entry["he_ref"] = he_ref
        if "+" in he_ref:
            notes.append(MERGED_REF_NOTE_TEMPLATE.format(
                ko_ref=f"{ch}:{v}", wlc_ref=he_ref, wlc_list=he_ref.replace("+", "와 ")))
        else:
            notes.append(VERSE_REF_NOTE_TEMPLATE.format(ko_ref=f"{ch}:{v}", wlc_ref=he_ref))
    if notes:
        entry["he_note"] = " ".join(notes)
    return entry


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int) -> list[dict]:
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    used_wlc: set[tuple[int, int]] = set()
    for ch in range(1, upto + 1):
        slot_n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in range(1, slot_n + 1) if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in range(1, slot_n + 1):
            refs = wlc_refs_for(ch, v)
            for r in refs:
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                if r in used_wlc:
                    fail(f"WLC verse {r[0]}:{r[1]} is mapped twice")
                used_wlc.add(r)
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            pairs = [p for rr in refs for p in qere_seen.get(rr, [])]
            he = " ".join(wlc[r] for r in refs)
            he_ref = wlc_ref_label(refs) if refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, ko, he, pairs, he_ref))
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
    wlc, wlc_sha, qere_seen = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto)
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
    return data


# Batch 3 reconciles the one boundary verse published before the shift was
# known: 개역한글 20:42 also carries WLC 21:1 (the clause "다윗은 일어나 떠나고
# 요나단은 성으로 들어오니라"). Batch 2 had mapped 20:42 to WLC 20:42 only, so
# the rebuilt 20:42 extends `he` to WLC 20:42 + " " + WLC 21:1 and adds
# he_ref "20:42+21:1". Korean text and verse numbering are unchanged.
RECONCILED_SLOTS: set[tuple[int, int]] = {(20, 42)}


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
        old_ch = old_chapters[i]
        new_ch = data["chapters"][i]
        if old_ch == new_ch:
            continue
        if old_ch.get("chapter") != 20 or new_ch.get("chapter") != 20:
            fail(f"existing chapter {i + 1} content differs from rebuilt source — aborting")
        if (old_ch.get("verse_count") != new_ch.get("verse_count")
                or old_ch.get("ko_count") != new_ch.get("ko_count")
                or old_ch.get("he_count") != new_ch.get("he_count")
                or old_ch.get("omitted_ko_verses") != new_ch.get("omitted_ko_verses")):
            fail("existing chapter 20 counts differ from rebuilt source — aborting")
        old_vs = old_ch.get("verses", [])
        new_vs = new_ch.get("verses", [])
        if len(old_vs) != len(new_vs):
            fail("existing chapter 20 verse count differs from rebuilt source — aborting")
        for ov, nv in zip(old_vs, new_vs):
            if ov == nv:
                continue
            if (20, ov.get("v")) not in RECONCILED_SLOTS:
                fail(f"existing chapter 20 verse {ov.get('v')} content differs from rebuilt source — aborting")
            ok = (
                ov.get("v") == nv.get("v") == 42
                and ov.get("ko") == nv.get("ko")
                and ov.get("ko_omitted") == nv.get("ko_omitted")
                and "ketiv" not in ov and "qere" not in ov
                and "he_ref" not in ov
                and isinstance(ov.get("he"), str) and isinstance(nv.get("he"), str)
                and nv["he"].startswith(ov["he"] + " ")
                and nv.get("he_ref") == "20:42+21:1"
            )
            if not ok:
                fail(f"existing chapter 20 verse {ov.get('v')} content differs from rebuilt source — aborting")
        print("NOTE: reconciled previously published 20:42 with WLC 21:1 (he_ref 20:42+21:1; Korean text unchanged)")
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
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend 1 Samuel KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/1Sam.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 31 complete; allowed boundaries 10 and 31 — 20:42 absorbs WLC 21:1 so chapter 20 is not a standalone boundary)")
    ap.add_argument("--out", default=f"data/books/{BOOK_SLUG}.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data = build(args.krv, args.wlc, args.upto)
    old_n = check_existing_output(args.out, data, args.upto)
    write_json(args.out, data)
    update_index(args.index, build_index_entry(data["counts"]))

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']}/{TOTAL_CHAPTERS} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} (previously {old_n} chapters)"
    )
    print(
        f"OK: {args.index} (1SA entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + the 27 NT entries MAT .. REV untouched; 1SA placed after RUT, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 1 Samuel are included (31/31)")


if __name__ == "__main__":
    main()
