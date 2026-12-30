#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/1ch.json (역대상 / 1 Chronicles) chapter by chapter.

Sources (thirteenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/1Chr.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 1 Chronicles is a 29-chapter Old Testament book and is added in batches.
    `--upto N` writes chapters 1..N into data/books/1ch.json and sets
    book.chapters = N, book.total_chapters = 29 and book.is_partial = (N < 29).
    Batch 1 is chapters 1..10; batch 2 is chapters 1..20 (is_partial true);
    batch 3 (29, this script's current default) completes the book
    (is_partial false). Batch boundaries are defined by
    ALLOWED_UPTO = (10, 20, 29).
  * Earlier chapters already in data/books/1ch.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 1CH entry only; the GEN .. 2KI entries
    (first twelve OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. 1CH is placed after 2KI and before the New Testament
    entries so the book list stays in canonical Bible order.
    data/books/mat.json .. rev.json, gen.json .. 2ki.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..5, 7..11, 13..15 and 17..29: 개역한글(1961) and WLC 4.20
    share the same chapter:verse numbering (aligned 1:1, no he_ref), except
    that 개역한글 16:13 has no row of its own (see below). Chapters 21..29
    are aligned 1:1 (both 30, 19, 32, 31, 31, 32, 34, 21, 30 = 260 verses).
  * Chapter 6: versification shift — KRV ch6 has 81 verses (WLC 6 has 66) and
    WLC ch5 has 41 verses (KRV ch5 has 26). KRV 6:1..15 = WLC 5:27..41 (15
    verses, KJV 1Chr.6.1..6.15) and KRV 6:16..81 = WLC 6:1..66 (66 verses, KJV
    1Chr.6.16..6.81) — 81 he_ref verses, confirmed by the WLC KJV
    cross-reference notes (WLC 5:27 → KJV 1Chr.6.1 … WLC 5:41 → KJV 1Chr.6.15,
    WLC 6:1 → KJV 1Chr.6.16 … WLC 6:66 → KJV 1Chr.6.81) and the matching
    content (WLC 5:27 בְּנֵי לֵוִי גֵּרְשׁוֹן קְהָת וּמְרָרִי = KRV 6:1
    레위의 아들들은 게르손과 그핫과 므라리요; WLC 6:1 = KRV 6:16 레위의
    아들들은 게르손과 그핫과 므라리며).
  * Chapter 12: 개역한글(1961) has 40 verses, WLC has 41. KRV 12:4 prints
    WLC 12:4 + 12:5 together (기브온 사람 … 이스마야며 / 또 예레미야와 야하시엘과
    요하난과 그데라 사람 요사밧과 = WLC 12:4 יִשְׁמַעְיָה הַגִּבְעוֹנִי … +
    12:5 וְיִרְמְיָה וְיַחֲזִיאֵל וְיוֹחָנָן וְיוֹזָבָד הַגְּדֵרָתִי), so slot
    12:4 = WLC 12:4+12:5 (he_ref "12:4+12:5", WLC 12:5 is merged into it) and
    KRV 12:5..40 = WLC 12:6..41 (36 shifted verses, he_ref "12:6".."12:41") —
    37 he_ref verses in chapter 12. The WLC KJV cross-reference notes confirm
    it: WLC 12:5 → KJV 1Chr.12.4 … WLC 12:41 → KJV 1Chr.12.40; WLC 12:1..4
    correspond to KJV 12:1..3. Content also matches (WLC 12:6 qere הַחֲרוּפִי
    = KRV 12:5 하룹 사람, WLC 12:7 הַקָּרְחִים = KRV 12:6 고라 사람들).
  * Chapter 16: 개역한글(1961) has 42 rows numbered 1..12, 14..43; the pinned
    sqlite has no 16:13 row. KLCCL (`klccl.org/bible/1ch/16.html`) prints
    16:13 as "상동" (ditto — same as verse 12) and KRV 16:12 already carries
    the combined wording (그 종 이스라엘의 후손 곧 택하신 야곱의 자손 … = WLC
    16:13 זֶרַע יִשְׂרָאֵל עַבְדּוֹ בְּנֵי יַעֲקֹב בְּחִירָיו + WLC 16:12
    זִכְרוּ נִפְלְאֹתָיו …). Following the Joshua 2:13 precedent (개역한글
    1961 prints 2:13 as "12절과 상동"), slot 16:13 is kept with ko null,
    ko_omitted true and he carrying WLC 16:13 (1:1 numbering, no he_ref), while
    slot 16:12 carries WLC 16:12 and slots 16:14..43 carry WLC 16:14..43.
  * Whole book: WLC 1Chr.xml has 943 verses (29 chapters); the pinned
    개역한글(1961) sqlite has 941 rows (KRV ch5 26 / WLC 41, KRV ch6 81 / WLC
    66, KRV ch12 40 / WLC 41, KRV ch16 42 / WLC 43; ch16 lacks the row 16:13).
    Chapters 1..20 hold 682 slots (KRV numbering: 421 + 261; 16:13 counted
    as a slot), 681 KRV rows (16:13 omitted) covering 683 WLC verses
    (421 + 262; ch12 slot 12:4 carries WLC 12:4+12:5). Chapters 21..29 add
    260 slots (30, 19, 32, 31, 31, 32, 34, 21, 30 — KRV 260 rows, WLC 260
    verses, aligned 1:1). Whole book: 942 slots, 941 KRV rows, 943 WLC verses.
  * No 개역한글(1961) omission except 16:13 (상동 · ko_omitted 1 verse).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 1 Chronicles: all 943 verses end with sof pasuq (no exception in
    the whole book; 942/942 slots, slot 16:13 included).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..10 have 19 ketiv/qere verses (20 pairs: 7:34 has two pairs) —
    1:11, 1:46, 1:51, 2:16, 2:55, 3:24, 4:7, 4:20, 4:41, 6:11 (= KRV slot
    6:26), 6:20 (= KRV slot 6:35), 7:1, 7:10, 7:31, 7:34 (two pairs), 8:25,
    9:4 (ketiv phrase בנימן + qere two words בָּנִי מִן), 9:33, 9:35.
    Chapters 11..20 have 13 ketiv/qere verses (13 pairs, WLC numbering) —
    11:11, 11:17, 11:20, 11:44, 12:3, 12:6 (= KRV slot 12:5), 12:16 (= slot
    12:15), 12:19 (= slot 12:18), 14:1, 14:10, 15:24, 18:10, 20:5.
    Chapters 21..29 have 8 ketiv/qere verses (8 pairs, WLC numbering = KRV
    slot, 1:1) — 22:7, 23:9, 24:24, 25:1, 26:25, 27:12 (qere carries a paseq:
    לַבֵּ֣ן ׀יְמִינִ֑י), 27:29, 29:16.
    Exact pointed forms live in EXPECTED_QERE below.
    Whole book: 40 ketiv/qere verses / 41 pairs. No ketiv-only (empty qere)
    verse and no qere-only verse anywhere in 1 Chronicles.
  * Large/small letters: none anywhere in 1 Chronicles (no x-large / x-small
    <seg>). No reversed nun (U+05C6 ׆), no puncta extraordinaria (U+05C4), no
    suspended letter, and no x-ketiv maqqef <seg> anywhere in 1 Chronicles.
  * <note> elements without type="variant" (editorial notes n="1"/"a"/...,
    exegesis notes, KJV cross-reference notes ...) are editorial notes, not
    verse text, so they are skipped. The <catchWord> child of a variant note
    is not verse text. Chapters 1..10 have 85 such notes: 81 KJV cross-
    reference notes (WLC 5:27..41 and 6:1..66), 2 exegesis notes (2:52 הָ/רֹאֶ֖ה
    · 5:9 לְב֣וֹא) and 2 editorial notes (3:1 n="1" · 10:9 n="1").
    Chapters 11..20 have 42 more: 37 KJV cross-reference notes (WLC 12:5..41),
    2 exegesis notes (15:13 · 20:4) and 3 editorial notes (11:13 n="1" ·
    11:20 n="c" · 17:22 n="c"). Chapters 21..29 have 1 note only: an
    editorial note n="y" at 25:1 (Yathir reading — not verse text). Whole
    book: 128 non-variant notes — 118 KJV cross-reference notes (81 + 37,
    none in 21..29), 4 exegesis notes, 6 editorial notes (2 + 3 + 1).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 1:1, 1:2, 1:3, 1:4, 1:24,
    1:25, 1:26, 3:16, 3:21, 9:24, 16:20, 16:24, 21:12, 21:23, 28:2, 29:3,
    29:5 (whole book 17 comma verses), the parentheses in 5:1 (opening) and
    5:2 (closing), and source spellings such as 5:2 `났을찌라도`, 8:1/8:2
    `세째` `네째`, 9:9 `륙인`, 12:35 `륙백`, 12:40 `무수히`, `할찌어다` (16장).
    Whole book: no square bracket, no ellipsis, no 낫표 and no period `.`.
  * WLC paseq / maqqef verse counts by 개역한글 slot chapter:
      chapters 1..10 — paseq   1, 2, 1, 2, 2, 0, 0, 1, 2, 1 (12)
                        maqqef 21, 38, 9, 26, 17, 56, 16, 16, 34, 14 (247)
      chapters 11..20 — paseq   1, 4, 2, 0, 4, 1, 2, 1, 1, 3 (19)
                         maqqef 35, 27, 14, 10, 18, 28, 27, 15, 18, 8 (200)
      chapters 21..29 — paseq   4, 3, 0, 2, 0, 2, 3, 2, 6 (22)
                         maqqef 28, 13, 16, 9, 8, 16, 27, 19, 26 (162)
      whole book — paseq 53, maqqef 609
      (slot chapter 5 = WLC 5:1..26 only; slot chapter 6 = WLC 5:27..41 +
      WLC 6:1..66; slot chapter 12 = WLC 12:1..3, 12:4+12:5, 12:6..41)

Usage (batch 3 — chapters 1..29, complete):
  python3 scripts/build_1ch_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Chr.xml --upto 29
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
EXPECTED_WLC_1CH_SHA256 = "8b59992b6607c6ca0fc423813be8cc244f011c1da32bc8485c0c0f581a897ed4"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "1CH"
BOOK_SLUG = "1ch"
BOOK_NAME = "역대상"
BOOK_NAME_EN = "1 Chronicles"
OSIS_BOOK_ID = "1Chr"
TOTAL_CHAPTERS = 29
BATCH_STEP = 10
# 1 Chronicles is built in batches: batch 3 (this script's default) = chapters
# 1..29 (is_partial false, complete). Batch 1 was 1..10; batch 2 was 1..20.
BATCH_CHAPTERS = 29
ALLOWED_UPTO = (10, 20, 29)
EXPECTED_WLC_VERSES = 943
EXPECTED_KRV_VERSES = 941
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 1 Chronicles: 16:13 only — 개역한글(1961) prints 16:13 as "상동" (ditto, as
# verse 12) and the sqlite has no 16:13 row; kept as a slot with ko null
# (following the Joshua 2:13 precedent). ch5/ch6 and ch12 differ by verse
# numbering only (mapped in wlc_refs_for below).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = [(16, 13)]
# Chapter verse counts for all 29 chapters (WLC 1Chr.xml, 943 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    54, 55, 24, 43, 41, 66, 40, 40, 44, 14,
    47, 41, 14, 17, 29, 43, 27, 17, 19, 8,
    30, 19, 32, 31, 31, 32, 34, 21, 30,
]
# Chapter verse counts for all 29 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 941 rows; ch5 26 vs WLC 41 and ch6 81 vs WLC 66
# differ — mapped in wlc_refs_for below; ch12 40 vs WLC 41 is mapped the
# same way (KRV 12:4 = WLC 12:4+12:5, KRV 12:5..40 = WLC 12:6..41); ch16
# has 42 rows numbered 1..12, 14..43 — 16:13 is "상동" and is kept as a
# ko_omitted slot).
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

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 1 Chronicles: none — all 943 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


# WLC verses joined into a single 개역한글 slot with another WLC verse:
# slot 12:4 = WLC 12:4+12:5 (KRV 12:4 이스마야며 또 예레미야와 야하시엘과
# 요하난과 그데라 사람 요사밧과 covers both WLC verses; WLC KJV xref
# 12:5 → KJV 1Chr.12.4). No other joined slot in the whole book (21..29 1:1).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (12, 4): ((12, 4), (12, 5)),
}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = {(12, 5)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..5, 7..11, 13..15 and 17..29 are aligned 1:1 with WLC (no
    he_ref; slot 16:13 is ko_omitted but still carries WLC 16:13). Chapter 6
    shifts: KRV 6:1..15 = WLC 5:27..41 and KRV 6:16..81 = WLC 6:1..66
    (81 he_ref verses). Chapter 12 shifts after verse 3: slot 12:4 =
    WLC 12:4+12:5 (joined) and slots 12:5..40 = WLC 12:6..41 (36 he_ref
    verses) — confirmed by the WLC KJV cross-reference notes (WLC 12:5 →
    KJV 1Chr.12.4 … WLC 12:41 → KJV 1Chr.12.40) and the matching content.
    Chapters 21..29 are 1:1 as well (260 slots, no he_ref).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 1 Chronicles (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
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
    """he_ref string for a verse mapping: '5:27' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: KRV 6:1..15 = WLC 5:27..41 and KRV 6:16..81 =
# WLC 6:1..66 (81 he_ref verses in chapter 6); KRV 12:4 = WLC 12:4+12:5 and
# KRV 12:5..40 = WLC 12:6..41 (37 he_ref verses in chapter 12 — 1 joined +
# 36 shifted); all other chapters in 1..29 (21..29 included) are aligned 1:1
# with WLC (no he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key; build matches qere_seen by WLC verse and
# verify uses slot keys — see verify_1ch_data.py):
# (chapter, verse) -> [(ketiv, qere), ...]. Chapters 1..10: 19 verses / 20
# pairs — 1:11, 1:46, 1:51, 2:16, 2:55, 3:24, 4:7, 4:20, 4:41, 6:11, 6:20,
# 7:1, 7:10, 7:31, 7:34 (two pairs), 8:25, 9:4 (ketiv phrase + two-word qere),
# 9:33, 9:35. Chapters 11..20 (WLC numbering): 13 verses / 13 pairs — 11:11,
# 11:17, 11:20, 11:44, 12:3, 12:6, 12:16, 12:19, 14:1, 14:10, 15:24, 18:10,
# 20:5 (WLC 12:6/12:16/12:19 land in slots 12:5/12:15/12:18). Chapters
# 21..29: 8 verses / 8 pairs — 22:7, 23:9, 24:24, 25:1, 26:25, 27:12 (qere
# with paseq לַבֵּ֣ן ׀יְמִינִ֑י), 27:29, 29:16. Whole book: 40 verses / 41 pairs.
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
    (6, 11): [('בנו', 'בְּנֵי֙')],
    (6, 20): [('ציף', 'צוּף֙')],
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
    (12, 6): [('החריפי', 'הַחֲרוּפִֽי')],
    (12, 16): [('גדיתיו', 'גְּדוֹתָ֑יו')],
    (12, 19): [('השלושים', 'הַשָּׁלִישִׁים֒')],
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
# Verses with a qere reading and no ketiv word (variant note only): none
# anywhere in 1 Chronicles.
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
    * x-reversednun: attach U+05C6 (none in 1 Chronicles)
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
        fail(f"WLC 1Chr.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_1CH_SHA256:
        fail(
            "WLC 1Chr.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_1CH_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend 1 Chronicles KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/1Chr.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 29 — complete; batch boundaries 10, 20, 29)")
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
        f"OK: {args.index} (1CH entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + the 27 NT entries MAT .. REV untouched; 1CH placed after 2KI, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 1 Chronicles are included (29/29)")


if __name__ == "__main__":
    main()
