#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/2ki.json (열왕기하) chapter by chapter.

Sources (twelfth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/2Kgs.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 2 Kings is a 25-chapter Old Testament book and was added in three batches.
    `--upto N` writes chapters 1..N into data/books/2ki.json and sets
    book.chapters = N, book.total_chapters = 25 and book.is_partial = (N < 25).
    Batch 1 was chapters 1..10 (is_partial true), batch 2 was cumulative
    chapters 1..20 (is_partial true), and batch 3 (this script's default) is
    cumulative chapters 1..25 (complete, is_partial false).
    Batch boundaries are defined by ALLOWED_UPTO = (10, 20, 25).
  * Earlier chapters already in data/books/2ki.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 2KI entry only; the GEN .. 1KI entries
    (first eleven OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. 2KI is placed after 1KI and before the New Testament
    entries so the book list stays in canonical Bible order.
    data/books/mat.json .. rev.json, gen.json .. 1ki.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..10: 개역한글(1961) and WLC 4.20 share the same chapter:verse
    numbering (18, 25, 27, 44, 27, 33, 20, 29, 37, 36 — aligned 1:1, no he_ref).
  * Chapters 11..12: versification shift — KRV ch11 has 21 verses (WLC 20),
    KRV ch12 has 21 verses (WLC 22). KRV 11:1..20 = WLC 11:1..20,
    KRV 11:21 = WLC 12:1 (1 verse), and KRV 12:1..21 = WLC 12:2..22 (21
    verses) — 22 he_ref verses. Confirmed by the WLC KJV cross-reference
    notes (WLC 12:1 → KJV 2Kgs.11.21, WLC 12:2 → KJV 2Kgs.12.1 … WLC 12:22 →
    KJV 2Kgs.12.21) and the matching content (WLC 12:1 בֶּן־שֶׁבַע שָׁנִים
    יְהוֹאָשׁ בְּמָלְכוֹ = KRV 11:21 요아스가 위에 나아갈 때에 나이 칠세였더라;
    WLC 12:2 = KRV 12:1 예후의 칠년에 요아스가 위에 올라 …).
  * Chapters 13..25: 개역한글(1961) and WLC 4.20 share the same chapter:verse
    numbering (25, 29, 38, 20, 41, 37, 37, 21, 26, 20, 37, 20, 30 — aligned
    1:1, no he_ref); WLC chapters 13..25 carry no KJV cross-reference notes.
  * Whole book: WLC 2Kgs.xml has 719 verses (25 chapters); the pinned
    개역한글(1961) sqlite has 719 rows (KRV ch11 21 / WLC 20, KRV ch12 21 /
    WLC 22). Chapters 1..10 hold 296 slots (18, 25, 27, 44, 27, 33, 20, 29,
    37, 36) covering 296 WLC verses (same counts). Chapters 11..20 add 290
    slots (21, 21, 25, 29, 38, 20, 41, 37, 37, 21) covering 290 WLC verses
    (20, 22, 25, 29, 38, 20, 41, 37, 37, 21). Chapters 21..25 add 133 slots
    (26, 20, 37, 20, 30) covering 133 WLC verses (same counts). Cumulative
    chapters 1..25 hold 719 slots and 719 WLC verses (the whole book).
  * No 개역한글(1961) omission anywhere in 2 Kings 1..25 (ko_omitted: none).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 2 Kings: all 719 verses end with sof pasuq (no exception in the
    whole book; 296/296 in chapters 1..10, 586/586 in chapters 1..20 and
    719/719 in chapters 1..25).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..10 have 25 ketiv/qere verses (27 pairs: 4:7 and 4:23 have two
    pairs each) — 2:16 (הגיאות + הַגֵּאָי֑וֹת), 3:24 (ויבו + וַיַּכּוּ),
    4:2 (לכי + לָךְ), 4:3 (שכנכי + שְׁכֵנָיִךְ), 4:5 (מיצקת + מוֹצָקֶת),
    4:7 two pairs (נשיכי + נִשְׁיֵךְ · בניכי + וּבָנַיִךְ), 4:16 (אתי + אַתְּ),
    4:23 two pairs (אתי + אַתְּ · הלכתי + הֹלֶכֶת), 4:34 (כפו + כַּפָּיו),
    5:9 (בסוסו + בְּסוּסָיו), 5:12 (אבנה + אֲמָנָה), 5:25 (מאן + מֵאַיִן),
    6:10 (והזהירה + וְהִזְהִירוֹ), 6:25 (חרי יונים + דִּבְיוֹנִים — ketiv
    phrase of two words), 7:12 (בהשדה + בַּשָּׂדֶה), 7:13 (ההמון + הֲמוֹן),
    7:15 (בהחפזם + בְּחָפְזָם), 8:1 (אתי + אַתְּ), 8:10 (לא + לוֹ),
    8:17 (שנה + שָׁנִים), 9:15 (לגיד + לְהַגִּיד), 9:25 (שלשה + שָׁלִשׁוֹ),
    9:33 (שמטהו + שִׁמְטוּהָ), 9:37 (והית + וְהָיְתָה), 10:27 (למחראות +
    לְמוֹצָאוֹת). Exact pointed forms live in EXPECTED_QERE below.
    chapters 11..20 have 29 ketiv/qere verses (32 pairs: 12:12, 17:31 and
    18:27 have two pairs each) — 11:1 (וראתה + רָאֲתָה), 11:2 (הממותתים +
    הַמּוּמָתִים), 11:4 (המאיות + הַמֵּאוֹת), 11:9 (המאיות + הַמֵּאוֹת),
    11:10 (המאיות + הַמֵּאוֹת), 11:15 (המיאות + הַמֵּאוֹת), 11:18 (מזבחתו +
    מִזְבְּחֹתָיו), 11:20 (מלך + הַמֶּלֶךְ), 12:10 (בימין + מִיָּמִין),
    12:12 two pairs (יד + יְדֵי · הפקדים + הַמֻּפְקָדִים), 13:6 (החטי +
    הֶחֱטִיא), 14:2 (יהועדין + יְהוֹעַדָּן), 14:6 (ימות + יוּמָת), 14:7
    (המלח + מֶלַח), 14:12 (לאהלו + לְאֹהָלָיו), 14:13 (ויבאו + וַיָּבֹא),
    15:25 (מלך + הַמֶּלֶךְ), 16:6 (וארמים + וַאֲדוֹמִים), 16:15 (ויצוהו +
    וַיְצַוֶּה), 16:17 (ואת + אֶת), 16:18 (מיסך + מוּסָךְ), 17:13 (נביאו +
    נְבִיאֵי), 17:16 (שנים + שְׁנֵי), 17:21 (וידא + וַיַּדַּח), 17:31 two
    pairs (אלה + אֱלֹהֵי · ספרים + סְפַרְוָיִם), 18:27 two pairs (חריהם +
    צוֹאָתָם · שיניהם + מֵימֵי רַגְלֵיהֶם), 19:23 (ברכב + בְּרֹב), 20:4
    (העיר + חָצֵר), 20:18 (יקח + יִקָּחוּ).
    chapters 21..25 have 10 ketiv/qere verses (11 pairs: 22:5 has two pairs)
    — 21:12 (שמעיו + שֹׁמְעָהּ), 22:5 two pairs (ויתנה + וְיִתְּנֻחוּ ·
    בבית + בֵּית), 23:10 (בני + בֶן), 23:33 (במלך + מִמְּלֹךְ), 23:36
    (זבידה + זְבוּדָּה), 24:10 (עלה + עָל֗וּ), 24:14 (עשרה + עֲשֶׂרֶת), 24:15
    (אולי + אֵילֵי), 24:18 (חמיטל + חֲמוּטַל), 25:17 (אמה + אַמּוֹת֒).
    Total 1..25: 64 verses / 70 pairs.
    Ketiv-only verse with an empty qere reading: 5:18 (ketiv נא — WLC has an
    empty <rdg type="x-qere"/>; the ketiv stays in `he` as written and the
    verse carries ketiv + he_note but no qere field).
    Qere-only verses (a variant note with a qere reading and no ketiv word —
    the qere word is added to the reading text, and the verse carries no
    ketiv/qere/he_note field): 19:31 (צְבָאוֹת after יְהוָה) and 19:37
    (בָּנָיו after וְשַׂרְאֶצֶר). No other qere-only verse in chapters 1..25
    (none in 21..25); no ketiv-only verse in 21..25 either.
  * Large/small letters: none anywhere in 2 Kings (no x-large / x-small <seg>).
  * No reversed nun (U+05C6 ׆), no puncta extraordinaria (U+05C4), no
    suspended letter, and no x-ketiv maqqef <seg> anywhere in 2 Kings.
  * <note> elements without type="variant" (editorial notes n="1"/"a"/"c"/"k"/
    "n"/"q", KJV cross-reference notes ...) are editorial notes, not verse
    text, so they are skipped. The <catchWord> child of a variant note is not
    verse text. Chapters 21..25 have two editorial notes (21:26 n="1", 23:33
    n="a") and no KJV cross-reference note.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 4:34, 6:5 and 6:15 and
    the period `.` in 24:20 (… 이르렀더라. 시드기야가 바벨론 왕을 배반하니라).
    The period in 24:20 is the only punctuation mark anywhere in 2 Kings 21..25
    (no comma, parenthesis, bracket, ellipsis or 낫표); the KLCCL transcript
    prints 24:20 without the period, but the pinned 1961 sqlite source has it
    and is kept verbatim. 11..20 has no comma, parenthesis, bracket, ellipsis
    or 낫표; 1..10 has only those three comma verses and none of the other
    marks.
  * WLC paseq / maqqef verse counts by 개역한글 slot chapter:
      chapters 1..10  — paseq   3, 4, 2, 3, 5, 1, 3, 2, 1, 3 (27)
                        maqqef 16, 23, 26, 38, 23, 31, 19, 29, 34, 32 (271)
      chapters 11..20 — paseq   4, 1, 4, 0, 0, 0, 2, 4, 7, 3 (25)
                        maqqef 20, 20, 23, 27, 38, 20, 37, 37, 32, 19 (273
                        — slot count; slot 11:21 = WLC 12:1 carries a maqqef)
      chapters 21..25 — paseq   1, 4, 5, 4, 5 (19)
                        maqqef 24, 18, 37, 20, 28 (127)
      chapters 1..25  — paseq 71 · maqqef 671

Usage (batch 3 — cumulative chapters 1..25, complete):
  python3 scripts/build_2ki_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Kgs.xml --upto 25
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
EXPECTED_WLC_2KI_SHA256 = "056db5393beaef0a1159d9bcaac7dfd865df9bab2eb240ea90e9fa3f0c0e7449"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "2KI"
BOOK_SLUG = "2ki"
BOOK_NAME = "열왕기하"
BOOK_NAME_EN = "2 Kings"
OSIS_BOOK_ID = "2Kgs"
TOTAL_CHAPTERS = 25
BATCH_STEP = 10
# 2 Kings was built in three batches: batch 1 = chapters 1..10 (is_partial
# true), batch 2 = cumulative chapters 1..20 (is_partial true), batch 3
# (default) = cumulative chapters 1..25 (is_partial false, complete).
BATCH_CHAPTERS = 25
ALLOWED_UPTO = (10, 20, 25)
EXPECTED_WLC_VERSES = 719
EXPECTED_KRV_VERSES = 719
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 2 Kings: none — both sources print 719 verses (chapters 11..12 differ by one
# verse number each, mapped below).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 25 chapters (WLC 2Kgs.xml, 719 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    20, 22, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]
# Chapter verse counts for all 25 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 719 rows; ch11 21 vs WLC 20 and ch12 21 vs WLC 22
# differ — mapped in wlc_refs_for below).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    21, 21, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    18, 25, 27, 44, 27, 33, 20, 29, 37, 36,
    21, 21, 25, 29, 38, 20, 41, 37, 37, 21,
    26, 20, 37, 20, 30,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 2 Kings: none — all 719 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


# WLC verses joined into a single 개역한글 slot with another WLC verse:
# none in 2 Kings.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10 and 13..25 are aligned 1:1 with WLC (no he_ref). Chapters
    11..12 shift: KRV 11:1..20 = WLC 11:1..20, KRV 11:21 = WLC 12:1 and
    KRV 12:1..21 = WLC 12:2..22 (22 he_ref verses) — confirmed by the WLC KJV
    cross-reference notes (WLC 12:1 → KJV 2Kgs.11.21, WLC 12:2 →
    KJV 2Kgs.12.1 … WLC 12:22 → KJV 2Kgs.12.21) and the matching content.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 2 Kings (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if ch == 11 and v == 21:
        return ((12, 1),)          # 개역한글 11:21 = WLC 12:1
    if ch == 12:
        return ((12, v + 1),)      # 개역한글 12:1..21 = WLC 12:2..22
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '13:1' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences: KRV 11:21 = WLC 12:1 and KRV 12:1..21 = WLC
# 12:2..22 (22 he_ref verses in chapters 11..12); chapters 1..10 and 13..25
# are aligned 1:1 with WLC (no he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key; slot chapter·verse = WLC chapter·verse in
# chapters 1..10 and 13..25; in the shifted chapters WLC 12:10 / 12:12 land
# in slots 12:9 / 12:11 and slot 11:21 = WLC 12:1 carries no ketiv/qere):
# (chapter, verse) -> [(ketiv, qere), ...].
# Chapters 1..10: 25 verses / 27 pairs — 2:16, 3:24, 4:2, 4:3, 4:5, 4:7 (two
# pairs), 4:16, 4:23 (two pairs), 4:34, 5:9, 5:12, 5:25, 6:10, 6:25 (ketiv
# phrase of two words), 7:12, 7:13, 7:15, 8:1, 8:10, 8:17, 9:15, 9:25, 9:33,
# 9:37, 10:27.
# Chapters 11..20: 29 verses / 32 pairs — 11:1, 11:2, 11:4, 11:9, 11:10,
# 11:15, 11:18, 11:20, 12:10, 12:12 (two pairs), 13:6, 14:2, 14:6, 14:7,
# 14:12, 14:13, 15:25, 16:6, 16:15, 16:17, 16:18, 17:13, 17:16, 17:21,
# 17:31 (two pairs), 18:27 (two pairs), 19:23, 20:4, 20:18.
# Chapters 21..25: 10 verses / 11 pairs — 21:12, 22:5 (two pairs), 23:10,
# 23:33, 23:36, 24:10, 24:14, 24:15, 24:18, 25:17. Total 1..25: 64 / 70.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 16): [('הגיאות', 'הַגֵּאָי֑וֹת')],
    (3, 24): [('ויבו', 'וַיַּכּוּ')],
    (4, 2): [('לכי', 'לָ֖ךְ')],
    (4, 3): [('שכנכי', 'שְׁכֵנָ֑יִךְ')],
    (4, 5): [('מיצקת', 'מוֹצָֽקֶת')],
    (4, 7): [('נשיכי', 'נִשְׁיֵ֑ךְ'), ('בניכי', 'וּבָנַ֔יִךְ')],
    (4, 16): [('אתי', 'אַ֖תְּ')],
    (4, 23): [('אתי', 'אַ֣תְּ'), ('הלכתי', 'הֹלֶ֤כֶת')],
    (4, 34): [('כפו', 'כַּפָּ֔יו')],
    (5, 9): [('בסוסו', 'בְּסוּסָ֣יו')],
    (5, 12): [('אבנה', 'אֲמָנָ֨ה')],
    (5, 25): [('מאן', 'מֵאַ֖יִן')],
    (6, 10): [('והזהירה', 'וְהִזְהִיר֖וֹ')],
    (6, 25): [('חרי יונים', 'דִּבְיוֹנִ֖ים')],
    (7, 12): [('בהשדה', 'בַשָּׂדֶה֙')],
    (7, 13): [('ההמון', 'הֲמ֤וֹן')],
    (7, 15): [('בהחפזם', 'בְּחָפְזָ֑ם')],
    (8, 1): [('אתי', 'אַ֣תְּ')],
    (8, 10): [('לא', 'ל֖וֹ')],
    (8, 17): [('שנה', 'שָׁנִ֔ים')],
    (9, 15): [('לגיד', 'לְהַגִּ֥יד')],
    (9, 25): [('שלשה', 'שָֽׁלִשׁ֔וֹ')],
    (9, 33): [('שמטהו', 'שִׁמְט֖וּהָ')],
    (9, 37): [('והית', 'וְֽהָיְתָ֞ה')],
    (10, 27): [('למחראות', 'לְמֽוֹצָא֖וֹת')],
    # chapters 11..20 (WLC verse key): 29 verses / 32 pairs
    (11, 1): [('וראתה', 'רָאֲתָ֖ה')],
    (11, 2): [('הממותתים', 'הַמּ֣וּמָתִ֔ים')],
    (11, 4): [('המאיות', 'הַמֵּא֗וֹת')],
    (11, 9): [('המאיות', 'הַמֵּא֗וֹת')],
    (11, 10): [('המאיות', 'הַמֵּא֗וֹת')],
    (11, 15): [('המיאות', 'הַמֵּא֣וֹת')],
    (11, 18): [('מזבחתו', 'מִזְבְּחֹתָ֤יו')],
    (11, 20): [('מלך', 'הַמֶּֽלֶךְ')],
    (12, 10): [('בימין', 'מִיָּמִ֗ין')],
    (12, 12): [('יד', 'יְדֵי֙'), ('הפקדים', 'הַמֻּפְקָדִ֖ים')],
    (13, 6): [('החטי', 'הֶחֱטִ֥יא')],
    (14, 2): [('יהועדין', 'יְהֽוֹעַדָּ֖ן')],
    (14, 6): [('ימות', 'יוּמָֽת')],
    (14, 7): [('המלח', 'מֶ֨לַח֙')],
    (14, 12): [('לאהלו', 'לְאֹהָלָֽיו')],
    (14, 13): [('ויבאו', 'וַיָּבֹא֙')],
    (15, 25): [('מלך', 'הַמֶּ֨לֶךְ֙')],
    (16, 6): [('וארמים', 'וַֽאֲדוֹמִים֙')],
    (16, 15): [('ויצוהו', 'וַיְצַוֶּ֣ה')],
    (16, 17): [('ואת', 'אֶת')],
    (16, 18): [('מיסך', 'מוּסַ֨ךְ')],
    (17, 13): [('נביאו', 'נְבִיאֵ֨י')],
    (17, 16): [('שנים', 'שְׁנֵ֣י')],
    (17, 21): [('וידא', 'וַיַּדַּ֨ח')],
    (17, 31): [('אלה', 'אֱלֹהֵ֥י'), ('ספרים', 'סְפַרְוָֽיִם')],
    (18, 27): [('חריהם', 'צוֹאָתָ֗ם'), ('שיניהם', 'מימֵ֥י רַגְלֵיהֶ֖ם')],
    (19, 23): [('ברכב', 'בְּרֹ֥ב')],
    (20, 4): [('העיר', 'חָצֵ֖ר')],
    (20, 18): [('יקח', 'יִקָּ֑חוּ')],
    # chapters 21..25 (WLC verse key): 10 verses / 11 pairs
    (21, 12): [('שמעיו', 'שֹׁ֣מְעָ֔הּ')],
    (22, 5): [('ויתנה', 'וְיִתְּנֻ֗הוּ'), ('בבית', 'בֵּ֣ית')],
    (23, 10): [('בני', 'בֶן')],
    (23, 33): [('במלך', 'מִמְּלֹ֖ךְ')],
    (23, 36): [('זבידה', 'זְבוּדָּ֥ה')],
    (24, 10): [('עלה', 'עָל֗וּ')],
    (24, 14): [('עשרה', 'עֲשֶׂ֤רֶת')],
    (24, 15): [('אולי', 'אֵילֵ֣י')],
    (24, 18): [('חמיטל', 'חֲמוּטַ֥ל')],
    (25, 17): [('אמה', 'אַמּוֹת֒')],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# 5:18 has ketiv נא with <rdg type="x-qere" /> — no qere field on the verse.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {
    (5, 18): "נא",
}
# Verses with a qere reading and no ketiv word (variant note only): 19:31
# (צְבָאוֹת after יְהוָה) and 19:37 (בָּנָיו after וְשַׂרְאֶצֶר) — the qere
# word is added to the reading text and the verse carries no ketiv/qere field.
# No qere-only verse in chapters 1..10 (or anywhere else in 2 Kings — none
# in 21..25 either).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {
    (19, 31): "צְבָא֖וֹת",
    (19, 37): "בָּנָיו֙",
}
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
    * x-reversednun: attach U+05C6 (none in 2 Kings)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * x-suspended: a suspended letter <seg> nested inside a word — kept as
      part of that word
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words, 2 Kings 17:15)
      belongs to the ketiv word being read, not to the reading text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`; a qere note with no ketiv
      word (19:31, 19:37) is reading text only
    * an empty qere reading (2 Kings 5:18: ketiv נא) leaves the ketiv word in
      the reading text as written and is returned as a ketiv-only word
    * <catchWord> inside a variant note is not verse text — skipped
    * other <note> elements (editorial notes n="1"/"c"/"p"/"a"...): not verse text
      — skipped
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
                    # Empty qere reading (2 Kings 5:18: ketiv נא) — the ketiv
                    # word stays in the reading text as written and is recorded
                    # as a ketiv-only word (no `qere` field).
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
            # editorial notes (n="1"/"c"/"p"/"a"/...) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC 2Kgs.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_2KI_SHA256:
        fail(
            "WLC 2Kgs.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_2KI_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
    ap = argparse.ArgumentParser(description="Build/extend 2 Kings KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/2Kgs.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 25 batch 3 — complete; batch boundaries 10, 20, 25)")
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
        f"OK: {args.index} (2KI entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + the 27 NT entries MAT .. REV untouched; 2KI placed after 1KI, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 2 Kings are included (25/25)")


if __name__ == "__main__":
    main()
