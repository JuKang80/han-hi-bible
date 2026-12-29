#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/2sa.json (사무엘하) chapter by chapter.

Sources (tenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/2Sam.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * 2 Samuel is a 24-chapter Old Testament book and is added in three batches.
    `--upto N` writes chapters 1..N into data/books/2sa.json and sets
    book.chapters = N, book.total_chapters = 24 and book.is_partial = (N < 24).
    Batch 1 is chapters 1..10 (is_partial true), batch 2 is chapters 11..20
    (cumulative 1..20, is_partial true) and the final batch 3 is chapters
    21..24 (cumulative 1..24 — complete, is_partial false).
  * This file supports all three batches (chapters 1..24). Batch 3
    (chapters 21..24) completes the book (is_partial false) and is defined by
    the ketiv/qere list for chapters 21..24 in EXPECTED_QERE.
  * Earlier chapters already in data/books/2sa.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 2SA entry only; the GEN, EXO, LEV, NUM,
    DEU, JOS, JDG, RUT, 1SA entries and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. 2SA is placed after 1SA and before the New Testament
    entries so the book list stays in canonical Bible order. data/books/mat.json
    .. rev.json, gen.json .. 1sa.json are never read or written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..17 and 20..24: 개역한글(1961) and WLC 4.20 share the same
    chapter:verse numbering (aligned 1:1 — no `he_ref`). WLC has 237 verses in
    chapters 1..10 (counts 27, 32, 39, 12, 25, 23, 29, 18, 13, 19) and 321
    verses in chapters 11..20 (counts 27, 31, 39, 33, 37, 23, 29, 32, 44, 26);
    the pinned 개역한글(1961) sqlite has 237 rows in 1..10 and 321 rows in
    11..20 (no verse is omitted from the KRV sqlite in 1..20). Chapters
    21..24 hold 137 verses (22, 51, 39, 25) aligned 1:1 in both sources.
  * Chapters 18..19: versification shift — KRV ch18 has 33 verses (WLC 32),
    KRV ch19 has 43 verses (WLC 44). 개역한글 18:33 = WLC 19:1, and
    개역한글 19:1..43 = WLC 19:2..44 (44 he_ref verses; confirmed by the WLC
    KJV cross-reference notes: WLC 19:1 → KJV 18:33, WLC 19:2..44 → KJV
    19:1..43). KRV 18:1..32 = WLC 18:1..32 and KRV 20:1..26 = WLC 20:1..26.
  * Whole book: WLC 2Sam.xml has 695 verses (24 chapters), the pinned
    개역한글(1961) sqlite has 695 rows. Chapters 21..24 are aligned 1:1
    (22, 51, 39, 25).
  * No 개역한글(1961) omission anywhere in 2 Samuel 1..24 (ko_omitted: none).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 2 Samuel: all 695 verses end with sof pasuq (no exception in the
    whole book; 237/237 in chapters 1..10).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..10 have 13 ketiv/qere verses (15 pairs) — 1:8 (ויאמר +
    וָאֹמַ֣ר), 1:11 (בבגדו + בִּבְגָדָ֖יו), 1:16 (דמיך + דָּמְךָ֖), 2:23
    (תחתו + תַּחְתָּ֑יו), 3:2 (וילדו + וַיִּוָּלְד֧וּ), 3:3 (לאביגל +
    לַאֲֽבִיגַ֕יִל), 3:12 (תחתו + תַּחְתָּ֥יו), 3:15 (לוש + לָֽיִשׁ), 3:25
    (מבואך + מ֣וֹבָאֶ֔ךָ), 5:2 three pairs (הייתה + הָיִ֛יתָ · מוציא +
    הַמּוֹצִ֥יא · והמבי + וְהַמֵּבִ֖יא), 5:8 (שנאו + שְׂנֻאֵ֖י), 5:24
    (בשמעך + כְּֽשָׁמְעֲךָ֞), 10:9 (בישראל + יִשְׂרָאֵ֔ל).
    Chapters 11..20 add 38 ketiv/qere verses (40 pairs) — WLC 11:24 (two
    pairs: ויראו + וַיֹּר֨וּ, המוראים + הַמּוֹרִ֤ים), 12:9, 12:20, 12:22,
    12:24, 12:31, 13:8, 13:34, 13:37, 14:7, 14:11, 14:22, 14:30, 15:8,
    15:20, 15:28, 16:2, 16:8, 16:10 (two pairs: כי + כֹּ֣ה, וכי + כִּ֤י),
    16:12, 16:18, 17:12, 18:3, 18:8, 18:12, 18:13, 18:17, 18:18, 18:20,
    19:7, 19:19, 19:32, 19:41, 20:5, 20:8, 20:14, 20:23, 20:25 (38 verses /
    40 pairs).
    Chapters 21..24 add 25 ketiv/qere verses (32 pairs) — 21:4, 21:6, 21:9
    (three pairs), 21:12 (two pairs: תלום + תְּלָא֥וּם · שם הפלשתים +
    שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים), 21:16, 21:20, 21:21, 22:8, 22:15, 22:23, 22:33,
    22:34, 22:51, 23:8 (two pairs), 23:9 (three pairs), 23:13, 23:18, 23:20
    (two pairs), 23:21, 23:35, 23:37, 24:14, 24:16, 24:18, 24:22.
    Whole book 1..24: 76 verses / 87 pairs.
  * Qere-only verses (variant note with a qere reading and no ketiv word —
    reading text only, no ketiv/qere fields): 8:3 (פְּרָֽת) in 1..10 and
    16:23 (אִ֖ישׁ) in 11..20. None in 21..24. No ketiv-only verse anywhere.
  * Large/small letters: none anywhere in 2 Samuel (no x-large / x-small <seg>).
  * No reversed nun (U+05C6 ׆) anywhere in 2 Samuel. Puncta extraordinaria
    (U+05C4): one verse in the whole book — WLC 19:20 = 개역한글 slot 19:19
    (יָׄצָ֥ׄאׄ, three U+05C4 marks) — kept verbatim. No punctum in 1..18 or
    21..24. No suspended letter anywhere in 2 Samuel.
  * <note> elements without type="variant" (editorial notes n="1"/"c"/"p"/"a"/
    "q"/"v"/"k"/"y" ...) are editorial notes, not verse text, so they are
    skipped. The <catchWord> child of a variant note is not verse text.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 1:20, 1:22, 7:23 (1..10),
    16:16, 18:2, 18:33 (11..20) and 22:25, 23:1, 23:3 (21..24).
    There are no parentheses, square brackets, 낫표 or ellipsis printed
    anywhere in 2 Samuel 1..24 (1961).
  * WLC paseq / maqqef verse counts by chapter:
      paseq  1..10: 3, 3, 5, 1, 0, 3, 3, 0, 0, 1 (19)
             11..20: 2, 4, 3, 5, 3, 1, 2, 0, 5, 3 (28; 1..20 = 47)
             21..24: 2, 0, 3, 5 (10; 1..24 = 57)
      maqqef 1..10: 22, 28, 33, 12, 17, 21, 29, 16, 13, 16 (207)
             11..20: 24, 29, 37, 31, 33, 20, 27, 29, 42, 21 (293; 1..20 = 500)
             21..24: 21, 29, 27, 24 (101; 1..24 = 601)

Usage (batch 3 — cumulative chapters 1..24, complete book):
  python3 scripts/build_2sa_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/2Sam.xml --upto 24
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
EXPECTED_WLC_2SA_SHA256 = "e7793e141ed94eadbd2dfb23936abbb4062e81a7dcd41114a6e36644f50b8333"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "2SA"
BOOK_SLUG = "2sa"
BOOK_NAME = "사무엘하"
BOOK_NAME_EN = "2 Samuel"
OSIS_BOOK_ID = "2Sam"
TOTAL_CHAPTERS = 24
BATCH_STEP = 10
# 2 Samuel is built in three batches: batch 1 = chapters 1..10 (is_partial true),
# batch 2 = cumulative chapters 1..20 (is_partial true), final batch 3 =
# cumulative chapters 1..24 (is_partial false, complete).
BATCH_CHAPTERS = 24
ALLOWED_UPTO = (10, 20, 24)
EXPECTED_WLC_VERSES = 695
EXPECTED_KRV_VERSES = 695
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 2 Samuel: none — both sources have 695 rows/verses for the whole book.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 24 chapters (WLC 2Sam.xml, 695 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 32, 44, 26,
    22, 51, 39, 25,
]
# Chapter verse counts for all 24 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 695 rows; chapters 1..17 and 20..24 match WLC 1:1,
# ch18 33 / ch19 43 differ from WLC 32 / 44 — a later batch's mapping).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 33, 43, 26,
    22, 51, 39, 25,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
# Chapters 1..10 are aligned 1:1 with WLC numbering (no omissions).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    27, 32, 39, 12, 25, 23, 29, 18, 13, 19,
    27, 31, 39, 33, 37, 23, 29, 33, 43, 26,
    22, 51, 39, 25,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 2 Samuel: none — all 695 verses end with sof pasuq.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..17 and 20 are aligned 1:1 with WLC. Chapters 18..19 shift:
    KRV 18:33 = WLC 19:1, and KRV 19:1..43 = WLC 19:2..44 (44 he_ref verses).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside 2 Samuel (chapters 1..{TOTAL_CHAPTERS})")
    if ch == 18 and v == 33:
        return ((19, 1),)
    if ch == 19:
        return ((19, v + 1),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '13:1' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verses whose WLC reference differs from the 개역한글 slot (1..20: 44 verses):
# KRV 18:33 = WLC 19:1 and KRV 19:1..43 = WLC 19:2..44.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key): (wlc_chapter, wlc_verse) -> [(ketiv, qere), ...].
# Chapters 1..10: 13 verses / 15 pairs — 1:8, 1:11, 1:16, 2:23, 3:2, 3:3,
# 3:12, 3:15, 3:25, 5:2 (three pairs), 5:8, 5:24, 10:9.
# One qere-only verse in 1..10: 8:3 (reading text only). No ketiv-only verse.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 8): [("ויאמר", "וָאֹמַ֣ר")],
    (1, 11): [("בבגדו", "בִּבְגָדָ֖יו")],
    (1, 16): [("דמיך", "דָּמְךָ֖")],
    (2, 23): [("תחתו", "תַּחְתָּ֑יו")],
    (3, 2): [("וילדו", "וַיִּוָּלְד֧וּ")],
    (3, 3): [("לאביגל", "לַאֲֽבִיגַ֕יִל")],
    (3, 12): [("תחתו", "תַּחְתָּ֥יו")],
    (3, 15): [("לוש", "לָֽיִשׁ")],
    (3, 25): [("מבואך", "מ֣וֹבָאֶ֔ךָ")],
    (5, 2): [("הייתה", "הָיִ֛יתָ"), ("מוציא", "הַמּוֹצִ֥יא"), ("והמבי", "וְהַמֵּבִ֖יא")],
    (5, 8): [("שנאו", "שְׂנֻאֵ֖י")],
    (5, 24): [("בשמעך", "כְּֽשָׁמְעֲךָ֞")],
    (10, 9): [("בישראל", "יִשְׂרָאֵ֔ל")],
    # ── batch 2: WLC chapters 11..20 (38 verses / 40 pairs) ──
    (11, 24): [("ויראו", "וַיֹּר֨וּ"), ("המוראים", "הַמּוֹרִ֤ים")],
    (12, 9): [("בעינו", "בְּעֵינַי֒")],
    (12, 20): [("שמלתו", "שִׂמְלֹתָ֔יו")],
    (12, 22): [("יחנני", "וְחַנַּ֥נִי")],
    (12, 24): [("ויקרא", "וַתִּקְרָ֤א")],
    (12, 31): [("במלכן", "בַּמַּלְבֵּ֔ן")],
    (13, 8): [("ותלוש", "וַתָּ֨לָשׁ֙")],
    (13, 34): [("עינו", "עֵינָ֔יו")],
    (13, 37): [("עמיחור", "עַמִּיה֖וּד")],
    (14, 7): [("שום", "שִׂים")],
    (14, 11): [("מהרבית", "מֵהַרְבַּ֞ת")],
    (14, 22): [("עבדו", "עַבְדֶּֽךָ")],
    (14, 30): [("והוצתיה", "וְהַצִּית֣וּהָ")],
    (15, 8): [("ישיב", "יָשׁ֨וֹב")],
    (15, 20): [("אנועך", "אֲנִֽיעֲךָ֤")],
    (15, 28): [("בעברות", "בְּעַֽרְב֖וֹת")],
    (16, 2): [("ולהלחם", "וְהַלֶּ֤חֶם")],
    (16, 8): [("תחתו", "תַּחְתָּ֔יו")],
    (16, 10): [("כי", "כֹּ֣ה"), ("וכי", "כִּ֤י")],
    (16, 12): [("בעוני", "בְּעֵינִ֑י")],
    (16, 18): [("לא", "ל֥וֹ")],
    (17, 12): [("באחת", "בְּאַחַ֤ד")],
    (18, 3): [("לעזיר", "לַעְזֽוֹר")],
    (18, 8): [("נפצית", "נָפֹ֖צֶת")],
    (18, 12): [("ולא", "וְל֨וּא")],
    (18, 13): [("בנפשו", "בְנַפְשִׁי֙")],
    (18, 17): [("לאהלו", "לְאֹהָלָֽיו")],
    (18, 18): [("בחיו", "בְחַיָּיו֙")],
    (18, 20): [("על", "עַל־כֵּ֥ן")],
    (19, 7): [("לא", "ל֣וּ")],
    (19, 19): [("בעינו", "בְּעֵינָ֑יו")],
    (19, 32): [("בירדן", "הַיַּרְדֵּֽן")],
    (19, 41): [("ויעברו", "הֶעֱבִ֣ירוּ")],
    (20, 5): [("וייחר", "וַיּ֕וֹחֶר")],
    (20, 8): [("ועלו", "וְעָלָ֞יו")],
    (20, 14): [("ויקלהו", "וַיִּקָּ֣הֲל֔וּ")],
    (20, 23): [("הכרי", "הַכְּרֵתִ֖י")],
    (20, 25): [("ושיא", "וּשְׁוָ֖א")],
    # ── batch 3: chapters 21..24 (25 verses / 32 pairs) ──
    (21, 4): [("לי", "לָ֜נוּ")],
    (21, 6): [("ינתן", "יֻתַּן")],
    (21, 9): [("שבעתים", "שְׁבַעְתָּ֖ם"), ("והם", "וְהֵ֨מָּה"), ("תחלת", "בִּתְחִלַּ֖ת")],
    (21, 12): [("תלום", "תְּלָא֥וּם"), ("שם הפלשתים", "שָׁ֨מָּה֙ פְּלִשְׁתִּ֔ים")],
    (21, 16): [("וישבו", "וְיִשְׁבִּ֨י")],
    (21, 20): [("מדין", "מָד֗וֹן")],
    (21, 21): [("שמעי", "שִׁמְעָ֖ה")],
    (22, 8): [("ותגעש", "וַיִּתְגָּעַ֤שׁ")],
    (22, 15): [("ויהמם", "וַיָּהֹֽם")],
    (22, 23): [("משפטו", "מִשְׁפָּטָ֖יו")],
    (22, 33): [("דרכו", "דַּרְכִּֽי")],
    (22, 34): [("רגליו", "רַגְלַ֖י")],
    (22, 51): [("מגדיל", "מִגְדּ֖וֹל")],
    (23, 8): [("העצנו", "הָֽעֶצְנִ֔י"), ("אחד", "אֶחָֽת")],
    (23, 9): [("ואחרו", "וְאַחֲרָ֛יו"), ("דדי", "דֹּד֖וֹ"), ("גברים", "הַגִּבֹּרִ֜ים")],
    (23, 13): [("שלשים", "שְׁלֹשָׁ֜ה")],
    (23, 18): [("השלשי", "הַשְּׁלֹשָׁ֔ה")],
    (23, 20): [("חי", "חַ֛יִל"), ("האריה", "הָאֲרִ֛י")],
    (23, 21): [("אשר", "אִ֣ישׁ")],
    (23, 35): [("חצרו", "חֶצְרַי֙")],
    (23, 37): [("נשאי", "נֹשֵׂ֕א")],
    (24, 14): [("רחמו", "רַֽחֲמָ֔יו")],
    (24, 16): [("האורנה", "הָאֲרַ֥וְנָה")],
    (24, 18): [("ארניה", "אֲרַ֥וְנָה")],
    (24, 22): [("בעינו", "בְּעֵינָ֑יו")],
}
# Verses with a qere reading and no ketiv word (variant note only): 8:3 (1..10)
# and 16:23 (11..20).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {(8, 3): "פְּרָֽת", (16, 23): "אִ֖ישׁ"}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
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
    * x-reversednun: attach U+05C6 (none in 2 Samuel)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * x-suspended: a suspended letter <seg> nested inside a word — kept as
      part of that word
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
        fail(f"WLC 2Sam.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_2SA_SHA256:
        fail(
            "WLC 2Sam.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_2SA_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
            he = wlc[r]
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
    ap = argparse.ArgumentParser(description="Build/extend 2 Samuel KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/2Sam.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 24 batch 3 — complete; batch boundaries 10, 20, 24)")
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
        f"OK: {args.index} (2SA entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + the 27 NT entries MAT .. REV untouched; 2SA placed after 1SA, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of 2 Samuel are included (24/24)")


if __name__ == "__main__":
    main()
