#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/2ch.json (역대하 / 2 Chronicles) chapter by chapter.

Sources (fourteenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/2Chr.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 2 Chronicles is a 36-chapter Old Testament book and is added in batches.
    `--upto N` writes chapters 1..N into data/books/2ch.json and sets
    book.chapters = N, book.total_chapters = 36 and book.is_partial = (N < 36).
    Batch 1 was chapters 1..10 (220 slots, is_partial true); batch 2 was
    chapters 1..20 (430 slots, is_partial true); batch 3 was chapters 1..30
    (660 slots, is_partial true); batch 4 (this script's default) is 1..36
    (822 slots, complete, is_partial false).
    Batch boundaries are defined by ALLOWED_UPTO = (10, 20, 30, 36).
  * Earlier chapters already in data/books/2ch.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 2CH entry only; the GEN .. 1CH entries
    (first thirteen OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. 2CH is placed after 1CH and before the New Testament
    entries so the book list stays in canonical Bible order.
    data/books/mat.json .. rev.json, gen.json .. 1ch.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Whole book: WLC 2Chr.xml has 822 verses (36 chapters); the pinned
    개역한글(1961) sqlite has 822 rows. Chapter verse counts agree everywhere
    except two versification shifts: ch1-2 (KRV ch1 17 / ch2 18 vs WLC ch1 18
    / ch2 17 — handled in batch 1 below) and ch13-14 (KRV ch13 22 / ch14 15
    vs WLC ch13 23 / ch14 14 — handled in batch 2 below).
  * Chapters 1..10 (batch 1): 개역한글 1:1..17 = WLC 1:1..17 (aligned 1:1,
    no he_ref), then KRV 2:1 = WLC 1:18 and KRV 2:2..18 = WLC 2:1..17 (18
    he_ref verses in chapter 2). Confirmed by the WLC KJV cross-reference
    notes (WLC 1:18 → KJV 2Chr.2.1, WLC 2:1 → KJV 2Chr.2.2 … WLC 2:17 → KJV
    2Chr.2.18) and the matching content (WLC 1:18 וַיֹּאמֶר שְׁלֹמֹה לִבְנוֹת
    בַּיִת = KRV 2:1 솔로몬이 여호와의 이름을 위하여 전을 건축하고 …; WLC 2:1
    וַיִּסְפֹּר שְׁלֹמֹה שִׁבְעִים אֶלֶף אִישׁ סַבָּל = KRV 2:2 솔로몬이
    이에 담군 칠만 …). Chapters 3..10 are aligned 1:1 with WLC (no he_ref).
  * Chapters 11..20 (batch 2): chapters 11, 12 and 13:1..22 are aligned 1:1
    with WLC 11:1..23, 12:1..16, 13:1..22 (no he_ref; chapter 13 has 22 KRV
    slots vs 23 WLC verses). Then the ch13-14 boundary shifts: KRV 14:1 = WLC
    13:23 and KRV 14:2..15 = WLC 14:1..14 (15 he_ref verses in chapter 14) —
    confirmed by the WLC KJV cross-reference notes (WLC 13:23 → KJV
    2Chr.14.1, WLC 14:1 → KJV 2Chr.14.2 … WLC 14:14 → KJV 2Chr.14.15) and
    the matching content (WLC 13:23 וַיִּשְׁכַּב אֲבִיָּה עִם־אֲבֹתָיו …
    = KRV 14:1 아비야가 그 열조와 함께 자매 다윗성에 장사되고 …; WLC 14:1
    וַיַּעַשׂ אָסָא הַטּוֹב וְהַיָּשָׁר = KRV 14:2 아사가 그 하나님 여호와
    보시기에 선과 정의를 행하여; WLC 14:14 וְגַם־אָהֳלֵי מִקְנֶה הִכּוּ … =
    KRV 14:15 또 짐승 지키는 천막을 치고 …). Chapters 15..36 are aligned
    1:1 with WLC (no he_ref).
  * Chapters 1..10 hold 220 slots (17, 18, 17, 22, 14, 42, 22, 18, 31, 19) =
    220 KRV rows = 220 WLC verses (18, 17, 17, 22, 14, 42, 22, 18, 31, 19).
    Chapters 11..20 hold 210 slots (23, 16, 22, 15, 19, 14, 19, 34, 11, 37)
    = 210 KRV rows = 210 WLC verses (23, 16, 23, 14, 19, 14, 19, 34, 11, 37).
    Chapters 21..30 hold 230 slots (20, 12, 21, 27, 28, 23, 9, 27, 36, 27)
    = 230 KRV rows = 230 WLC verses (the same counts: 21..30 are 1:1).
    Chapters 31..36 hold 162 slots (21, 33, 25, 33, 27, 23)
    = 162 KRV rows = 162 WLC verses (the same counts: 31..36 are 1:1).
    Cumulative 1..36: 822 slots, 822 KRV rows, 822 WLC verses (whole book).
  * No 개역한글(1961) omission anywhere in 2 Chronicles 1..36 (ko_omitted: none;
    all 36 chapters are contiguous 1..N and the sqlite has all 822 rows).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 2 Chronicles: all 822 verses end with sof pasuq (no exception in
    the whole book; 220/220 in chapters 1..10, 430/430 in 1..20, 660/660 in
    1..30, 822/822 in 1..36).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..10 have 9 ketiv/qere verses (9 pairs; slot = WLC verse, since
    no ketiv/qere verse is in the shifted chapters 1..2) — 3:17 (הימיני +
    הַיְמָנִי֙), 4:11 (חירם + חוּרָ֗ם), 5:12 (מחצררים + מַחְצְרִ֖ים), 5:13
    (למחצצרים + לַמְחַצְּרִ֨ים), 7:6 (מחצצרים + מַחְצְרִ֣ים), 8:10 (הנציבים +
    הַנִּצָּבִ֛ים), 8:18 (אוניות + אֳנִיּ֗וֹת), 9:10 (חירם + חוּרָם֙), 9:29
    (יעדי + יֶעְדּ֣וֹ). Chapters 11..20 add 6 ketiv/qere verses (6 pairs;
    none in the shifted chapter 14) — 11:18 (בן + בַּת), 13:14 (מחצצרים +
    מַחְצְרִ֖ים), 13:19 (עפרון + עֶפְרַ֖יִן), 17:8 (ושמרימות + וּשְׁמִֽירָמ֡וֹת),
    18:8 (מיכהו + מִיכָ֥יְהוּ), 18:33 (ידיך + יָדְךָ֛). Chapters 21..30 add
    11 ketiv/qere verses (11 pairs; all 1:1, no shifted chapters) — 24:25
    (במחליים + בְּמַחֲלוּיִ֣ם), 24:27 (ורב + יִ֧רֶ֞ב), 25:17 (לך + לְכָ֖ה), 26:3
    (יכיליה + יְכָלְיָ֖ה), 26:7 (הערביים + הָֽעַרְבִ֛ים), 26:11 (יעואל +
    יְעִיאֵ֣ל), 26:21 (החפשות + הַֽחָפְשִׁית֙), 29:8 (לזועה + לְזַֽעֲוָה֙),
    29:13 (ויעואל + וִיעִיאֵ֑ל), 29:14 (יחואל + יְחִיאֵ֣ל), 29:28 (מחצצרים +
    מַחְצְרִ֑ים). Chapters 31..36 add 12 ketiv/qere verses (12 pairs; all 1:1)
    — 31:12 (כונניהו + כָּֽנַנְיָ֣הוּ), 31:13 (כונניהו + כָּֽנַנְיָ֨הוּ֙), 32:21
    (ומיציאו + וּמִֽיצִיאֵ֣י), 33:16 (ויכן + וַיִּ֨בֶן֙), 34:5 (מזבחותים +
    מִזְבְּחוֹתָ֑ם), 34:6 (בהר בתיהם + בְּחַרְבֹתֵיהֶ֖ם), 34:9 (וישבי +
    וַיָּשֻׁ֖בוּ), 34:22 (תוקהת + תָּקְהַ֗ת), 34:25 (ויקטירו + וַֽיְקַטְּרוּ֙),
    35:3 (המבונים + הַמְּבִינִ֨ים), 35:9 (וכונניהו + וְ֠כָֽנַנְיָהוּ), 36:17
    (כשדיים + כַּשְׂדִּ֗ים). Exact pointed forms live in EXPECTED_QERE below.
    Cumulative 1..36: 38 verses / 38 pairs (whole book). No ketiv-only (empty
    qere) verse and no qere-only verse anywhere in 2 Chronicles.
  * Large/small letters: none anywhere in 2 Chronicles (no x-large / x-small
    <seg>). No reversed nun (U+05C6 ׆), no puncta extraordinaria (U+05C4), no
    suspended letter, and no x-ketiv maqqef <seg> anywhere in 2 Chronicles.
  * <note> elements without type="variant" (editorial notes n="1"/n="c"/"y"/
    "n"/"q"/"p", exegesis notes, KJV cross-reference notes ...) are editorial
    notes, not verse text, so they are skipped. The <catchWord> child of a
    variant note is not verse text. Chapters 1..10 have 21 such notes: 18 KJV
    cross-reference notes (WLC 1:18, WLC 2:1..17), 2 editorial notes n="c"
    (6:16 · 6:39) and 1 editorial note n="y" (8:10). Chapters 11..20 add 21:
    15 KJV cross-reference notes (WLC 13:23, WLC 14:1..14), 4 editorial notes
    n="c" (12:7 · 18:10 · 20:9) / n="1" (16:4) and 2 exegesis notes (20:1 ·
    20:35). Chapters 21..30 add 7: 3 exegesis notes (24:4 · 26:8 · 30:3) and
    4 editorial notes n="1" (26:22) / n="y" (29:28) / n="c" (30:3 · 30:6).
    Chapters 31..36 add 8 editorial notes: n="p" (31:1), n="y" (31:12 ·
    34:25), n="n" and n="q" (35:4 · 36:14) and n="1" (35:15). Cumulative
    1..36: 57 notes — 33 KJV cross-reference notes (18 in 1..10 + 15 at WLC
    13:23, 14:1..14), 5 exegesis notes and 19 other editorial notes.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 2:7, 2:14, 9:7 and 24:14
    and the parentheses in 9:10 (opening) and 9:11 (closing). Chapters 1..36
    have no square bracket, no ellipsis, no 낫표 and no period `.` (11..20 add
    no punctuation; 21..30 add only the comma at 24:14; 31..36 add nothing).
  * WLC paseq / maqqef verse counts by 개역한글 slot chapter:
      chapters 1..10  — paseq   2, 2, 1, 3, 1, 6, 3, 2, 3, 1 (24)
                        maqqef 16, 14, 12, 16, 13, 38, 20, 16, 30, 15 (190)
      chapters 11..20 — paseq   0, 3, 3, 1, 2, 1, 1, 2, 1, 4 (18)
                        maqqef 22, 16, 18, 13, 17, 14, 15, 28, 10, 31 (184)
      chapters 21..30 — paseq   5, 0, 3, 5, 1, 3, 0, 1, 0, 4 (22)
                        maqqef 20, 12, 20, 25, 26, 22, 8, 24, 33, 25 (215)
      chapters 31..36 — paseq   2, 2, 2, 6, 3, 1 (16)
                        maqqef 17, 32, 20, 31, 20, 19 (139)
      cumulative 1..36 — paseq 80 · maqqef 728

Usage (batch 4 — chapters 1..36, complete):
  python3 scripts/build_2ch_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Chr.xml --upto 36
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
EXPECTED_WLC_2CH_SHA256 = "507294e8ca0fcf31ec25fe62fa24a7f2581f53116519bf08cfe96ff85e9c99fb"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "2CH"
BOOK_SLUG = "2ch"
BOOK_NAME = "역대하"
BOOK_NAME_EN = "2 Chronicles"
OSIS_BOOK_ID = "2Chr"
TOTAL_CHAPTERS = 36
BATCH_STEP = 10
# 2 Chronicles is built in batches: batch 1 = chapters 1..10 (is_partial true),
# batch 2 = chapters 1..20 (is_partial true), batch 3 = chapters 1..30
# (is_partial true), batch 4 (this script's default) = 1..36 (complete,
# is_partial false).
BATCH_CHAPTERS = 36
ALLOWED_UPTO = (10, 20, 30, 36)
EXPECTED_WLC_VERSES = 822
EXPECTED_KRV_VERSES = 822
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 2 Chronicles: none — the sqlite has all 822 rows (36 contiguous chapters) and
# WLC 2Chr.xml has 822 verses. The ch1-2 and ch13-14 versification shifts are
# numbering differences only (both mapped in wlc_refs_for below).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 36 chapters (WLC 2Chr.xml, 822 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    18, 17, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 23, 14, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]
# Chapter verse counts for all 36 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 822 rows; ch1 17 vs WLC 18 and ch2 18 vs WLC 17
# differ — mapped in wlc_refs_for below; ch13 22 vs WLC 23 and ch14 15 vs
# WLC 14 also differ — mapped in wlc_refs_for below).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    17, 18, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 22, 15, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots
# in 2 Chronicles). Chapter 1 has 17 slots (WLC 1:1..17), chapter 2 has 18
# slots (slot 2:1 = WLC 1:18, slots 2:2..18 = WLC 2:1..17); ch3..13 are 1:1
# (chapter 13 has 22 slots = WLC 13:1..22); chapter 14 has 15 slots (slot
# 14:1 = WLC 13:23, slots 14:2..15 = WLC 14:1..14); ch15..36 are 1:1.
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    17, 18, 17, 22, 14, 42, 22, 18, 31, 19,
    23, 16, 22, 15, 19, 14, 19, 34, 11, 37,
    20, 12, 21, 27, 28, 23, 9, 27, 36, 27,
    21, 33, 25, 33, 27, 23,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 2 Chronicles: none — all 822 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


# 2 Chronicles 1..36 has no joined slot (no slot carries two WLC verses);
# the versification shifts are the chapter 1→2 and 13→14 boundaries
# (chapters 21..36 are aligned 1:1 with WLC).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10: KRV 1:1..17 = WLC 1:1..17 (aligned 1:1, no he_ref), then
    KRV 2:1 = WLC 1:18 and KRV 2:2..18 = WLC 2:1..17 (18 he_ref verses in
    chapter 2) — confirmed by the WLC KJV cross-reference notes (WLC 1:18 →
    KJV 2Chr.2.1, WLC 2:1 → KJV 2Chr.2.2 … WLC 2:17 → KJV 2Chr.2.18) and the
    matching content. Chapters 3..10 are aligned 1:1 with WLC (no he_ref).
    Chapters 11..20: chapters 11, 12 and 13:1..22 are aligned 1:1 with WLC,
    then KRV 14:1 = WLC 13:23 and KRV 14:2..15 = WLC 14:1..14 (15 he_ref
    verses in chapter 14) — confirmed by the WLC KJV cross-reference notes
    (WLC 13:23 → KJV 2Chr.14.1, WLC 14:1 → KJV 2Chr.14.2 … WLC 14:14 → KJV
    2Chr.14.15) and the matching content. Chapters 15..36 are aligned 1:1
    with WLC (no he_ref).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 2 Chronicles (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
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
    """he_ref string for a verse mapping: '5:27' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (chapters 1..36): KRV 2:1 = WLC 1:18 and KRV
# 2:2..18 = WLC 2:1..17 (18 he_ref verses in chapter 2); KRV 14:1 = WLC 13:23
# and KRV 14:2..15 = WLC 14:1..14 (15 he_ref verses in chapter 14); all other
# chapters of 1..36 are aligned 1:1 with WLC (no he_ref). Cumulative: 33
# (21..36 add none).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key; build matches qere_seen by WLC verse and
# verify uses slot keys — see verify_2ch_data.py):
# (chapter, verse) -> [(ketiv, qere), ...]. Chapters 1..10: 9 verses / 9 pairs
# — 3:17, 4:11, 5:12, 5:13, 7:6, 8:10, 8:18, 9:10, 9:29 (all in chapters 3..9
# where slot = WLC verse; none in the shifted chapters 1..2). Chapters 11..20
# add 6 verses / 6 pairs — 11:18, 13:14, 13:19, 17:8, 18:8, 18:33 (none in the
# shifted chapter 14, so slot = WLC verse for all six). Chapters 21..30 add
# 11 verses / 11 pairs — 24:25, 24:27, 25:17, 26:3, 26:7, 26:11, 26:21, 29:8,
# 29:13, 29:14, 29:28 (all 1:1). Chapters 31..36 add 12 verses / 12 pairs —
# 31:12, 31:13, 32:21, 33:16, 34:5, 34:6, 34:9, 34:22, 34:25, 35:3, 35:9,
# 36:17 (all 1:1). Cumulative 1..36: 38 verses / 38 pairs.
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
# Verses with a qere reading and no ketiv word (variant note only): none
# anywhere in 2 Chronicles.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."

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


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]], list[str]]:
    """Return (reading text, ketiv/qere pairs) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in 2 Chronicles)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words) belongs to the
      ketiv word being read, not to the reading text — skipped (none in 1 Chr)
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`
    * <catchWord> inside a variant note is not verse text — skipped
    * other <note> elements (editorial notes n="1"/"c"/"p"/"a"..., exegesis
      notes, KJV cross-reference notes ...): not verse text — skipped
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    ref = v_el.attrib.get("osisID", "?")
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
                    # Empty qere reading — the ketiv word stays in the reading
                    # text as written and is recorded as ketiv-only (no `qere`).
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
                # ketiv/qere pair.
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            # editorial notes (n="1"/"c"/"p"/"a"/..., exegesis, KJV xref) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC 2Chr.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_2CH_SHA256:
        fail(
            "WLC 2Chr.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_2CH_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts = v_el.attrib["osisID"].split(".")
            if int(parts[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts[2])
            text, pairs, ketiv_only = parse_wlc_verse(v_el)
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
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            # a variant note with a qere reading and no ketiv word
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if expected_loaded_qere != expected_qere:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_seen != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_seen} (expected {expected_loaded_ketiv_only})")
    return verses, digest, qere_seen, ketiv_only_seen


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
                he_ref: str | None = None, ketiv_only: str | None = None) -> dict:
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


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int,
                   ketiv_only_seen: dict | None = None) -> list[dict]:
    ketiv_only_seen = ketiv_only_seen or {}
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
            r = refs[0]
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            pairs = [p for rr in refs for p in qere_seen.get(rr, [])]
            ketiv_only = " ".join(ketiv_only_seen[rr] for rr in refs if rr in ketiv_only_seen) or None
            he = " ".join(wlc[r] for r in refs)
            he_ref = wlc_ref_label(refs) if refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, ko, he, pairs, he_ref, ketiv_only))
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
    wlc, wlc_sha, qere_seen, ketiv_only_seen = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto, ketiv_only_seen)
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
        # 2CH is the last OT book added so far, so it lands after 1CH and before NT.
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend 2 Chronicles KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/2Chr.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 36 — final complete batch; batch boundaries 10, 20, 30, 36)")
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
        f"OK: {args.index} (2CH entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + the 27 NT entries MAT .. REV untouched; 2CH placed after 1CH, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 2 Chronicles are included (36/36)")


if __name__ == "__main__":
    main()
