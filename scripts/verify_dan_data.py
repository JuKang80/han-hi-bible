#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Daniel data (data/books/dan.json).

Daniel is a 12-chapter Old Testament book added in one complete batch
(chapters 1..12, 357 verse slots — 개역한글 357 · WLC 357, is_partial false,
total_chapters 12; the twenty-seventh OT book, placed after EZK, before the
New Testament entries — 54 entries = OT 27 + NT 27).

Daniel 2:4~7:28 is written in Biblical Aramaic (아람어), not Hebrew: the WLC
original text is kept verbatim like the rest of the OT, and the span is
recorded in book.aramaic_span metadata.

Checks (exit non-zero on any failure):
  1. index.json DAN entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 12, total_chapters 12, is_partial
     false, verse_slots 357) + dan.json structure, chapters 1..12, contiguous
     verse numbers; GEN .. EZK (first twenty-six OT books) unchanged, DAN
     twenty-seventh (index 26, after EZK, before the New Testament); the 27 NT
     entries (MAT .. REV) present, in order and untouched; index has 54 book
     entries (27 OT + 27 NT) and no partial book.
  2. No "undefined"/"null"/"empty-string leaks"; no ko_omitted and no
     he_omitted verse anywhere in Daniel (both sources have all 357 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks; all 357 WLC verses (Dan.xml) end with sof pasuq (U+05C3) — no
     exception; no reversed nun (U+05C6); no puncta extraordinaria
     (U+05C4/U+05C5); no large/small/suspended letter.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 357 Daniel rows (no ko omission).
  5. Hebrew (WLC) text is verbatim identical to the reading text parsed from
     the pinned WLC Dan.xml (openscriptures/morphhb, when --wlc is given)
     under the versification-aware slot → WLC mapping below. Every WLC verse
     1..12 is used exactly once (357).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (357 WLC verses / 357 KRV rows · 357
     slots, 12 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: commas in 12
     verses / 22 commas — 2:38 (1), 3:14 (2), 3:26 (2), 4:3 (2), 4:13 (1),
     4:23 (1), 5:2 (1), 5:4 (5), 5:23 (4), 6:4 (1), 9:4 (1), 9:16 (1). Daniel
     has no parenthesis, square bracket, period, 낫표, ellipsis or 셀라.
     개역한글 3장 is 30 verses (Protestant canon) — the Septuagint additions
     (3:24~90 etc.) are not included.
  9. Ketiv/qere (slot = 개역한글 chapter:verse; WLC verse in the comment; ch4
     and ch6 verses shifted by the mapping): 80 slots carry 116 ketiv/qere
     pairs — listed in EXPECTED_QERE. `he` carries the qere reading and the
     verse keeps ketiv, qere and he_note fields. Morpheme dividers ("/") are
     removed from ketiv/qere. No qere-only verse and no ketiv-only verse
     anywhere in Daniel.
 10. Versification: 66 slots carry a he_ref verse-number note —
     개역한글 4:1..3 = WLC 3:31..33 (KJV 4:1..4:3) · 4:4..37 = WLC 4:1..34
     (KJV 4:4..4:37) · 5:31 = WLC 6:1 (KJV 5:31) · 6:1..28 = WLC 6:2..29
     (KJV 6:1..6:28). Everything else in 1..12 (1..3, 5:1..30, 7..12) is 1:1
     with WLC. Confirmed by the 66 WLC KJV cross-reference notes (WLC 3:31..33
     KJV:Dan.4.1..4.3 · WLC 4:1..34 KJV:Dan.4.4..4.37 · WLC 6:1 KJV:Dan.5.31 ·
     WLC 6:2..29 KJV:Dan.6.1..6.28).
 11. Special marks (WLC 4.20 Daniel 1..12):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5);
     - no large/small/suspended letters anywhere in Daniel;
     - paseq 40 slots / 44 marks (by slot chapter 0, 3, 2, 7, 6, 3, 2, 3, 8,
       2, 3, 1; 4:18 · 6:26 · 9:18 · 9:19 carry two each) · maqqef 277 slots /
       646 marks (by slot chapter 17, 38, 23, 34, 19, 25, 27, 23, 19, 16, 29, 7);
     - x-pe 22 and x-samekh 8 are paragraph markers (not verse text, skipped);
     - WLC <note> 217 = 116 variant + 35 editorial (n="q" 9 · "n" 8 · "1" 6 ·
       "k" 5 · "y" 5 · "a" 1 · exegesis 1) + 66 KJV notes; no mid-verse split.
 12. Aramaic span recorded: book.aramaic_span = 2:4~7:28 (2:4 carries אֲרָמִ֑ית
     and the Aramaic section runs to the end of 7:28; 8:1 is Hebrew again).

Usage:
  python3 scripts/verify_dan_data.py \\
      --data data/books/dan.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Dan.xml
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
EXPECTED_WLC_DAN_SHA256 = "e63592e843bfe907758853affb352f049296cce1df95e747d65a48b29ab486a4"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 357
EXPECTED_KRV_VERSES = 357
TOTAL_CHAPTERS = 12
BATCH_CHAPTERS = 12
BATCH_BOUNDARIES = (12,)
# WLC Dan.xml chapter verse counts (WLC numbering, 357 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [21, 49, 33, 34, 30, 29, 28, 27, 27, 21, 45, 13]
# KRV 1961 chapter verse counts (pinned sqlite, 357 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

# Aramaic span metadata expected in dan.json (2:4~7:28, 성서 아람어).
EXPECTED_ARAMAIC_SPAN = {
    "start": "2:4",
    "end": "7:28",
    "note": "다니엘 2:4~7:28은 히브리어가 아니라 아람어(성서 아람어)로 쓰인 구간입니다. WLC 원문을 그대로 실었습니다.",
}

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..3:30, 5:1..30 and 7..12 are aligned 1:1 with WLC 4.20 Dan.xml.
    Two boundaries shift (WLC / KJV numbering differs from 개역한글):
      - chapter 3→4: 개역한글 4:1..3 = WLC 3:31..33 (KJV:Dan.4.1..4.3),
        개역한글 4:4..37 = WLC 4:1..34 (KJV:Dan.4.4..4.37)
      - chapter 5→6: 개역한글 5:1..30 = WLC 5:1..30, 개역한글 5:31 = WLC 6:1
        (KJV:Dan.5.31), 개역한글 6:1..28 = WLC 6:2..29 (KJV:Dan.6.1..6.28)
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 4:
        if v <= 3:
            return ((3, 30 + v),)
        return ((4, v - 3),)
    if ch == 5:
        if v <= 30:
            return ((5, v),)
        return ((6, 1),)
    if ch == 6:
        return ((6, v + 1),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): 66 he_ref slots — 개역한글
# 4:1..37 = WLC 3:31..33 + 4:1..34 · 개역한글 5:31 = WLC 6:1 · 개역한글
# 6:1..28 = WLC 6:2..29. All other slots (1..3, 5:1..30, 7..12) are 1:1.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Daniel 1..12 (slot = 개역한글 chapter:verse):
# Ketiv/qere pairs (slot key = 개역한글 chapter:verse; the WLC verse is given in
# the comment for the shifted chapters 4 and 6): (chapter, verse) ->
# [(ketiv, qere), ...]. Whole book: 80 verses / 116 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 4): [("מאום", "מוּם֩")],
    (2, 4): [("לעבדיך", "לְעַבְדָ֖ךְ")],
    (2, 5): [("לכשדיא", "לְכַשְׂדָּאֵ֔י")],
    (2, 9): [("הזמנתון", "הִזְדְּמִנְתּוּן֙")],
    (2, 10): [("כשדיא", "כַשְׂדָּאֵ֤י")],
    (2, 22): [("ונהירא", "וּנְהוֹרָ֖א")],
    (2, 26): [("האיתיך", "הַֽאִיתָ֣ךְ")],
    (2, 33): [("מנהון", "מִנְּהֵין֙"), ("ומנהון", "וּמִנְּהֵ֖ין")],
    (2, 38): [("דארין", "דָֽיְרִ֣ין")],
    (2, 39): [("ארעא", "אֲרַע"), ("תליתיא", "תְלִיתָאָ֤ה")],
    (2, 40): [("רביעיה", "רְבִ֣יעָאָ֔ה")],
    (2, 41): [("מנהון", "מִנְּהֵ֞ן"), ("ומנהון", "וּמִנְּהֵ֣ין")],
    (2, 42): [("מנהון", "מִנְּהֵ֥ין"), ("ומנהון", "וּמִנְּהֵ֣ין")],
    (2, 43): [("די", "וְדִ֣י")],
    (3, 3): [("וקאמין", "וְקָֽיְמִין֙")],
    (3, 5): [("קיתרוס", "קַתְר֨וֹס")],
    (3, 7): [("קיתרס", "קַתְר֤וֹס")],
    (3, 10): [("אנתה", "אַ֣נְתְּ"), ("קיתרס", "קַתְר֨וֹס"), ("וסיפניה", "וְסוּפֹּ֣נְיָ֔ה")],
    (3, 12): [("עליך", "עֲלָ֤ךְ"), ("לאלהיך", "לֵֽאלָהָךְ֙")],
    (3, 15): [("קיתרס", "קַתְר֣וֹס")],
    (3, 18): [("לאלהיך", "לֵֽאלָהָךְ֙"), ("איתינא", "אִיתַ֣נָא")],
    (3, 19): [("אשתנו", "אֶשְׁתַּנִּ֔י")],
    (3, 21): [("פטישיהון", "פַּטְּשֵׁיה֔וֹן")],
    (3, 25): [("רביעיא", "רְֽבִיעָאָ֔ה")],
    (3, 26): [("עליא", "עִלָּאָ֖ה")],
    (3, 28): [("גשמיהון", "גֶשְׁמְה֗וֹן")],
    (3, 29): [("שלה", "שָׁלוּ֙")],
    # ---- chapter 4: slot 4:1..3 = WLC 3:31..33; slot 4:4..37 = WLC 4:1..34 ----
    (4, 1): [("דארין", "דָיְרִ֥ין")],            # WLC 3:31
    (4, 2): [("עליא", "עִלָּאָ֑ה")],              # WLC 3:32
    (4, 7): [("עללין", "עָלִּ֗ין"), ("כשדיא", "כַּשְׂדָּאֵ֖י")],   # WLC 4:4
    (4, 12): [("ידרון", "יְדוּרָן֙")],            # WLC 4:9
    (4, 16): [("אנושא", "אֲנָשָׁ֣א")],            # WLC 4:13
    (4, 17): [("עליא", "עִלָּאָ֜ה"), ("אנושא", "אֲנָשָׁ֗א"), ("עליה", "עֲלַֽהּ")],   # WLC 4:14
    (4, 18): [("ואנתה", "וְאַ֨נְתְּ"), ("ואנתה", "וְאַ֣נְתְּ")],   # WLC 4:15
    (4, 19): [("מראי", "מָרִ֕י"), ("לשנאיך", "לְשָֽׂנְאָ֖ךְ"), ("לעריך", "לְעָרָֽךְ")],   # WLC 4:16
    (4, 22): [("אנתה", "אַנְתְּ")],               # WLC 4:19
    (4, 24): [("עליא", "עִלָּאָה֙"), ("מראי", "מָרִ֥י")],   # WLC 4:21
    (4, 27): [("עליך", "עֲלָ֔ךְ"), ("וחטיך", "וַחֲטָאָךְ֙")],   # WLC 4:24
    (4, 32): [("עליך", "עֲלָ֑ךְ")],               # WLC 4:29
    (4, 34): [("ולעליא", "וּלְעִלָּאָה֙")],        # WLC 4:31
    (4, 35): [("דארי", "דָּיְרֵ֤י"), ("ודארי", "וְדָיְרֵ֖י")],   # WLC 4:32
    # ---- chapter 5: 1:1 with WLC 5:1..30 (slot 5:31 = WLC 6:1 has no qere) ----
    (5, 5): [("נפקו", "נְפַ֨קָה֙")],
    (5, 7): [("כשדיא", "כַּשְׂדָּאֵ֖י"), ("והמונכא", "וְהַֽמְנִיכָ֤א")],
    (5, 8): [("עללין", "עָֽלִּ֔ין"), ("ופשרא", "וּפִשְׁרֵ֖הּ")],
    (5, 10): [("עללת", "עַלַּ֑ת")],
    (5, 13): [("אנתה", "אַנְתְּ")],
    (5, 14): [("עליך", "עֲלָ֔ךְ")],
    (5, 16): [("עליך", "עֲלָ֔ךְ"), ("תוכל", "תִיכּ֥וּל"), ("תוכל", "תִּכ֨וּל"), ("והמונכא", "וְהַֽמְנִיכָ֤א")],
    (5, 18): [("אנתה", "אַ֖נְתְּ"), ("עליא", "עִלָּאָ֔ה")],
    (5, 19): [("זאעין", "זָיְעִ֥ין")],
    (5, 21): [("שוי", "שַׁוִּ֗יְו"), ("עליא", "עִלָּאָה֙"), ("עליה", "עֲלַֽהּ")],
    (5, 22): [("ואנתה", "וְאַ֤נְתְּ")],
    (5, 23): [("קדמיך", "קָֽדָמָ֗ךְ"), ("ואנתה", "וְאַ֨נְתְּ"), ("ורברבניך", "וְרַבְרְבָנָ֜ךְ")],
    (5, 29): [("והמונכא", "וְהַֽמְנִיכָ֥א")],
    (5, 30): [("כשדיא", "כַשְׂדָּאָֽה")],
    # ---- chapter 6: slot 6:1..28 = WLC 6:2..29 (slot = WLC verse - 1) ----
    (6, 13): [("עליך", "עֲלָ֤ךְ")],               # WLC 6:14
    (6, 16): [("אנתה", "אַ֤נְתְּ")],               # WLC 6:17
    (6, 20): [("אנתה", "אַ֤נְתְּ")],               # WLC 6:21
    (6, 22): [("קדמיך", "קָֽדָמָךְ֙")],            # WLC 6:23
    (6, 25): [("דארין", "דָיְרִ֥ין")],             # WLC 6:26
    (6, 26): [("זאעין", "זָיְעִין֙")],             # WLC 6:27
    (6, 28): [("פרסיא", "פָּרְסָאָֽה")],           # WLC 6:29
    (7, 5): [("שניה", "שִׁנַּ֑הּ")],
    (7, 6): [("גביה", "גַּבַּ֑הּ")],
    (7, 7): [("רביעיה", "רְֽבִיעָאָ֡ה"), ("ברגליה", "בְּרַגְלַ֣הּ")],
    (7, 8): [("ביניהון", "בֵּֽינֵיהֵ֔ן"), ("אתעקרו", "אֶתְעֲקַ֖רָה"), ("קדמיה", "קֳדָמַ֑הּ")],
    (7, 10): [("אלפים", "אַלְפִין֙"), ("רבון", "רִבְבָ֖ן")],
    (7, 19): [("כלהון", "כָּלְּהֵ֑ין"), ("שניה", "שִׁנַּ֤הּ")],
    (7, 20): [("ונפלו", "וּנְפַ֥לָה"), ("קדמיה", "קֳדָמַ֖הּ")],
    (7, 23): [("רביעיא", "רְבִיעָאָה֙")],
    (7, 25): [("עליא", "עִלָּאָה֙")],
    (8, 11): [("הרים", "הוּרַ֣ם")],
    (9, 5): [("והרשענו", "הִרְשַׁ֣עְנוּ")],
    (9, 12): [("דבריו", "דְּבָר֣וֹ")],
    (9, 18): [("פקחה", "פְּקַ֣ח")],
    (9, 24): [("ולחתם", "וּלְהָתֵ֤ם"), ("חטאות", "חַטָּאת֙")],
    (11, 10): [("ובנו", "וּבָנָ֣יו"), ("ויתגרו", "וְיִתְגָּרֶ֖ה"), ("מעזה", "מָעֻזּֽוֹ")],
    (11, 12): [("ירום", "וְרָ֣ם")],
    (11, 18): [("וישב", "וְיָשֵׂ֧ם")],
    (11, 39): [("הכיר", "יַכִּ֖יר")],
}
# Verses with a qere reading and no ketiv word: none in Daniel.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Daniel.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (2, 38), (3, 14), (3, 26), (4, 3), (4, 13), (4, 23),
    (5, 2), (5, 4), (5, 23), (6, 4), (9, 4), (9, 16),
]
EXPECTED_COMMA_MARKS = 22
EXPECTED_COMMA_PER_VERSE: dict[tuple[int, int], int] = {
    (2, 38): 1, (3, 14): 2, (3, 26): 2, (4, 3): 2, (4, 13): 1, (4, 23): 1,
    (5, 2): 1, (5, 4): 5, (5, 23): 4, (6, 4): 1, (9, 4): 1, (9, 16): 1,
}
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (slot chapters 1..12, data).
EXPECTED_PASEQ_BY_CHAPTER = [0, 3, 2, 7, 6, 3, 2, 3, 8, 2, 3, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [17, 38, 23, 34, 19, 25, 27, 23, 19, 16, 29, 7]
EXPECTED_PASEQ_MARKS = 44
EXPECTED_MAQQEF_MARKS = 646
EXPECTED_PASEQ_SLOTS: list[tuple[int, int]] = [
    (2, 23), (2, 24), (2, 35), (3, 2), (3, 15),
    (4, 9), (4, 12), (4, 18), (4, 23), (4, 25), (4, 34), (4, 36),
    (5, 2), (5, 7), (5, 12), (5, 21), (5, 23), (5, 29),
    (6, 7), (6, 10), (6, 26),
    (7, 9), (7, 28),
    (8, 3), (8, 5), (8, 7),
    (9, 12), (9, 13), (9, 15), (9, 17), (9, 18), (9, 19), (9, 24), (9, 27),
    (10, 12), (10, 13), (11, 14), (11, 17), (11, 18), (12, 7),
]

# The 26 OT entries before Daniel (GEN .. EZK), unchanged — from verify_ezk_data.py.
EXPECTED_OT_ENTRIES = [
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
    {"code": "ISA", "slug": "isa", "name": "이사야", "name_en": "Isaiah", "testament": "OT", "chapters": 66, "total_chapters": 66, "is_partial": False, "verse_slots": 1289, "ko_verses": 1289, "he_verses": 1289, "path": "data/books/isa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JER", "slug": "jer", "name": "예레미야", "name_en": "Jeremiah", "testament": "OT", "chapters": 52, "total_chapters": 52, "is_partial": False, "verse_slots": 1360, "ko_verses": 1360, "he_verses": 1360, "path": "data/books/jer.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LAM", "slug": "lam", "name": "예레미야애가", "name_en": "Lamentations", "testament": "OT", "chapters": 5, "total_chapters": 5, "is_partial": False, "verse_slots": 154, "ko_verses": 154, "he_verses": 154, "path": "data/books/lam.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EZK", "slug": "ezk", "name": "에스겔", "name_en": "Ezekiel", "testament": "OT", "chapters": 48, "total_chapters": 48, "is_partial": False, "verse_slots": 1271, "ko_verses": 1271, "he_verses": 1271, "path": "data/books/ezk.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]

EXPECTED_DAN_ENTRY = {"code": "DAN", "slug": "dan", "name": "다니엘", "name_en": "Daniel", "testament": "OT", "chapters": 12, "total_chapters": 12, "is_partial": False, "verse_slots": 357, "ko_verses": 357, "he_verses": 357, "path": "data/books/dan.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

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


def parse_wlc_verse(v_el) -> str:
    """Reading text only (qere at the ketiv slot), same rules as build_dan_data.py.

    Daniel has no qere-only and no ketiv-only verse; editorial notes and
    KJV cross-reference notes (KJV:Dan.x.y) are not verse text.
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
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
        elif tag == "note" and el.attrib.get("type") == "variant":
            rdg = el.find(f"{WLC_NS}rdg")
            qt = "".join(rdg.itertext()).strip().replace("/", "") if rdg is not None else ""
            if not qt:
                if pending_ketivs:
                    append_word(out, " ".join(pending_ketivs), after_maqqef)
                    after_maqqef = False
                    pending_ketivs = []
                continue
            pending_ketivs = []
            append_word(out, qt, after_maqqef)
            after_maqqef = False
    if pending_ketivs:
        raise SystemExit(f"ketiv without qere ({pending_ketivs}) in {v_el.attrib.get('osisID', '?')}")
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/dan.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Dan.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Daniel
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Daniel
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    dan_entries = [b for b in entries if b.get("code") == "DAN" or b.get("slug") == "dan"]
    check("index has exactly one DAN entry", len(dan_entries) == 1, str(len(dan_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("EZK is the twenty-sixth entry (after LAM, before DAN) and unchanged",
          len(entries) > 25 and entries[25] == EXPECTED_OT_ENTRIES[25],
          str(entries[25]) if len(entries) > 25 else None)
    check("DAN is the twenty-seventh entry (after EZK, before NT)",
          len(entries) > 26 and entries[26] == EXPECTED_DAN_ENTRY,
          str(entries[26]) if len(entries) > 26 else None)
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
    if dan_entries:
        entry = dan_entries[0]
        check("index DAN path", entry.get("path") == "data/books/dan.json")
        check("index DAN slug", entry.get("slug") == "dan")
        check("index DAN name", entry.get("name") == "다니엘")
        check("index DAN name_en", entry.get("name_en") == "Daniel")
        check("index DAN testament OT", entry.get("testament") == "OT")
        check("index DAN chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index DAN total_chapters == 12", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index DAN is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index DAN editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index DAN he_is_translation = false", entry.get("he_is_translation") is False)
        check("index DAN verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index DAN ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index DAN he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index DAN entry equals expected (complete 12 chapters, 357 slots, 357 he)", entry == EXPECTED_DAN_ENTRY, str(entry))
    check("index has no partial book (54/54 complete: 27 OT is_partial false + 27 NT without is_partial)",
          all(b.get("is_partial") is False for b in entries if b.get("testament") == "OT")
          and all("is_partial" not in b for b in entries if b.get("testament") == "NT"),
          str([b.get("code") for b in entries if b.get("is_partial")]))

    check("book code DAN", data["book"]["code"] == "DAN")
    check("book slug dan", data["book"]["slug"] == "dan")
    check("book name 다니엘", data["book"]["name"] == "다니엘")
    check("book name_en Daniel", data["book"].get("name_en") == "Daniel")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 12", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (12 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (12/12 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")
    check("book.aramaic_span records the Aramaic section 2:4~7:28",
          data["book"].get("aramaic_span") == EXPECTED_ARAMAIC_SPAN, str(data["book"].get("aramaic_span")))
    check("book.aramaic_span note says 아람어 (not Hebrew) and the range 2:4~7:28",
          isinstance(data["book"].get("aramaic_span"), dict)
          and "아람어" in data["book"]["aramaic_span"].get("note", "")
          and "2:4" in data["book"]["aramaic_span"].get("start", "")
          and "7:28" in data["book"]["aramaic_span"].get("end", ""),
          str(data["book"].get("aramaic_span")))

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
    paseq_marks = 0
    maqqef_marks = 0
    he_ref_found: list[tuple[int, int]] = []
    wlc_used: list[tuple[int, int]] = []
    no_sof_expected_found: list[tuple[int, int]] = []
    reversed_found: list[tuple[int, int]] = []
    puncta_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='DAN'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    small_letters: list[tuple[int, int, str]] = []
    split_wlc_verses: list[tuple[int, int]] = []
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    wlc_notes_total = 0
    wlc_variant = 0
    wlc_editorial = 0
    wlc_exegesis = 0
    wlc_kjv = 0
    kjv_seen: dict[tuple[int, int], str] = {}
    pe_count = 0
    samekh_count = 0
    used_wlc_keys = {
        r
        for c in range(1, loaded_n + 1)
        for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        for r in wlc_refs_for(c, v)
    }
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Dan.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_DAN_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Dan"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                wlc_src[(cn, vn)] = parse_wlc_verse(v_el)
                if (cn, vn) not in used_wlc_keys:
                    continue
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
                for el in v_el.iter():
                    if el.tag.endswith("seg"):
                        st = el.attrib.get("type")
                        if st in ("x-large", "x-small"):
                            (large_letters if st == "x-large" else small_letters).append((cn, vn, el.text or ""))
                        if st == "x-pe":
                            pe_count += 1
                        if st == "x-samekh":
                            samekh_count += 1
                kl = list(v_el.findall("o:w[@type='x-ketiv']", OSIS_NS))
                ql = [n for n in list(v_el) if n.tag.split("}")[-1] == "note" and n.attrib.get("type") == "variant"]
                if ql and kl:
                    qere_wlc_verses += 1
                    qere_wlc_pairs += len(kl)

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        contiguous = vs == list(range(1, len(vs) + 1))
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
            notes.append("verse numbers not contiguous")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")
        if i <= BATCH_CHAPTERS and he_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} WLC verses (slot chapter)")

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
                    paseq_marks += he.count(PASEQ)
                if MAQQEF in he:
                    maqqef_verses += 1
                    maqqef_marks += he.count(MAQQEF)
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
            # versification: KRV slot (i, v) maps to WLC verse(s) refs
            refs = wlc_refs_for(i, x.get("v"))
            expected_ref_str = wlc_ref_label(refs) if refs != ((i, x.get("v")),) else None
            he_ref = x.get("he_ref")
            wlc_used.extend(refs)
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                expected_he = " ".join(wlc_src.get(r, "") for r in refs)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(refs)})")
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
    check("total verse slots matches pinned 개역한글 slot counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check("verse-number difference verses (he_ref + he_note) match expected (66 slots: 4:1..37 · 5:31 · 6:1..28)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("verse-number differences only in chapters 4, 5:31 and 6",
          all(c in (4, 6) or (c == 5 and v == 31) for c, v in he_ref_found),
          str([r for r in he_ref_found if not (r[0] in (4, 6) or (r[0] == 5 and r[1] == 31))][:5]))
    check("chapters 1..3, 5:1..30 and 7..12 are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (4, 5, 6) for x in ch["verses"])
          and not any("he_ref" in x for x in data["chapters"][4]["verses"][:30]),
          str([r for r in he_ref_found if r[0] not in (4, 5, 6)][:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Daniel: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Daniel", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (357, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 Daniel 357/357, no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Daniel 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Daniel)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    check(f"chapters 1..{loaded_n}: maqqef marks {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    check(f"chapters 1..{loaded_n}: paseq marks {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] and small_letters == [] if wlc_src is not None else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters) + " / " + str(small_letters))
    if args.wlc and wlc_src is not None:
        check("WLC Dan.xml WLC verses == 357", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        check("WLC <note> stats: 217 = 116 variant + 35 editorial (exegesis 1) + 66 KJV",
              (wlc_notes_total, wlc_variant, wlc_editorial, wlc_exegesis, wlc_kjv) == (217, 116, 35, 1, 66),
              f"total {wlc_notes_total} variant {wlc_variant} editorial {wlc_editorial} exegesis {wlc_exegesis} KJV {wlc_kjv}")
        expected_kjv: dict[tuple[int, int], str] = {}
        for n in range(1, 4):
            expected_kjv[(3, 30 + n)] = f"KJV:Dan.4.{n}"
        for n in range(1, 35):
            expected_kjv[(4, n)] = f"KJV:Dan.4.{n + 3}"
        expected_kjv[(6, 1)] = "KJV:Dan.5.31"
        for n in range(2, 30):
            expected_kjv[(6, n)] = f"KJV:Dan.6.{n - 1}"
        check("WLC KJV cross-reference notes match expected (66: WLC 3:31..33 · 4:1..34 · 6:1..29)",
              kjv_seen == expected_kjv and len(expected_kjv) == 66,
              f"{len(kjv_seen)} vs {len(expected_kjv)}; diff {sorted(set(kjv_seen.items()) ^ set(expected_kjv.items()))[:3]}")
        check("no mid-verse KJV marker split (all KJV notes verse-initial)",
              all(len(t.split("׃")) <= 2 for t in wlc_src.values()), "split")
        check("x-pe 22 · x-samekh 8 paragraph markers in used WLC verses",
              (pe_count, samekh_count) == (22, 8), f"{pe_count} / {samekh_count}")
        check("WLC ketiv/qere pairs: 80 used verses / 116 pairs",
              (qere_wlc_verses, qere_wlc_pairs) == (80, 116), f"{qere_wlc_verses} / {qere_wlc_pairs}")
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite DAN rows == 357", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Dan.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Dan 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Daniel 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Daniel 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Daniel 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_dan = json.dumps(data, ensure_ascii=False)
    check("dan.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_dan and '"badge":"번역본"' not in raw_dan)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_DAN_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("dan.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 4), (2, 4), (2, 33), (3, 10), (3, 14), (3, 30),
        (4, 1), (4, 2), (4, 3), (4, 4), (4, 17), (4, 18), (4, 37),
        (5, 4), (5, 16), (5, 23), (5, 30), (5, 31), (6, 1), (6, 13), (6, 28),
        (7, 1), (7, 28), (8, 1), (9, 24), (9, 25), (11, 10), (12, 13),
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
        if isinstance(x.get("ko"), str) and ("「" in x["ko"] or "»" in x["ko"])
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
    check("bracketed verses in loaded Daniel chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Daniel chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (2:38·3:14·3:26·4:3·4:13·4:23·5:2·5:4·5:23·6:4·9:4·9:16 — 12 verses / 22 commas)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("comma count total == 22", sum(x.get("ko", "").count(",") for x in vmap.values()) == 22,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma count per verse matches expected",
          {r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES} == EXPECTED_COMMA_PER_VERSE,
          str({r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES}))
    check("ellipsis verses in loaded Daniel chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Daniel chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Daniel chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 verses in loaded Daniel chapters (1961): none, matches expected", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (유다 왕 여호야김이 위에 있은지 삼년에 …)",
          vmap.get((1, 1), {}).get("ko") == '유다 왕 여호야김이 위에 있은지 삼년에 바벨론 왕 느부갓네살이 예루살렘에 이르러 그것을 에워쌌더니',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (בִּשְׁנַ֣ת שָׁל֔וֹשׁ … וַיָּ֥צַר עָלֶֽיהָ׃)",
          vmap.get((1, 1), {}).get("he") == 'בִּשְׁנַ֣ת שָׁל֔וֹשׁ לְמַלְכ֖וּת יְהוֹיָקִ֣ים מֶֽלֶךְ־יְהוּדָ֑ה בָּ֣א נְבוּכַדְנֶאצַּ֧ר מֶֽלֶךְ־בָּבֶ֛ל יְרוּשָׁלִַ֖ם וַיָּ֥צַר עָלֶֽיהָ׃',
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 21 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 21 and data["chapters"][0]["ko_count"] == 21
          and data["chapters"][0]["he_count"] == 21
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses")}))
    x41 = vmap.get((4, 1), {})
    check("4:1 = WLC 3:31 (he_ref 3:31, KJV 4:1) + ketiv/qere דארין→דָיְרִ֥ין, he is WLC 3:31 נְבוּכַדְנֶצַּ֣ר מַלְכָּ֗א …",
          x41.get("he_ref") == "3:31" and x41.get("he") == 'נְבוּכַדְנֶצַּ֣ר מַלְכָּ֗א לְֽכָל־עַֽמְמַיָּ֞א אֻמַיָּ֧א וְלִשָּׁנַיָּ֛א דִּֽי־דָיְרִ֥ין בְּכָל־אַרְעָ֖א שְׁלָמְכ֥וֹן יִשְׂגֵּֽא׃'
          and x41.get("ketiv") == "דארין" and x41.get("qere") == "דָיְרִ֥ין"
          and "절 번호 차이: 개역한글 4:1 = 히브리어 WLC 3:31" in x41.get("he_note", "")
          and "케티브" in x41.get("he_note", ""),
          str(x41)[:300])
    x44 = vmap.get((4, 4), {})
    check("4:4 = WLC 4:1 (he_ref 4:1), he is WLC 4:1 אֲנָ֣ה נְבוּכַדְנֶצַּ֗ר …",
          x44.get("he_ref") == "4:1" and x44.get("he") == 'אֲנָ֣ה נְבוּכַדְנֶצַּ֗ר שְׁלֵ֤ה הֲוֵית֙ בְּבֵיתִ֔י וְרַעְנַ֖ן בְּהֵיכְלִֽי׃',
          str(x44)[:240])
    x437 = vmap.get((4, 37), {})
    check("4:37 = WLC 4:34 (he_ref 4:34) — last slot of KRV chapter 4",
          x437.get("he_ref") == "4:34" and x437.get("he", "").startswith("כְּעַ֞ן אֲנָ֣ה נְבוּכַדְנֶצַּ֗ר")
          and x437.get("he", "").endswith("לְהַשְׁפָּלָֽה׃"),
          str(x437)[:240])
    check("chapter 4 has 37 slots, all with he_ref (3:31..3:33 then 4:1..4:34)",
          len(data["chapters"][3]["verses"]) == 37
          and [x.get("he_ref") for x in data["chapters"][3]["verses"]] == ["3:31", "3:32", "3:33"] + [f"4:{n}" for n in range(1, 35)],
          str([x.get("he_ref") for x in data["chapters"][3]["verses"]][:5]))
    x531 = vmap.get((5, 31), {})
    check("5:31 = WLC 6:1 (he_ref 6:1, KJV 5:31), he is WLC 6:1 וְדָרְיָ֨וֶשׁ֙ מָֽדָיָ֔א …",
          x531.get("he_ref") == "6:1" and x531.get("he") == 'וְדָרְיָ֨וֶשׁ֙ מָֽדָיָ֔א קַבֵּ֖ל מַלְכוּתָ֑א כְּבַ֥ר שְׁנִ֖ין שִׁתִּ֥ין וְתַרְתֵּֽין׃'
          and "절 번호 차이: 개역한글 5:31 = 히브리어 WLC 6:1" in x531.get("he_note", ""),
          str(x531)[:260])
    check("chapter 5 has 31 slots; only 5:31 carries he_ref (5:1..30 are 1:1 with WLC 5:1..30)",
          len(data["chapters"][4]["verses"]) == 31
          and [x["v"] for x in data["chapters"][4]["verses"] if "he_ref" in x] == [31]
          and all("he_ref" not in x for x in data["chapters"][4]["verses"][:30]),
          str([x["v"] for x in data["chapters"][4]["verses"] if "he_ref" in x]))
    x61 = vmap.get((6, 1), {})
    check("6:1 = WLC 6:2 (he_ref 6:2), he is WLC 6:2 שְׁפַר֙ קֳדָ֣ם דָּרְיָ֔וֶשׁ …",
          x61.get("he_ref") == "6:2" and x61.get("he") == 'שְׁפַר֙ קֳדָ֣ם דָּרְיָ֔וֶשׁ וַהֲקִים֙ עַל־מַלְכוּתָ֔א לַאֲחַשְׁדַּרְפְּנַיָּ֖א מְאָ֣ה וְעֶשְׂרִ֑ין דִּ֥י לֶהֱוֺ֖ן בְּכָל־מַלְכוּתָֽא׃'
          and "절 번호 차이: 개역한글 6:1 = 히브리어 WLC 6:2" in x61.get("he_note", ""),
          str(x61)[:260])
    x628 = vmap.get((6, 28), {})
    check("6:28 = WLC 6:29 (he_ref 6:29) + ketiv/qere פרסיא→פָּרְסָאָֽה — last verse of KRV chapter 6",
          x628.get("he_ref") == "6:29" and x628.get("ketiv") == "פרסיא" and x628.get("qere") == "פָּרְסָאָֽה"
          and "פָּרְסָאָֽה" in x628.get("he", "") and x628.get("ko") == '이 다니엘이 다리오왕의 시대와 바사 사람 고레스왕의 시대에 형통하였더라',
          str(x628)[:260])
    check("chapter 6 has 28 slots, all with he_ref (6:2..6:29)",
          len(data["chapters"][5]["verses"]) == 28
          and [x.get("he_ref") for x in data["chapters"][5]["verses"]] == [f"6:{n}" for n in range(2, 30)],
          str([x.get("he_ref") for x in data["chapters"][5]["verses"]][:5]))
    check("chapter 7:1 is aligned 1:1 again after the chapter 6 shift (no he_ref)", "he_ref" not in vmap.get((7, 1), {}),
          str(vmap.get((7, 1), {}).get("he_ref")))
    check("3:30 is the last verse of KRV chapter 3, aligned 1:1 (no he_ref), ends with sof pasuq",
          vmap.get((3, 30), {}).get("ko") == '왕이 드디어 사드락과 메삭과 아벳느고를 바벨론 도에서 더욱 높이니라'
          and "he_ref" not in vmap.get((3, 30), {}) and ends_with_sof_pasuq(vmap.get((3, 30), {}).get("he", "")),
          str(vmap.get((3, 30), {}))[:200])
    check("5:4 Korean text keeps the five commas (그 금, 은, 동, 철, 목, 석으로 …)",
          vmap.get((5, 4), {}).get("ko") == '무리가 술을 마시고는 그 금, 은, 동, 철, 목, 석으로 만든 신들을 찬양하니라'
          and vmap.get((5, 4), {}).get("ko", "").count(",") == 5,
          str(vmap.get((5, 4), {}).get("ko")))
    check("5:23 Korean text keeps the four commas (금, 은, 동, 철과 목, 석으로 …)",
          vmap.get((5, 23), {}).get("ko", "").count(",") == 4, str(vmap.get((5, 23), {}).get("ko")))
    check("3:14 Korean text keeps both commas (사드락, 메삭, 아벳느고야 …)",
          vmap.get((3, 14), {}).get("ko", "").count(",") == 2, str(vmap.get((3, 14), {}).get("ko")))
    check("2:4 is the start of the Aramaic section (he contains אֲרָמִ֑ית, ketiv/qere לעבדיך→לְעַבְדָ֖ךְ)",
          "אֲרָמִ֑ית" in vmap.get((2, 4), {}).get("he", "")
          and vmap.get((2, 4), {}).get("ketiv") == "לעבדיך" and vmap.get((2, 4), {}).get("qere") == "לְעַבְדָ֖ךְ",
          str(vmap.get((2, 4), {}))[:220])
    check("7:28 is the last verse of the Aramaic section and 8:1 is Hebrew again",
          "עַד־כָּ֖ה סוֹפָ֣א" in vmap.get((7, 28), {}).get("he", "")
          and vmap.get((8, 1), {}).get("he", "").startswith("בִּשְׁנַ֣ת שָׁל֔וֹשׁ לְמַלְכ֖וּת"),
          str(vmap.get((8, 1), {}).get("he"))[:120])
    for ref, ket, qer in [((1, 4), "מאום", "מוּם֩"), ((2, 33), "מנהון ומנהון", "מִנְּהֵין֙ וּמִנְּהֵ֖ין"),
                          ((5, 16), "עליך תוכל תוכל והמונכא", "עֲלָ֔ךְ תִיכּ֥וּל תִּכ֨וּל וְהַֽמְנִיכָ֤א"),
                          ((9, 24), "ולחתם חטאות", "וּלְהָתֵ֤ם חַטָּאת֙"),
                          ((11, 10), "ובנו ויתגרו מעזה", "וּבָנָ֣יו וְיִתְגָּרֶ֖ה מָעֻזּֽוֹ"),
                          ((11, 39), "הכיר", "יַכִּ֖יר")]:
        xq = vmap.get(ref, {})
        ok = xq.get("ketiv") == ket and xq.get("qere") == qer and "케티브" in xq.get("he_note", "")
        for _k, _q in zip(ket.split(" "), qer.split(" ")):
            ok = ok and _q in xq.get("he", "")
        check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket} → qere {qer}, he carries qere", ok, str(xq)[:220])
    check("11:10 ketiv/qere is a slot with 3 pairs (ובנו · ויתגרו · מעזה) and no he_ref",
          len(expected_qere.get((11, 10), [])) == 3 and "he_ref" not in vmap.get((11, 10), {}),
          str(vmap.get((11, 10), {}))[:200])
    x1213 = vmap.get((12, 13), {})
    check("12:13 Korean text (last verse of Daniel — 너는 가서 마지막을 기다리라 …) and WLC 12:13",
          x1213.get("ko") == '너는 가서 마지막을 기다리라 이는 네가 평안히 쉬다가 끝날에는 네 업을 누릴 것임이니라'
          and x1213.get("he") == 'וְאַתָּ֖ה לֵ֣ךְ לַקֵּ֑ץ וְתָנ֛וּחַ וְתַעֲמֹ֥ד לְגֹרָלְךָ֖ לְקֵ֥ץ הַיָּמִֽין׃'
          and "he_ref" not in x1213,
          str(x1213)[:200])
    check("complete state: 12/12 chapters, is_partial false, total_chapters 12 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 12 and data["book"]["total_chapters"] == 12
          and dan_entries and dan_entries[0].get("is_partial") is False
          and dan_entries[0].get("chapters") == 12,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..12: 21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13 verse slots (357; KRV 357)",
          [c["verse_count"] for c in data["chapters"]] == [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]
          and [c["ko_count"] for c in data["chapters"]] == [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]
          and sum(c["verse_count"] for c in data["chapters"]) == 357
          and sum(c["ko_count"] for c in data["chapters"]) == 357,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..12: he_count 21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13 (357; WLC 357)",
          [c["he_count"] for c in data["chapters"]] == [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]
          and sum(c["he_count"] for c in data["chapters"]) == 357,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 357/357 Hebrew slots end with sof pasuq · paseq 40 verses (44 marks) · maqqef 277 verses (646 marks)",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 357
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 40
          and sum(x["he"].count(PASEQ) for c in data["chapters"] for x in c["verses"]) == 44
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 277
          and sum(x["he"].count(MAQQEF) for c in data["chapters"] for x in c["verses"]) == 646,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..12 = 0, 3, 2, 7, 6, 3, 2, 3, 8, 2, 3, 1 · maqqef = 17, 38, 23, 34, 19, 25, 27, 23, 19, 16, 29, 7",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == [0, 3, 2, 7, 6, 3, 2, 3, 8, 2, 3, 1]
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == [17, 38, 23, 34, 19, 25, 27, 23, 19, 16, 29, 7],
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("paseq verses are the expected 40 slot keys (4:18 · 6:26 · 9:18 · 9:19 carry two marks each)",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"]) == EXPECTED_PASEQ_SLOTS,
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check("whole book totals: 357 slots · 357 KRV · 357 WLC · ko_omitted 0 · he_omitted 0",
          total_slots == 357 and total_ko == 357 and total_he == 357 and omitted_found == []
          and sof_pasuq_missing == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Daniel 1..12 = 80 verses / 116 pairs",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys())
          and len(EXPECTED_QERE) == 80 and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 116,
          f"{len([r for r, x in vmap.items() if 'ketiv' in x and 'qere' in x])} / {sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE)}")
    check("qere-only verses in Daniel 1..12: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Daniel 1..12: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at he_ref (66) ∪ ketiv/qere (80) verses (at most 146), none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())),
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())))[:5]))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Daniel 1..12 = 66 slots: 4:1..37 → WLC 3:31..33 + 4:1..34 · 5:31 → 6:1 · 6:1..28 → 6:2..29",
          he_ref_in_data == [(4, v) for v in range(1, 38)] + [(5, 31)] + [(6, v) for v in range(1, 29)]
          and [vmap[(4, v)]["he_ref"] for v in range(1, 38)] == ["3:31", "3:32", "3:33"] + [f"4:{n}" for n in range(1, 35)]
          and vmap[(5, 31)]["he_ref"] == "6:1"
          and [vmap[(6, v)]["he_ref"] for v in range(1, 29)] == [f"6:{n}" for n in range(2, 30)],
          f"{len(he_ref_in_data)}")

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
