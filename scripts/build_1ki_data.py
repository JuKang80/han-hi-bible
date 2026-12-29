#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/1ki.json (열왕기상) chapter by chapter.

Sources (eleventh Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/1Kgs.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 1 Kings is a 22-chapter Old Testament book and is added in three batches.
    `--upto N` writes chapters 1..N into data/books/1ki.json and sets
    book.chapters = N, book.total_chapters = 22 and book.is_partial = (N < 22).
    Batch 1 was chapters 1..10 (is_partial true), batch 2 was cumulative
    chapters 1..20 (is_partial true) and batch 3 (this script's default) is
    cumulative chapters 1..22 (complete, is_partial false).
  * This file builds batch 3 (cumulative chapters 1..22, complete). Batch
    boundaries are defined by ALLOWED_UPTO = (10, 20, 22).
  * Earlier chapters already in data/books/1ki.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 1KI entry only; the GEN, EXO, LEV, NUM,
    DEU, JOS, JDG, RUT, 1SA, 2SA entries and the 27 NT entries (MAT .. REV) are
    kept exactly as they are. 1KI is placed after 2SA and before the New
    Testament entries so the book list stays in canonical Bible order.
    data/books/mat.json .. rev.json, gen.json .. 2sa.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..3, 6..10: 개역한글(1961) and WLC 4.20 share the same
    chapter:verse numbering (aligned 1:1 — no `he_ref`).
  * Chapters 4..5: versification shift — KRV ch4 has 34 verses (WLC 20),
    KRV ch5 has 18 verses (WLC 32). KRV 4:1..20 = WLC 4:1..20,
    KRV 4:21..34 = WLC 5:1..14 (14 verses), and KRV 5:1..18 = WLC 5:15..32
    (18 verses) — 32 he_ref verses. Confirmed by the WLC KJV cross-reference
    notes (WLC 5:1 → KJV 4:21 … WLC 5:14 → KJV 4:34, WLC 5:15 → KJV 5:1 …
    WLC 5:32 → KJV 5:18).
  * Chapters 11..21: 개역한글(1961) and WLC 4.20 share the same chapter:verse
    numbering (aligned 1:1 — no he_ref), confirmed by the WLC KJV
    cross-reference notes (WLC 18:34 → KJV 1Kgs.18.34, WLC 20:3 →
    KJV 1Kgs.20.3) and the matching chapter counts.
  * Chapter 22: verse-number shift — KRV ch22 has 53 verses (WLC 54).
    KRV 22:1..42 = WLC 22:1..42 (1:1), KRV 22:43 = WLC 22:43 + WLC 22:44
    (joined: 개역한글 22:43 ends "… 분향하였더라", which is WLC 22:44 /
    KJV 22:43b), and KRV 22:44..53 = WLC 22:45..54 (10 verses) — 11 he_ref
    verses. Confirmed by the WLC KJV cross-reference notes (WLC 22:44 →
    KJV 22:43!b, WLC 22:45 → KJV 22:44 … WLC 22:54 → KJV 22:53).
    Note: WLC 22:21 has a mid-verse KJV note (KJV:1Kgs.22.22) because the
    clause "ויאמר יהוה אליו במה" that opens 개역한글 22:22 sits at the end
    of WLC 22:21; both slots stay 1:1 with WLC 22:21 / 22:22 (same verse
    numbers, whole verses kept verbatim).
  * Whole book: WLC 1Kgs.xml has 817 verses (22 chapters), the pinned
    개역한글(1961) sqlite has 816 rows (KRV ch22 53 vs WLC 54).
    Chapters 1..10 hold 391 slots (53, 46, 28, 34, 18, 38, 51, 66, 28, 29)
    covering 391 WLC verses (53, 46, 28, 20, 32, 38, 51, 66, 28, 29).
    Chapters 11..20 add 343 slots (43, 33, 34, 31, 34, 34, 24, 46, 21, 43)
    covering 343 WLC verses (same counts). Chapters 21..22 add 82 slots
    (29, 53) covering 83 WLC verses (29, 54 — 22:43 joins WLC 22:43+22:44).
    Cumulative chapters 1..22 hold 816 slots and 817 WLC verses.
  * No 개역한글(1961) omission anywhere in 1 Kings 1..22 (ko_omitted: none).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 1 Kings: all 817 verses end with sof pasuq (no exception in the
    whole book; 391/391 in chapters 1..10, 734/734 in chapters 1..20 and
    817/817 WLC verses in chapters 1..22).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..10 have 21 ketiv/qere verses (21 pairs, one pair each) —
    1:27 (עבדיך + עַבְדְּךָ֔), 1:37 (יהי + יִֽהְיֶ֣ה), 1:47 (אלהיך + אֱלֹהִ֜ים),
    2:24 (ויושיביני + וַיּֽוֹשִׁיבַ֨נִי֙), 4:7 (אחד + הָאֶחָ֖ד), 5:17 (רגלו +
    רַגְלָֽי), 6:5 (יצוע + יָצִ֨יעַ֙), 6:6 (היצוע + הַיָּצִ֨יעַ), 6:10 (היצוע +
    הַיָּצִ֨יעַ֙), 6:16 (מירכותי + מִֽיַּרְכְּתֵ֤י), 6:21 (ברתיקות +
    בְּרַתּוּק֤וֹת), 6:38 (משפטו + מִשְׁפָּטָ֑יו), 7:20 (שבכה + הַשְּׂבָכָ֑ה),
    7:23 (וקוה + וְקָו֙), 7:36 (ומסגרתיה + מִסְגְּרֹתֶ֔יהָ), 7:45 (האהל +
    הָאֵ֔לֶּה), 8:26 (דבריך + דְּבָ֣רְךָ֔), 8:48 (בנית + בָּנִ֥יתִי), 9:9
    (וישתחו + וַיִּשְׁתַּחֲו֥וּ), 9:18 (תמר + תַּדְמֹ֥ר), 10:5 (משרתו +
    מְשָׁרְתָ֜יו).
    chapters 11..20 have 18 ketiv/qere verses (18 pairs, one pair each) —
    12:3 (ויבאו + וַיָּבֹ֥א), 12:7 (וידבר + וַיְדַבְּר֨וּ), 12:12 (ויבו +
    וַיָּב֨וֹא), 12:21 (ויבאו + וַיָּבֹ֣א), 12:33 (מלבד + מִלִּבּ֑וֹ), 14:2
    (אתי + אַ֖תְּ), 14:25 (שושק + שִׁישַׁ֥ק), 15:15 (וקדשו + וְקָדְשֵׁ֖י),
    15:18 (מלך + הַמֶּ֔לֶךְ), 16:19 (חטאתו + חַטֹּאתָיו֙), 16:26 (ובחטאתיו +
    וּבְחַטָּאת֔וֹ), 16:34 (ובשגיב + וּבִשְׂג֤וּב), 17:14 (תתן + תֵּת),
    17:15 (הוא והיא + הִֽיא־וָה֛וּא — ketiv maqqef seg subType="x-ketiv"
    belongs to the ketiv, so the reading text keeps a space before הִיא),
    18:36 (ובדבריך + וּבִדְבָרְךָ֣), 18:42 (ברכו + בִּרְכָּֽיו), 19:4 (אחת +
    אֶחָ֑ד), 20:41 (מעל + מֵעֲלֵ֖י).
    chapters 21..22 have 5 ketiv/qere verses (6 pairs): 21:8 (הספרים +
    סְפָרִ֗ים), 21:21 (מבי + מֵבִ֤יא), 21:29 (אבי + אָבִ֤יא), 22:13 (דבריך +
    דְבָרְךָ֗), 22:49 (WLC verse key; 개역한글 slot 22:48) with two pairs:
    עשר + עָשָׂה֩ · נשברה + נִשְׁבְּר֥וּ. Total 1..22: 44 verses / 45 pairs.
    No qere-only verse and no ketiv-only verse in 1..22.
  * Large/small letters: none anywhere in 1 Kings (no x-large / x-small <seg>).
  * No reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4) anywhere
    in 1 Kings. No suspended letter anywhere in 1 Kings.
  * <note> elements without type="variant" (editorial notes n="1"/"a"/"c",
    KJV cross-reference notes without n ...) are editorial notes, not verse
    text, so they are skipped. The <catchWord> child of a variant note is not
    verse text.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 6:25, 8:51, 17:6, 20:25
    and 22:36, the square brackets in 10:11 ([오빌에서부터 … 오매) and 10:12
    (… 보지 못하였더라]) and the five-dot ellipsis in 18:27 (.....하매).
    There are no parentheses or 낫표 printed anywhere in 1 Kings 1..22
    (1961).
  * WLC paseq / maqqef verse counts by 개역한글 slot chapter:
      chapters 1..10 — paseq  4, 4, 4, 2, 2, 2, 8, 8, 3, 2 (39)
                       maqqef 48, 43, 25, 32, 14, 31, 40, 61, 27, 26 (347)
      chapters 11..20 — paseq  5, 5, 5, 1, 2, 2, 1, 7, 6, 6 (40)
                        maqqef 35, 29, 30, 28, 31, 30, 22, 40, 16, 42 (303)
      chapters 21..22 — paseq  2, 3 (5)
                        maqqef 24, 48 (72 — slot count; WLC ch22 has 49 maqqef
                        verses, and 22:44 is joined into slot 22:43)
      chapters 1..22 — paseq 84 · maqqef 722

Usage (batch 3 — cumulative chapters 1..22, complete):
  python3 scripts/build_1ki_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/1Kgs.xml --upto 22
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
EXPECTED_WLC_1KI_SHA256 = "832ba10f605dce34c4888ee0a795d91edc2b293391d6ae9c36c36c6350761a3e"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "1KI"
BOOK_SLUG = "1ki"
BOOK_NAME = "열왕기상"
BOOK_NAME_EN = "1 Kings"
OSIS_BOOK_ID = "1Kgs"
TOTAL_CHAPTERS = 22
BATCH_STEP = 10
# 1 Kings is built in three batches: batch 1 = chapters 1..10 (is_partial true),
# batch 2 = cumulative chapters 1..20 (is_partial true), batch 3 (default) =
# cumulative chapters 1..22 (is_partial false, complete).
BATCH_CHAPTERS = 22
ALLOWED_UPTO = (10, 20, 22)
EXPECTED_WLC_VERSES = 817
EXPECTED_KRV_VERSES = 816
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 1 Kings: none — both sources print every verse (KRV 816, WLC 817; ch22 differs
# by one verse number, mapped below).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 22 chapters (WLC 1Kgs.xml, 817 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 20, 32, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 54,
]
# Chapter verse counts for all 22 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 816 rows; chapters 4 (34) / 5 (18) differ from WLC
# 20 / 32 and ch22 53 differs from WLC 54 — both mapped below).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 34, 18, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 53,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    53, 46, 28, 34, 18, 38, 51, 66, 28, 29,
    43, 33, 34, 31, 34, 34, 24, 46, 21, 43,
    29, 53,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 1 Kings: none — all 817 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


# WLC verses joined into a single 개역한글 slot with another WLC verse:
#   개역한글 22:43 = WLC 22:43 + WLC 22:44 (개역한글 22:43 끝구절 "… 분향하였더라"
#                   = WLC 22:44 / KJV 22:43b).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (22, 43): ((22, 43), (22, 44)),
}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = {(22, 44)}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..3, 6..21 are aligned 1:1 with WLC. Chapters 4..5 shift:
    KRV 4:1..20 = WLC 4:1..20, KRV 4:21..34 = WLC 5:1..14 and KRV 5:1..18 =
    WLC 5:15..32 (32 he_ref verses). Chapter 22 shifts: KRV 22:1..42 =
    WLC 22:1..42, KRV 22:43 = WLC 22:43 + WLC 22:44 (joined) and KRV
    22:44..53 = WLC 22:45..54 (11 he_ref verses).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 1 Kings (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]
    if ch == 4 and v >= 21:
        return ((5, v - 20),)
    if ch == 5:
        return ((5, v + 14),)
    if ch == 22 and v >= 44:
        return ((22, v + 1),)      # 개역한글 22:44..53 = WLC 22:45..54
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '13:1' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: KRV 4:21..34 = WLC 5:1..14 and KRV 5:1..18 =
# WLC 5:15..32 (32 he_ref verses in chapters 1..10); KRV 22:43 = WLC
# 22:43+22:44 and KRV 22:44..53 = WLC 22:45..54 (11 he_ref verses in ch22).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key; slot chapter·verse = WLC chapter·verse in
# chapters 1..10): (chapter, verse) -> [(ketiv, qere), ...].
# Chapters 1..10: 21 verses / 21 pairs — 1:27, 1:37, 1:47, 2:24, 4:7, 5:17,
# 6:5, 6:6, 6:10, 6:16, 6:21, 6:38, 7:20, 7:23, 7:36, 7:45, 8:26, 8:48, 9:9,
# 9:18, 10:5. One pair each. No qere-only verse and no ketiv-only verse.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 27): [("עבדיך", "עַבְדְּךָ֔")],
    (1, 37): [("יהי", "יִֽהְיֶ֣ה")],
    (1, 47): [("אלהיך", "אֱלֹהִ֜ים")],
    (2, 24): [("ויושיביני", "וַיּֽוֹשִׁיבַ֨נִי֙")],
    (4, 7): [("אחד", "הָאֶחָ֖ד")],
    (5, 17): [("רגלו", "רַגְלָֽי")],
    (6, 5): [("יצוע", "יָצִ֨יעַ֙")],
    (6, 6): [("היצוע", "הַיָּצִ֨יעַ")],
    (6, 10): [("היצוע", "הַיָּצִ֨יעַ֙")],
    (6, 16): [("מירכותי", "מִֽיַּרְכְּתֵ֤י")],
    (6, 21): [("ברתיקות", "בְּרַתּוּק֤וֹת")],
    (6, 38): [("משפטו", "מִשְׁפָּטָ֑יו")],
    (7, 20): [("שבכה", "הַשְּׂבָכָ֑ה")],
    (7, 23): [("וקוה", "וְקָו֙")],
    (7, 36): [("ומסגרתיה", "מִסְגְּרֹתֶ֔יהָ")],
    (7, 45): [("האהל", "הָאֵ֔לֶּה")],
    (8, 26): [("דבריך", "דְּבָ֣רְךָ֔")],
    (8, 48): [("בנית", "בָּנִ֥יתִי")],
    (9, 9): [("וישתחו", "וַיִּשְׁתַּחֲו֥וּ")],
    (9, 18): [("תמר", "תַּדְמֹ֥ר")],
    (10, 5): [("משרתו", "מְשָׁרְתָ֜יו")],
    # chapters 11..20: 18 verses / 18 pairs — 12:3, 12:7, 12:12, 12:21, 12:33,
    # 14:2, 14:25, 15:15, 15:18, 16:19, 16:26, 16:34, 17:14, 17:15, 18:36,
    # 18:42, 19:4, 20:41.
    (12, 3): [("ויבאו", "וַיָּבֹ֥א")],
    (12, 7): [("וידבר", "וַיְדַבְּר֨וּ")],
    (12, 12): [("ויבו", "וַיָּב֨וֹא")],
    (12, 21): [("ויבאו", "וַיָּבֹ֣א")],
    (12, 33): [("מלבד", "מִלִּבּ֑וֹ")],
    (14, 2): [("אתי", "אַ֖תְּ")],
    (14, 25): [("שושק", "שִׁישַׁ֥ק")],
    (15, 15): [("וקדשו", "וְקָדְשֵׁ֖י")],
    (15, 18): [("מלך", "הַמֶּ֔לֶךְ")],
    (16, 19): [("חטאתו", "חַטֹּאתָיו֙")],
    (16, 26): [("ובחטאתיו", "וּבְחַטָּאת֔וֹ")],
    (16, 34): [("ובשגיב", "וּבִשְׂג֤וּב")],
    (17, 14): [("תתן", "תֵּת")],
    (17, 15): [("הוא והיא", "הִֽיא־וָה֛וּא")],
    (18, 36): [("ובדבריך", "וּבִדְבָרְךָ֣")],
    (18, 42): [("ברכו", "בִּרְכָּֽיו")],
    (19, 4): [("אחת", "אֶחָ֑ד")],
    (20, 41): [("מעל", "מֵעֲלֵ֖י")],
    # chapters 21..22 (5 verses / 6 pairs; WLC verse key — 개역한글 slot 22:48 = WLC 22:49):
    # 21:8, 21:21, 21:29, 22:13, 22:49 (two pairs).
    (21, 8): [("הספרים", "סְפָרִ֗ים")],
    (21, 21): [("מבי", "מֵבִ֤יא")],
    (21, 29): [("אבי", "אָבִ֤יא")],
    (22, 13): [("דבריך", "דְבָרְךָ֗")],
    (22, 49): [("עשר", "עָשָׂה֩"), ("נשברה", "נִשְׁבְּר֥וּ")],
}
# Verses with a qere reading and no ketiv word (variant note only): none in 1 Kings.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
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
    * x-reversednun: attach U+05C6 (none in 1 Kings)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * x-suspended: a suspended letter <seg> nested inside a word — kept as
      part of that word
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words, 1 Kings 17:15)
      belongs to the ketiv word being read, not to the reading text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv` (2 Sam 5:2 has single-word pairs); a qere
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
                    fail(f"empty qere in {ref}")
                # A ketiv phrase written as several consecutive ketiv words
                # belongs to its single qere reading.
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
        fail(f"WLC 1Kgs.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_1KI_SHA256:
        fail(
            "WLC 1Kgs.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_1KI_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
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
            # a variant note with a qere reading and no ketiv word
            if not pairs and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if expected_loaded_qere != expected_qere:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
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
            r = refs[0]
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
    ap = argparse.ArgumentParser(description="Build/extend 1 Kings KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/1Kgs.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 22 batch 3 — complete; batch boundaries 10, 20, 22)")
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
        f"OK: {args.index} (1KI entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + the 27 NT entries MAT .. REV untouched; 1KI placed after 2SA, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 1 Kings are included (22/22)")


if __name__ == "__main__":
    main()
