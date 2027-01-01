#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Proverbs sequential data (data/books/pro.json).

Loaded state: chapters 1..31 — Proverbs complete (is_partial false,
total_chapters 31 — 915 slots, 915 KRV rows, 915 WLC verses mapped 1:1
onto the 915 slots; batch 1 = 1..15 at 440, batch 2 = 16..31 adds 475).
This file audits the loaded 1..N state (currently N = 31, complete).

Whole-book specifics:
  * Proverbs has no superscription / title verse in WLC and no `KJV:` verse
    marker: every slot of every chapter is a plain 1:1 whole WLC verse
    (he_ref 0, he_omitted 0, ko_omitted 0; no merged or split verse; no
    개역한글 「상동」 skip — printed verse numbers are contiguous 1..N).
  * 개역한글(1961) sqlite has 915 rows (chapter counts 33, 22, 35, 27, 23,
    35, 27, 36, 18, 32, 31, 28, 25, 35, 33, 33, 28, 24, 29, 30, 31, 29, 35,
    34, 28, 28, 27, 28, 27, 33, 31) and WLC Prov.xml has 915 verses with
    the same per-chapter counts. Batch 1 (1..15) = 440; batch 2 (16..31) =
    475 (33, 28, 24, 29, 30, 31, 29, 35, 34, 28, 28, 27, 28, 27, 33, 31).
  * ketiv/qere 63 verses / 69 pairs — 1..15: 18 verses / 19 pairs (1:27,
    2:7, 2:8, 3:15, 3:27, 3:28, 3:30, 3:34, 4:16, 6:14, 6:16, 8:17, 8:35,
    11:3, 12:14, 13:20 two pairs, 14:21, 15:14); 16..31: 45 verses / 50
    pairs (16:19, 16:27, 17:13, 17:27, 18:17, 18:19, 19:7, 19:16, 19:19,
    20:4, 20:16, 20:20, 20:21, 20:30, 21:19, 21:29 two pairs, 22:3, 22:8,
    22:11, 22:14, 22:20, 22:25, 23:5 two pairs, 23:6, 23:24 four pairs,
    23:26, 23:29, 23:31, 24:1, 24:17, 25:24, 26:2, 26:21, 26:24, 27:10,
    27:15, 27:20, 27:24, 28:8, 28:16, 30:10, 30:18, 31:4, 31:16, 31:18;
    EXPECTED_QERE). No ketiv-only / qere-only verse in the whole book.
  * WLC marks 1..31: every verse ends with sof pasuq (915/915 — no
    exception) · paseq 57 slots / 60 marks (1..15: 19/19 · 16..31: 38/41 —
    by chapter 16..31: 2, 0, 0, 2, 0, 2, 2, 2, 8, 3, 1, 3, 2, 0, 9, 2; ch30
    has 3 extra paseq marks: 30:4 three · 30:15 two) · maqqef 578 slots / 906 marks
    (1..15: 258/376 · 16..31: 320/530) · no reversed nun (U+05C6), no
    puncta extraordinaria (U+05C4/U+05C5), no suspended letter
    (x-suspended). The whole book's only small letter is the small nun
    (x-small <seg>) inside the word וְ֝נִרְגָּ֗ן at WLC 16:28 (kept inline
    inside its word); the only x-samekh is the paragraph marker after 24:22
    (not verse text).
  * WLC `<note>` 1..31: 142 = 69 variant (the 63 ketiv/qere verses; 13:20 /
    21:29 / 23:5 two notes, 23:24 four) + 73 editorial (1..15: 60 = 19+41 ·
    16..31: 82 = 50+32 — n="Q" 6 · n="U" 6 · n="c" 6 · n="C" 5 · n="n" 4 ·
    n="q" 1 · n="y" 1 · n="v" 1 · n="a" 1 · n="6" 1) + 0 KJV markers.
    No verse is split into parts.
  * 개역한글(1961) punctuation 1..31: commas in 21 verses (35 commas: 1..15
    15 verses / 22 commas · 16..31 6 verses / 13 commas — 17:3 one, 21:30
    two, 24:33 two, 27:21 two, 30:4 five, 31:6 one) · no parentheses,
    period, square bracket, ellipsis, 낫표 or 셀라.

Checks (exit non-zero on any failure):
  1. index.json PRO entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 31, total_chapters 31, is_partial
     false, 915 slots) + pro.json structure, chapters 1..N, contiguous verse
     numbers; GEN..PSA (first nineteen OT books unchanged, PSA nineteenth)
     + PRO (twentieth, after PSA) before the 27 NT entries (MAT .. REV)
     present, in order and untouched (47 entries).
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for
     explicitly flagged `ko_omitted` verses — Proverbs has no omission
     (ko_omitted: none; 915 sqlite rows = 915 slots).
  3. Per chapter: slot/KRV/WLC counts, verse numbers contiguous, every
     verse has Hebrew letters + niqqud and ends with sof pasuq, no reversed
     nun / puncta / suspended letter, paseq/maqqef slot counts by chapter,
     ketiv/qere fields (ketiv · qere · he_note) match EXPECTED_QERE and the
     reading text carries the qere, no he_ref anywhere, no unexpected
     he_note.
  4. Totals: slots 915 = KRV 915 = WLC 915; data.counts; paseq 57 slots /
     60 marks; maqqef 578 slots / 906 marks; commas 21 verses / 35 marks;
     no parentheses / period / bracket / ellipsis / quote; ketiv/qere 63
     verses / 69 pairs; he_note 63 = the ketiv/qere verses only.
  5. Spot checks 1..15 (unchanged batch 1): 1:1 (ko + he + ben-david
     maqqef), 1:9 paseq, 1:27 ketiv/qere with the paseq after the qere
     (כְשׁוֹאָ֨ה ׀), 1:33 chapter end, 2:7·2:8 adjacent ketiv/qere, 3:18
     עֵץ־חַיִּ֣ים maqqef, 3:28 paseq + ketiv/qere, 3:34 qere, 5:21 paseq,
     8:17·8:35 ketiv/qere, 13:20 two pairs, 15:14 ketiv/qere, 15:25 paseq,
     15:33 last verse of batch 1.
     Spot checks 16..31 (batch 2): 16:28 the small nun x-small <seg> kept
     inline inside וְ֝נִרְגָּ֗ן, 24:22 x-samekh paragraph marker excluded from
     the verse text, 21:29 two pairs, 23:5 two pairs, 23:24 four pairs,
     30:15 paseq ×2, 17:3·21:30·24:33·27:21·30:4·31:6 commas, 30:18·31:4·
     31:16·31:18 ketiv/qere, 31:31 last verse of the book.
  6. With --krv/--wlc: source hashes (WLC Prov.xml SHA-256 964f99c0…b161,
     commit 2408955), KRV/WLC verbatim text, whole-book counts (915/915),
     chapter counts, every WLC verse ends with sof pasuq, WLC notes 142 = 0
     KJV + 69 variant + 73 editorial, ketiv/qere 63 verses / 69 pairs, no
     KJV split parts, x-small only at WLC 16:28, x-samekh only at 24:22,
     x-pe 51.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
import unicodedata
import xml.etree.ElementTree as ET

HEBREW_LETTER_RE = re.compile(r"[\u05D0-\u05EA]")
NIQQUD_RE = re.compile(r"[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]")

FORBIDDEN_CODEPOINTS = [
    [0xAC1C, 0xC5ED, 0xAC1C, 0xC815],  # prohibited Korean revision
    [0xBC14, 0xB978, 0xC131, 0xACBD],  # prohibited Korean edition
    [0x0042, 0x0048, 0x0053],
    [0x0042, 0x0048, 0x0051],
    [0x004E, 0x0041, 0x0032, 0x0038],
    [0x0055, 0x0042, 0x0053, 0x0035],
]
FORBIDDEN_STRINGS = ["".join(chr(c) for c in cps) for cps in FORBIDDEN_CODEPOINTS]

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

EXPECTED_WLC_COMMIT = "2408955b1f3a1ea8acfdf5f51155674917e491b0"
EXPECTED_WLC_PRO_SHA256 = "964f99c00239b53b854c4686c99490c8d1ac7664784a30afdfc23781a3abb161"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 915
EXPECTED_KRV_VERSES = 915
TOTAL_CHAPTERS = 31
BATCH_CHAPTERS = 31
BATCH_BOUNDARIES = (15, 31)

EXPECTED_CHAPTER_VERSE_COUNTS = [
    33, 22, 35, 27, 23, 35, 27, 36, 18, 32,
    31, 28, 25, 35, 33, 33, 28, 24, 29, 30,
    31, 29, 35, 34, 28, 28, 27, 28, 27, 33,
    31,
]
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = list(EXPECTED_CHAPTER_VERSE_COUNTS)
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (contiguous 1..N — no «상동» skips)."""
    return list(range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1] + 1))


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s) — always 1:1."""
    if ch > TOTAL_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside Proverbs (chapters 1..{TOTAL_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# Verse-number differences: none in Proverbs (no slot carries he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere pairs — 1..15: 18 verses / 19 pairs; whole book: 63 verses / 69 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 27): [("כשאוה", "כְשׁוֹאָ֨ה")],
    (2, 7): [("וצפן", "יִצְפֹּ֣ן")],
    (2, 8): [("חסידו", "חֲסִידָ֣יו")],
    (3, 15): [("מפניים", "מִפְּנִינִ֑ים")],
    (3, 27): [("ידיך", "יָדְךָ֣")],
    (3, 28): [("לרעיך", "לְרֵֽעֲךָ֨")],
    (3, 30): [("תרוב", "תָּרִ֣יב")],
    (3, 34): [("ולעניים", "וְ֝לַעֲנָוִ֗ים")],
    (4, 16): [("יכשולו", "יַכְשִֽׁילוּ")],
    (6, 14): [("מדנים", "מִדְיָנִ֥ים")],
    (6, 16): [("תועבות", "תּוֹעֲבַ֥ת")],
    (8, 17): [("אהביה", "אֹהֲבַ֣י")],
    (8, 35): [("מצאי", "מָצָ֣א")],
    (11, 3): [("ושדם", "יְשָׁדֵּֽם")],
    (12, 14): [("ישוב", "יָשִׁ֥יב")],
    (13, 20): [("הלוך", "הוֹלֵ֣ךְ"), ("וחכם", "יֶחְכָּ֑ם")],
    (14, 21): [("עניים", "עֲנָוִ֣ים")],
    (15, 14): [("ופני", "וּפִ֥י")],
    (16, 19): [("עניים", "עֲנָוִ֑ים")],
    (16, 27): [("שפתיו", "שְׂ֝פָת֗וֹ")],
    (17, 13): [("תמיש", "תָמ֥וּשׁ")],
    (17, 27): [("וקר", "יְקַר")],
    (18, 17): [("יבא", "וּבָֽא")],
    (18, 19): [("ומדונים", "וּ֝מִדְיָנִ֗ים")],
    (19, 7): [("לא", "לוֹ")],
    (19, 16): [("יומת", "יָמֽוּת")],
    (19, 19): [("גרל", "גְּֽדָל")],
    (20, 4): [("ישאל", "וְשָׁאַ֖ל")],
    (20, 16): [("נכרים", "נָכְרִיָּ֣ה")],
    (20, 20): [("באישון", "בֶּאֱשׁ֥וּן")],
    (20, 21): [("מבחלת", "מְבֹהֶ֣לֶת")],
    (20, 30): [("תמריק", "תַּמְר֣וּק")],
    (21, 19): [("מדונים", "מִדְיָנִ֣ים")],
    (21, 29): [("יכין", "יָבִ֬ין"), ("דרכיו", "דַּרְכּֽוֹ")],
    (22, 3): [("ויסתר", "וְנִסְתָּ֑ר")],
    (22, 8): [("יקצור", "יִקְצָר")],
    (22, 11): [("טהור", "טְהָר")],
    (22, 14): [("יפול", "יִפָּל")],
    (22, 20): [("שלשום", "שָׁלִישִׁ֑ים")],
    (22, 25): [("ארחתו", "אֹֽרְחֹתָ֑יו")],
    (23, 5): [("התעוף", "הֲתָ֤עִיף"), ("ועיף", "יָע֥וּף")],
    (23, 6): [("תתאו", "תִּ֝תְאָ֗יו")],
    (23, 24): [("גול", "גִּ֣יל"), ("יגול", "יָ֭גִיל"), ("יולד", "וְיוֹלֵ֥ד"), ("וישמח", "יִשְׂמַח")],
    (23, 26): [("תרצנה", "תִּצֹּֽרְנָה")],
    (23, 29): [("מדונים", "מִדְיָנִ֨ים")],
    (23, 31): [("בכיס", "בַּכּ֣וֹס")],
    (24, 1): [("תתאו", "תִּ֝תְאָ֗יו")],
    (24, 17): [("אויביך", "אֽ֭וֹיִבְךָ")],
    (25, 24): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (26, 2): [("לא", "ל֣וֹ")],
    (26, 21): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (26, 24): [("בשפתו", "בִּ֭שְׂפָתָיו")],
    (27, 10): [("ורעה", "וְרֵ֪עַ")],
    (27, 15): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (27, 20): [("ואבדה", "וַ֭אֲבַדּוֹ")],
    (27, 24): [("דור", "וָדֽוֹר")],
    (28, 8): [("ובתרבית", "וְתַרְבִּ֑ית")],
    (28, 16): [("שנאי", "שֹׂ֥נֵא")],
    (30, 10): [("אדנו", "אֲדֹנָ֑יו")],
    (30, 18): [("וארבע", "וְ֝אַרְבָּעָ֗ה")],
    (31, 4): [("או", "אֵ֣י")],
    (31, 16): [("נטע", "נָ֣טְעָה")],
    (31, 18): [("בליל", "בַלַּ֣יְלָה")],
}
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽은 말(케레)을 실었습니다."
QERE_NOTE_ACTUAL = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
PASEQ = "\u05C0"
MAQQEF = "\u05BE"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"
SMALL_NUN = "\u05DF"

EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = []
EXPECTED_REVERSED_NUN_SLOTS: list[tuple[int, int]] = []
EXPECTED_PUNCTUM_SLOTS: list[tuple[int, int]] = []
EXPECTED_SUSPENDED_WLC: list[tuple[int, int]] = []
EXPECTED_LARGE_SMALL_SLOTS: list[tuple[int, int]] = []

EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 3), (2, 16), (2, 18), (5, 11), (6, 5), (6, 10), (6, 24), (7, 5),
    (7, 6), (7, 7), (7, 9), (7, 12), (8, 23), (8, 25), (8, 26),
    (17, 3), (21, 30), (24, 33), (27, 21), (30, 4), (31, 6),
]
EXPECTED_COMMA_TOTAL = 35
EXPECTED_SELAH_SLOTS: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []

# WLC marks by slot chapter (1..31; 1..15 checked at loaded 15).
EXPECTED_PASEQ_BY_CHAPTER = [
    3, 0, 1, 0, 1, 5, 1, 5, 1, 1, 0, 0, 0, 0, 1,
    2, 0, 0, 2, 0, 2, 2, 2, 8, 3, 1, 3, 2, 0, 9, 2,
]
EXPECTED_MAQQEF_BY_CHAPTER = [
    15, 10, 26, 20, 15, 24, 15, 25, 12, 14, 17, 15, 16, 19, 15,
    24, 20, 17, 19, 21, 17, 17, 30, 24, 21, 19, 14, 14, 16, 27, 20,
]
EXPECTED_PASEQ_MARKS = 60
EXPECTED_MAQQEF_MARKS = 906
EXPECTED_PASEQ_MARKS_FULL = 60

EXPECTED_WLC_NOTES_TOTAL = 142
EXPECTED_WLC_KJV_NOTES = 0
EXPECTED_WLC_VARIANT_NOTES = 69
EXPECTED_WLC_EDITORIAL_NOTES = 73
EXPECTED_WLC_KJV_BY_CHAPTER = [0] * BATCH_CHAPTERS
EXPECTED_SPLIT_WLC_VERSES: list[tuple[int, int]] = []
EXPECTED_XSMALL_WHOLE_BOOK = [(16, 28)]
EXPECTED_XSAMEKH_WHOLE_BOOK = [(24, 22)]
EXPECTED_XPE_WHOLE_BOOK = 51

EXPECTED_OT_ENTRIES = [
    {"code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT",
     "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533,
     "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT",
     "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213,
     "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT",
     "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859,
     "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT",
     "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288,
     "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT",
     "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959,
     "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT",
     "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658,
     "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JDG", "slug": "jdg", "name": "사사기", "name_en": "Judges", "testament": "OT",
     "chapters": 21, "total_chapters": 21, "is_partial": False, "verse_slots": 618,
     "ko_verses": 618, "he_verses": 618, "path": "data/books/jdg.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "RUT", "slug": "rut", "name": "룻기", "name_en": "Ruth", "testament": "OT",
     "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 85,
     "ko_verses": 85, "he_verses": 85, "path": "data/books/rut.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1SA", "slug": "1sa", "name": "사무엘상", "name_en": "1 Samuel", "testament": "OT",
     "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 809,
     "ko_verses": 809, "he_verses": 809, "path": "data/books/1sa.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2SA", "slug": "2sa", "name": "사무엘하", "name_en": "2 Samuel", "testament": "OT",
     "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 695,
     "ko_verses": 695, "he_verses": 695, "path": "data/books/2sa.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1KI", "slug": "1ki", "name": "열왕기상", "name_en": "1 Kings", "testament": "OT",
     "chapters": 22, "total_chapters": 22, "is_partial": False, "verse_slots": 816,
     "ko_verses": 816, "he_verses": 816, "path": "data/books/1ki.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT",
     "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719,
     "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1CH", "slug": "1ch", "name": "역대상", "name_en": "1 Chronicles", "testament": "OT",
     "chapters": 29, "total_chapters": 29, "is_partial": False, "verse_slots": 942,
     "ko_verses": 941, "he_verses": 942, "path": "data/books/1ch.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT",
     "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822,
     "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT",
     "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280,
     "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT",
     "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406,
     "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT",
     "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167,
     "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOB", "slug": "job", "name": "욥기", "name_en": "Job", "testament": "OT",
     "chapters": 42, "total_chapters": 42, "is_partial": False, "verse_slots": 1068,
     "ko_verses": 1068, "he_verses": 1068, "path": "data/books/job.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]
EXPECTED_PSA_ENTRY = {
    "code": "PSA", "slug": "psa", "name": "시편", "name_en": "Psalms", "testament": "OT",
    "chapters": 150, "total_chapters": 150, "is_partial": False, "verse_slots": 2457,
    "ko_verses": 2457, "he_verses": 2457, "path": "data/books/psa.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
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
EXPECTED_PRO_ENTRY = {
    "code": "PRO", "slug": "pro", "name": "잠언", "name_en": "Proverbs", "testament": "OT",
    "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 915,
    "ko_verses": 915, "he_verses": 915, "path": "data/books/pro.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}


checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def he_letters(s: str) -> str:
    """Hebrew letters only (no niqqud, no maqqef/paseq/sof pasuq, no spaces)."""
    return (NIQQUD_RE.sub("", s).replace(MAQQEF, "").replace(PASEQ, "")
            .replace(SOF_PASUQ, "").replace(" ", ""))


def vmap_find(data: dict, ch_num: int, v_num: int) -> dict:
    for c in data.get("chapters", []):
        if c.get("chapter") == ch_num:
            for x in c.get("verses", []):
                if x.get("v") == v_num:
                    return x
    return {}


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
    """Reading text (+ ketiv/qere pairs, ketiv-only, parts) — same rules as build_pro_data.py."""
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


def wlc_text_for_slot(ch: int, v: int, wlc_whole: dict) -> str:
    return " ".join(wlc_whole.get(p, "") for p in wlc_parts_for(ch, v))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/pro.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Prov.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    ch_entries = [b for b in entries if b.get("code") == "PRO" or b.get("slug") == "pro"]
    check("index has exactly one PRO entry", len(ch_entries) == 1, str(len(ch_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged) ".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("PSA is the nineteenth entry (after JOB, before PRO)", len(entries) > 18 and entries[18] == EXPECTED_PSA_ENTRY,
          str(entries[18]) if len(entries) > 18 else None)
    check("PRO is the twentieth entry (after PSA, before ECC/NT)", len(entries) > 19 and entries[19] == EXPECTED_PRO_ENTRY,
          str(entries[19]) if len(entries) > 19 else None)
    check("the 27 NT entries follow the Old Testament entries in the same order",
          len(nt_entries) == len(EXPECTED_NT_ENTRIES) and all(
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
    if ch_entries:
        entry = ch_entries[0]
        check("index PRO path", entry.get("path") == "data/books/pro.json")
        check("index PRO slug", entry.get("slug") == "pro")
        check("index PRO name", entry.get("name") == "잠언")
        check("index PRO name_en", entry.get("name_en") == "Proverbs")
        check("index PRO testament OT", entry.get("testament") == "OT")
        check("index PRO chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index PRO total_chapters == 31", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index PRO is_partial matches loaded chapters (true at 15, false at 31)",
              entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index PRO editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index PRO he_is_translation = false", entry.get("he_is_translation") is False)
        check("index PRO verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index PRO ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index PRO he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code PRO", data["book"]["code"] == "PRO")
    check("book slug pro", data["book"]["slug"] == "pro")
    check("book name 잠언", data["book"]["name"] == "잠언")
    check("book name_en Proverbs", data["book"].get("name_en") == "Proverbs")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 31", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (15 partial · 31 complete)",
          loaded_n in BATCH_BOUNDARIES, str(loaded_n))

    ed = data.get("editions", {})
    check("editions.he WLC (id wlc, is_translation false, badge 원문)",
          ed.get("he", {}).get("id") == "wlc" and ed.get("he", {}).get("is_translation") is False
          and ed.get("he", {}).get("badge") == "원문")
    check("editions.he source_commit == pinned morphhb commit",
          ed.get("he", {}).get("source_commit") == EXPECTED_WLC_COMMIT)
    check("editions.he source_sha256 == pinned Prov.xml SHA-256",
          ed.get("he", {}).get("source_sha256") == EXPECTED_WLC_PRO_SHA256)
    check("editions.ko id krv1961", ed.get("ko", {}).get("id") == "krv1961")
    check("editions.he niqqud and cantillation true",
          ed.get("he", {}).get("niqqud") is True and ed.get("he", {}).get("cantillation") is True)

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
        if kind == "NULL" and path.endswith(".ko"):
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
    qere_found: list[tuple[int, int]] = []
    he_note_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='PRO'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    wlc_notes_total = wlc_kjv = wlc_variant = wlc_editorial = 0
    wlc_kjv_by_chapter = [0] * BATCH_CHAPTERS
    split_wlc_verses: list[tuple[int, int]] = []
    large_letters: list[tuple[int, int, str]] = []
    suspended_wlc: list[tuple[int, int]] = []
    xsmall_whole: list[tuple[int, int]] = []
    xsamekh_whole: list[tuple[int, int]] = []
    xpe_whole = 0
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Prov.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_PRO_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Prov"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                for el in v_el.iter():
                    if el.tag.endswith("seg"):
                        t = el.attrib.get("type")
                        if t == "x-pe":
                            xpe_whole += 1
                        elif t == "x-samekh":
                            xsamekh_whole.append((cn, vn))
                        elif t == "x-small":
                            xsmall_whole.append((cn, vn))
                if cn <= loaded_n:
                    if len(parts) > 1:
                        split_wlc_verses.append((cn, vn))
                    if pairs:
                        qere_wlc_verses += 1
                        qere_wlc_pairs += len(pairs)
                    for el in v_el.iter():
                        if el.tag.endswith("seg") and el.attrib.get("type") in ("x-large", "x-small"):
                            large_letters.append((cn, vn, el.text or ""))
                        if el.tag.endswith("seg") and el.attrib.get("type") == "x-suspended":
                            suspended_wlc.append((cn, vn))
                    for n in list(v_el):
                        if n.tag.split("}")[-1] == "note":
                            wlc_notes_total += 1
                            if n.attrib.get("type") == "variant":
                                wlc_variant += 1
                            elif "".join(n.itertext()).strip().startswith("KJV:"):
                                wlc_kjv += 1
                                wlc_kjv_by_chapter[cn - 1] += 1
                            else:
                                wlc_editorial += 1

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        expected_vs = slot_verse_numbers(i)
        contiguous = vs == expected_vs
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
            notes.append("verse numbers do not match the printed 개역한글 slot numbers")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if i <= loaded_n and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= loaded_n and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")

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
                    notes.append(f"unexpected reversed nun at {ref}")
                if PUNCTUM in he or "\u05C5" in he:
                    puncta_found.append(ref)
                    notes.append(f"unexpected punctum at {ref}")
                if PASEQ in he:
                    paseq_verses += 1
                if MAQQEF in he:
                    maqqef_verses += 1
                stripped = NIQQUD_RE.sub("", he)
                if stripped and not HEBREW_LETTER_RE.search(stripped):
                    notes.append(f"strip check failed at {ref}")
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
            # versification: Proverbs is 1:1 in every slot (no he_ref anywhere)
            parts = wlc_parts_for(i, x.get("v"))
            whole_refs = [(p[0], p[1]) for p in parts]
            wlc_used.extend(whole_refs)
            if not is_plain_1to1(i, x.get("v"), parts):
                notes.append(f"non-1:1 mapping at {ref}")
            if "he_ref" in x:
                he_ref_found.append(ref)
                notes.append(f"unexpected he_ref at {ref}")
            if "he_omitted" in x:
                notes.append(f"unexpected he_omitted at {ref}")
            if wlc_src is not None:
                expected_he = wlc_text_for_slot(i, x.get("v"), wlc_src)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref}")
            # ketiv/qere fields (a verse may carry several pairs)
            expected_q = EXPECTED_QERE.get(ref)
            if expected_q is not None:
                qere_found.append(ref)
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                for k_i, q_i in expected_q:
                    if q_i not in he or k_i in he.replace(q_i, ""):
                        notes.append(f"he does not carry qere reading at {ref}")
                note = x.get("he_note")
                if not isinstance(note, str) or "케티브" not in note:
                    notes.append(f"he_note missing at {ref}")
                elif note != QERE_NOTE_ACTUAL.format(ketiv=ket, qere=qer):
                    notes.append(f"he_note text mismatch at {ref}")
                if "he_ref" in x:
                    notes.append(f"qere verse carries he_ref at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            if "he_note" in x:
                he_note_found.append(ref)
                if expected_q is None:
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
    check(f"no verse-number difference in 1..{loaded_n}: no slot carries he_ref (he_ref 0)",
          he_ref_found == [], str(he_ref_found[:5]))
    check("WLC verse count matches slots (one he text per slot, 1:1)",
          total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check(f"omitted verses match expected subset for loaded chapters (Proverbs 1..{loaded_n}: none)",
          omitted_found == expected_omitted, f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (no exception in Proverbs)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq exception list is empty", no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("no reversed nun (U+05C6) anywhere in Proverbs", reversed_found == [], str(reversed_found[:5]))
    check("no puncta extraordinaria (U+05C4/U+05C5) anywhere in Proverbs", puncta_found == [], str(puncta_found[:5]))
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    if loaded_n <= 15:
        check(f"chapters 1..{loaded_n}: no large/small letter",
              large_letters == [] if wlc_src is not None
              else not any("\u05DF\u05DF" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
              str(large_letters))
    else:
        check("WLC x-small/x-large <seg> in 1..31: only the small nun at 16:28 (no x-large anywhere)",
              large_letters == [(16, 28, "ן")] if wlc_src is not None
              else "וְ֝נִרְגָּ֗ן" in vmap_find(data, 16, 28).get("he", ""),
              str(large_letters))
        x16_28_w = vmap_find(data, 16, 28)
        check("16:28 he keeps the small nun inside the word (inline x-small <seg> text preserved, not dropped)",
              x16_28_w.get("he") == 'אִ֣ישׁ תַּ֭הְפֻּכוֹת יְשַׁלַּ֣ח מָד֑וֹן וְ֝נִרְגָּ֗ן מַפְרִ֥יד אַלּֽוּף׃'
              and 'וְ֝נִרְגָּ֗ן' in x16_28_w.get("he", ""),
              x16_28_w.get("he", ""))
    if wlc_src is not None:
        check(f"WLC x-suspended <seg> in 1..{loaded_n}: none", suspended_wlc == [], str(suspended_wlc))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite PRO rows == 915 (whole book)", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Prov.xml (reading text, qere at the ketiv slot)",
              he_mismatch == 0, str(he_mismatch))
        check("Prov.xml WLC verses == 915 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (p[0], p[1])
            for c in range(1, loaded_n + 1)
            for v in slot_verse_numbers(c)
            for p in wlc_parts_for(c, v)
        ]
        check(f"every WLC verse 1..{loaded_n} is used exactly once ({expected_wlc_total} WLC verses over {expected_slots} slots, 1:1)",
              wlc_used == exp_used and len(set(wlc_used)) == expected_wlc_total,
              f"used {len(wlc_used)} (distinct {len(set(wlc_used))}) expected {len(exp_used)}")
        check(f"mapped WLC refs cover WLC Prov 1..{loaded_n} source exactly",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Prov 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check(f"source WLC chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source KRV chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source WLC verses 1..{loaded_n} all end with sof pasuq ({expected_wlc_total}/{expected_wlc_total})",
                  all(ends_with_sof_pasuq(t) for k, t in wlc_src.items() if k[0] <= loaded_n))
            if loaded_n <= 15:
                check(f"WLC notes 1..{loaded_n}: {EXPECTED_WLC_NOTES_TOTAL} total = {EXPECTED_WLC_KJV_NOTES} KJV markers + {EXPECTED_WLC_VARIANT_NOTES} variant + {EXPECTED_WLC_EDITORIAL_NOTES} editorial",
                      (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial)
                      == (EXPECTED_WLC_NOTES_TOTAL, EXPECTED_WLC_KJV_NOTES, EXPECTED_WLC_VARIANT_NOTES, EXPECTED_WLC_EDITORIAL_NOTES),
                      f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial}")
            else:
                check("WLC notes 1..31: 142 total = 0 KJV + 69 variant + 73 editorial (variant == ketiv/qere pairs)",
                      (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial)
                      == (EXPECTED_WLC_NOTES_TOTAL, EXPECTED_WLC_KJV_NOTES,
                          EXPECTED_WLC_VARIANT_NOTES, EXPECTED_WLC_EDITORIAL_NOTES)
                      and wlc_variant == sum(len(v) for v in expected_qere.values()),
                      f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial}")
            check(f"WLC KJV marker counts by chapter 1..{loaded_n}: none in Proverbs",
                  wlc_kjv_by_chapter[:loaded_n] == EXPECTED_WLC_KJV_BY_CHAPTER[:loaded_n], str(wlc_kjv_by_chapter[:loaded_n]))
            check(f"WLC verses split into KJV-marked parts 1..{loaded_n}: none",
                  split_wlc_verses == [], str(split_wlc_verses))
            check(f"WLC ketiv/qere in 1..{loaded_n}: {len(expected_qere)} verses / {sum(len(v) for v in expected_qere.values())} pairs",
                  (qere_wlc_verses, qere_wlc_pairs)
                  == (len(expected_qere), sum(len(v) for v in expected_qere.values())),
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")
            check("WLC whole book ketiv/qere: 63 verses / 69 pairs",
                  len([1 for k, v in wlc_src.items()]) == 915
                  and sum(len(v) for v in EXPECTED_QERE.values()) == 69,
                  str(sum(len(v) for v in EXPECTED_QERE.values())))
            check("WLC Prov.xml x-small <seg> (small nun) only at 16:28 (whole book)",
                  xsmall_whole == EXPECTED_XSMALL_WHOLE_BOOK, str(xsmall_whole))
            check("WLC Prov.xml x-samekh <seg> (paragraph marker) only at 24:22 (whole book)",
                  xsamekh_whole == EXPECTED_XSAMEKH_WHOLE_BOOK,
                  str(xsamekh_whole))
            check("WLC Prov.xml x-pe <seg> count 51 (whole book, paragraph markers — not verse text)",
                  xpe_whole == EXPECTED_XPE_WHOLE_BOOK, str(xpe_whole))

    # spot checks — batch 1 (1..15)
    x1_1 = vmap_find(data, 1, 1)
    check("1:1 is 1:1 (no he_ref) with ko 다윗의 아들 이스라엘 왕 솔로몬의 잠언이라 and HE מִ֭שְׁלֵי שְׁלֹמֹ֣ה בֶן־דָּוִ֑ד מֶ֝֗לֶךְ יִשְׂרָאֵֽל׃ (maqqef in בֶן־דָּוִ֑ד)",
          "he_ref" not in x1_1
          and x1_1.get("ko") == "다윗의 아들 이스라엘 왕 솔로몬의 잠언이라"
          and x1_1.get("he") == "מִ֭שְׁלֵי שְׁלֹמֹ֣ה בֶן־דָּוִ֑ד מֶ֝֗לֶךְ יִשְׂרָאֵֽל׃"
          and "בֶן־דָּוִ֑ד" in x1_1.get("he", ""),
          x1_1.get("he", ""))
    check("ch1 has 33 slots (KRV 33 = WLC 33)", len(data["chapters"][0]["verses"]) == 33)
    x1_9 = vmap_find(data, 1, 9)
    check("1:9 is a 1:1 paseq verse (no he_ref, PASEQ in HE, ends with sof pasuq)",
          "he_ref" not in x1_9 and PASEQ in x1_9.get("he", "") and x1_9.get("he", "").endswith(SOF_PASUQ),
          x1_9.get("he", ""))
    x1_27 = vmap_find(data, 1, 27)
    check("1:27 ketiv/qere כשאוה→כְשׁוֹאָ֨ה with the paseq kept right after the qere (כְשׁוֹאָ֨ה ׀) and he_note",
          "he_ref" not in x1_27 and x1_27.get("ketiv") == "כשאוה" and x1_27.get("qere") == "כְשׁוֹאָ֨ה"
          and "כְשׁוֹאָ֨ה ׀" in x1_27.get("he", "")
          and x1_27.get("he_note") == QERE_NOTE_ACTUAL.format(ketiv="כשאוה", qere="כְשׁוֹאָ֨ה"),
          x1_27.get("he", ""))
    x1_33 = vmap_find(data, 1, 33)
    check("1:33 (last verse of ch1) ends with sof pasuq and ko 오직 나를 듣는 자는 안연히 살며 재앙의 두려움이 없이 평안하리라",
          x1_33.get("he", "").endswith(SOF_PASUQ)
          and x1_33.get("ko") == "오직 나를 듣는 자는 안연히 살며 재앙의 두려움이 없이 평안하리라",
          x1_33.get("ko", ""))
    check("1:3 is the comma verse with three commas (지혜롭게, 의롭게, 공평하게, 정직하게)",
          vmap_find(data, 1, 3).get("ko", "").count(",") == 3
          and "지혜롭게, 의롭게, 공평하게, 정직하게" in vmap_find(data, 1, 3).get("ko", ""),
          vmap_find(data, 1, 3).get("ko", ""))
    check("ch2 has 22 slots and adjacent ketiv/qere 2:7 (וצפן→יִצְפֹּ֣ן) · 2:8 (חסידו→חֲסִידָ֣יו)",
          len(data["chapters"][1]["verses"]) == 22
          and vmap_find(data, 2, 7).get("qere") == "יִצְפֹּ֣ן"
          and vmap_find(data, 2, 8).get("qere") == "חֲסִידָ֣יו",
          f"{vmap_find(data, 2, 7).get('qere')} / {vmap_find(data, 2, 8).get('qere')}")
    x3_18 = vmap_find(data, 3, 18)
    check("ch3 has 35 slots; 3:18 keeps the maqqef עֵץ־חַיִּ֣ים and ends with sof pasuq",
          len(data["chapters"][2]["verses"]) == 35
          and x3_18.get("he", "").startswith("עֵץ־חַיִּ֣ים") and x3_18.get("he", "").endswith(SOF_PASUQ),
          x3_18.get("he", "")[:30])
    x3_28 = vmap_find(data, 3, 28)
    check("3:28 is a paseq verse with ketiv/qere לרעיך→לְרֵֽעֲךָ֨ (no he_ref)",
          "he_ref" not in x3_28 and PASEQ in x3_28.get("he", "")
          and x3_28.get("ketiv") == "לרעיך" and x3_28.get("qere") == "לְרֵֽעֲךָ֨",
          x3_28.get("he_note", ""))
    x3_34 = vmap_find(data, 3, 34)
    check("3:34 ketiv/qere ולעניים→וְ֝לַעֲנָוִ֗ים (no he_ref)",
          "he_ref" not in x3_34 and x3_34.get("ketiv") == "ולעניים"
          and x3_34.get("qere") == "וְ֝לַעֲנָוִ֗ים"
          and "וְ֝לַעֲנָוִ֗ים" in x3_34.get("he", ""),
          x3_34.get("he", "")[:60])
    x5_21 = vmap_find(data, 5, 21)
    check("ch5 has 23 slots; 5:21 is a paseq verse (1:1, no he_ref)",
          len(data["chapters"][4]["verses"]) == 23 and PASEQ in x5_21.get("he", "") and "he_ref" not in x5_21)
    check("ch6 has 35 slots · paseq 5 verses (6:3·6:9·6:10·6:14·6:22) · ketiv/qere 6:14 מדנים→מִדְיָנִ֥ים · 6:16 תועבות→תּוֹעֲבַ֥ת",
          len(data["chapters"][5]["verses"]) == 35
          and [v["v"] for v in data["chapters"][5]["verses"] if PASEQ in v["he"]] == [3, 9, 10, 14, 22]
          and vmap_find(data, 6, 14).get("qere") == "מִדְיָנִ֥ים"
          and vmap_find(data, 6, 16).get("qere") == "תּוֹעֲבַ֥ת",
          str([v["v"] for v in data["chapters"][5]["verses"] if PASEQ in v["he"]]))
    check("ch7 has 27 slots · ketiv/qere 0 · paseq 7:12 only · commas 7:5·7:6·7:7·7:9·7:12",
          len(data["chapters"][6]["verses"]) == 27
          and [v["v"] for v in data["chapters"][6]["verses"] if PASEQ in v["he"]] == [12]
          and [v["v"] for v in data["chapters"][6]["verses"] if "," in v["ko"]] == [5, 6, 7, 9, 12],
          str([v["v"] for v in data["chapters"][6]["verses"] if "," in v["ko"]]))
    check("ch8 has 36 slots · paseq 5 verses (8:13·8:21·8:29·8:30·8:34) · ketiv/qere 8:17 אהביה→אֹהֲבַ֣י · 8:35 מצאי→מָצָ֣א",
          len(data["chapters"][7]["verses"]) == 36
          and [v["v"] for v in data["chapters"][7]["verses"] if PASEQ in v["he"]] == [13, 21, 29, 30, 34]
          and vmap_find(data, 8, 17).get("qere") == "אֹהֲבַ֣י"
          and vmap_find(data, 8, 35).get("qere") == "מָצָ֣א",
          str([v["v"] for v in data["chapters"][7]["verses"] if PASEQ in v["he"]]))
    check("ch9 has 18 slots · 9:7 paseq only · ketiv/qere 0",
          len(data["chapters"][8]["verses"]) == 18
          and [v["v"] for v in data["chapters"][8]["verses"] if PASEQ in v["he"]] == [7])
    check("ch10 has 32 slots · 10:26 paseq only · ketiv/qere 0",
          len(data["chapters"][9]["verses"]) == 32
          and [v["v"] for v in data["chapters"][9]["verses"] if PASEQ in v["he"]] == [26])
    check("ch11 has 31 slots · ketiv/qere 11:3 ושדם→יְשָׁדֵּֽם",
          len(data["chapters"][10]["verses"]) == 31 and vmap_find(data, 11, 3).get("qere") == "יְשָׁדֵּֽם")
    check("ch12 has 28 slots · ketiv/qere 12:14 ישוב→יָשִׁ֥יב",
          len(data["chapters"][11]["verses"]) == 28 and vmap_find(data, 12, 14).get("qere") == "יָשִׁ֥יב")
    x13_20 = vmap_find(data, 13, 20)
    check("ch13 has 25 slots · 13:20 carries TWO ketiv/qere pairs: הלוך→הוֹלֵ֣ךְ · וחכם→יֶחְכָּ֑ם (ketiv 'הלוך וחכם', qere 'הוֹלֵ֣ךְ יֶחְכָּ֑ם')",
          len(data["chapters"][12]["verses"]) == 25
          and x13_20.get("ketiv") == "הלוך וחכם"
          and x13_20.get("qere") == "הוֹלֵ֣ךְ יֶחְכָּ֑ם"
          and "הוֹלֵ֣ךְ אֶת־חֲכָמִ֣ים יֶחְכָּ֑ם" in x13_20.get("he", ""),
          x13_20.get("he", "")[:60])
    check("ch14 has 35 slots · ketiv/qere 14:21 עניים→עֲנָוִ֣ים · paseq 0",
          len(data["chapters"][13]["verses"]) == 35
          and vmap_find(data, 14, 21).get("qere") == "עֲנָוִ֣ים"
          and not any(PASEQ in v["he"] for v in data["chapters"][13]["verses"]))
    x15_14 = vmap_find(data, 15, 14)
    x15_33 = vmap_find(data, 15, 33)
    check("ch15 has 33 slots · ketiv/qere 15:14 ופני→וּפִ֥י · 15:25 paseq only (15:25) · 15:33 last verse of the batch ends with sof pasuq",
          len(data["chapters"][14]["verses"]) == 33
          and x15_14.get("ketiv") == "ופני" and x15_14.get("qere") == "וּפִ֥י"
          and [v["v"] for v in data["chapters"][14]["verses"] if PASEQ in v["he"]] == [25]
          and x15_33.get("he", "").endswith(SOF_PASUQ)
          and x15_33.get("ko", "").endswith("겸손은 존귀의 앞잡이니라"),
          x15_33.get("ko", ""))

    # spot checks — batch 2 (16..31)
    if loaded_n > 15:
        x16_1 = vmap_find(data, 16, 1)
        check("ch16 has 33 slots; 16:1 is 1:1 (no he_ref) ko 마음의 경영은 사람에게 있어도 말의 응답은 여호와께로서 나느니라",
              len(data["chapters"][15]["verses"]) == 33 and "he_ref" not in x16_1
              and x16_1.get("ko") == '마음의 경영은 사람에게 있어도 말의 응답은 여호와께로서 나느니라'
              and x16_1.get("he") == 'לְאָדָ֥ם מַֽעַרְכֵי־לֵ֑ב וּ֝מֵיְהוָ֗ה מַעֲנֵ֥ה לָשֽׁוֹן׃',
              x16_1.get("he", ""))
        x16_28 = vmap_find(data, 16, 28)
        check("16:28 keeps the small nun (x-small <seg>) inline inside the word — full he without he_ref, ko 패려한 자는 다툼을 일으키고 말장이는 친한 벗을 이간하느니라",
              "he_ref" not in x16_28
              and x16_28.get("he") == 'אִ֣ישׁ תַּ֭הְפֻּכוֹת יְשַׁלַּ֣ח מָד֑וֹן וְ֝נִרְגָּ֗ן מַפְרִ֥יד אַלּֽוּף׃'
              and 'וְ֝נִרְגָּ֗ן' in x16_28.get("he", "")
              and x16_28.get("ko") == '패려한 자는 다툼을 일으키고 말장이는 친한 벗을 이간하느니라',
              x16_28.get("he", ""))
        check("ch17 has 28 slots · 17:3 comma verse (1 comma: 은을,) · ketiv/qere 17:13 תמיש→תָמ֥וּשׁ · 17:27 וקר→יְקַר",
              len(data["chapters"][16]["verses"]) == 28
              and vmap_find(data, 17, 3).get("ko") == '도가니는 은을, 풀무는 금을 연단하거니와 여호와는 마음을 연단하시느니라'
              and vmap_find(data, 17, 3).get("ko", "").count(",") == 1
              and vmap_find(data, 17, 13).get("qere") == 'תָמ֥וּשׁ'
              and vmap_find(data, 17, 27).get("qere") == 'יְקַר',
              f"{vmap_find(data, 17, 13).get('qere')} / {vmap_find(data, 17, 27).get('qere')}")
        x21_29 = vmap_find(data, 21, 29)
        check("ch21 has 31 slots · 21:29 carries TWO ketiv/qere pairs: יכין→יָבִ֬ין · דרכיו→דַּרְכּֽוֹ (ketiv 'יכין דרכיו') with the paseq right before the qere · 21:30 two commas",
              len(data["chapters"][20]["verses"]) == 31
              and x21_29.get("ketiv") == 'יכין דרכיו'
              and x21_29.get("qere") == 'יָבִ֬ין דַּרְכּֽוֹ'
              and PASEQ in x21_29.get("he", "") and x21_29.get("qere", "") in x21_29.get("he", "")
              and vmap_find(data, 21, 30).get("ko", "").count(",") == 2,
              x21_29.get("he", ""))
        x23_5 = vmap_find(data, 23, 5)
        x23_24 = vmap_find(data, 23, 24)
        check("ch23 has 35 slots · 23:5 TWO pairs התעוף→הֲתָ֤עִיף · ועיף→יָע֥וּף · 23:24 FOUR pairs גול→גִּ֣יל · יגול→יָ֭גִיל · יולד→וְיוֹלֵ֥ד · וישמח→יִשְׂמַח",
              len(data["chapters"][22]["verses"]) == 35
              and x23_5.get("ketiv") == 'התעוף ועיף' and x23_5.get("qere") == 'הֲתָ֤עִיף יָע֥וּף'
              and all(w in x23_5.get("he", "") for w in x23_5.get("qere", "").split())
              and x23_24.get("ketiv") == 'גול יגול יולד וישמח'
              and x23_24.get("qere") == 'גִּ֣יל יָ֭גִיל וְיוֹלֵ֥ד יִשְׂמַח'
              and all(w in x23_24.get("he", "") for w in x23_24.get("qere", "").split()),
              x23_24.get("he", ""))
        x24_22 = vmap_find(data, 24, 22)
        check("ch24 has 34 slots · 24:22 excludes the x-samekh paragraph marker (no ס in he — ends ... מִ֣י יוֹדֵֽעַ׃) · 24:33 two commas",
              len(data["chapters"][23]["verses"]) == 34
              and x24_22.get("he") == 'כִּֽי־פִ֭תְאֹם יָק֣וּם אֵידָ֑ם וּפִ֥יד שְׁ֝נֵיהֶ֗ם מִ֣י יוֹדֵֽעַ׃'
              and not x24_22.get("he", "").endswith("ס")
              and "ס" not in x24_22.get("he", "")
              and vmap_find(data, 24, 33).get("ko", "").count(",") == 2,
              x24_22.get("he", ""))
        x30_4 = vmap_find(data, 30, 4)
        x30_15 = vmap_find(data, 30, 15)
        ch30_ps = [v["v"] for v in data["chapters"][29]["verses"] if PASEQ in v["he"]]
        check("ch30 has 33 slots · 30:4 five commas · 30:15 two paseq marks (ch30: 9 paseq verses / 12 marks) · 30:18 וארבע→וְ֝אַרְבָּעָ֗ה",
              len(data["chapters"][29]["verses"]) == 33
              and x30_4.get("ko", "").count(",") == 5
              and x30_15.get("he", "").count(PASEQ) == 2
              and ch30_ps == [1, 4, 8, 9, 14, 15, 17, 19, 20]
              and sum(v["he"].count(PASEQ) for v in data["chapters"][29]["verses"]) == 12
              and vmap_find(data, 30, 18).get("qere") == 'וְ֝אַרְבָּעָ֗ה',
              str(ch30_ps))
        x31_31 = vmap_find(data, 31, 31)
        check("ch31 has 31 slots · 31:4 או→אֵ֣י · 31:6 one comma (줄찌어다) · 31:16 נטע→נָ֣טְעָה · 31:18 בליל→בַלַּ֣יְלָה (no dagesh in ב) · 31:31 last verse of the book ends with sof pasuq",
              len(data["chapters"][30]["verses"]) == 31
              and vmap_find(data, 31, 4).get("qere") == 'אֵ֣י'
              and vmap_find(data, 31, 6).get("ko", "").count(",") == 1
              and "줄찌어다" in vmap_find(data, 31, 6).get("ko", "")
              and vmap_find(data, 31, 16).get("qere") == 'נָ֣טְעָה'
              and vmap_find(data, 31, 18).get("qere") == 'בַלַּ֣יְלָה'
              and 'בַלַּ֣יְלָה' in vmap_find(data, 31, 18).get("he", "")
              and x31_31.get("he") == 'תְּנוּ־לָ֭הּ מִפְּרִ֣י יָדֶ֑יהָ וִֽיהַלְל֖וּהָ בַשְּׁעָרִ֣ים מַעֲשֶֽׂיהָ׃' and x31_31.get("he", "").endswith(SOF_PASUQ)
              and x31_31.get("ko") == '그 손의 열매가 그에게로 돌아갈 것이요 그 행한 일을 인하여 성문에서 칭찬을 받으리라',
              x31_31.get("ko", ""))

    # ketiv/qere summary
    check(f"ketiv/qere verses in loaded data: {len(expected_qere)} = EXPECTED_QERE (1..15: 18 · 16..31: 45 · whole book 63)",
          sorted(qere_found) == sorted(expected_qere), str(sorted(qere_found)))
    exp_pairs = sum(len(v) for v in expected_qere.values())
    check(f"ketiv/qere pairs: {exp_pairs} (13:20 · 21:29 · 23:5 two pairs each · 23:24 four) · no ketiv-only / qere-only verse",
          exp_pairs == 69
          and EXPECTED_KETIV_ONLY == {} and EXPECTED_QERE_ONLY == {},
          str(exp_pairs))
    check(f"he_note count {len(expected_qere)} = the ketiv/qere verses only (no other he_note; no he_ref)",
          sorted(he_note_found) == sorted(expected_qere), str(sorted(he_note_found)))

    # punctuation in Korean text
    allv = [(c["chapter"], v["v"], v["ko"]) for c in data["chapters"] for v in c["verses"]]
    ko_paren = [f"{c}:{v}" for c, v, t in allv if t is not None and ("(" in t or ")" in t)]
    ko_comma = [(c, v) for c, v, t in allv if t is not None and "," in t]
    ko_period = [f"{c}:{v}" for c, v, t in allv if t is not None and "." in t]
    ko_bracket = [f"{c}:{v}" for c, v, t in allv if t is not None and ("[" in t or "]" in t)]
    ko_ellipsis = [f"{c}:{v}" for c, v, t in allv if t is not None and ("…" in t or "..." in t)]
    ko_quote = [f"{c}:{v}" for c, v, t in allv if t is not None and any(ch in t for ch in "「」『』“”‘’")]
    selah_ko = [f"{c}:{v}" for c, v, t in allv if t is not None and "셀라" in t]
    check("Korean parentheses: 0 verses (no 셀라)", ko_paren == [] and selah_ko == [], str(ko_paren[:5]))
    check(f"Korean commas: {len(EXPECTED_COMMA_VERSES)} verses = {EXPECTED_COMMA_VERSES}",
          sorted(ko_comma) == sorted(EXPECTED_COMMA_VERSES), str(ko_comma))
    check(f"Korean comma marks total {EXPECTED_COMMA_TOTAL}", sum(t.count(",") for _c, _v, t in allv) == EXPECTED_COMMA_TOTAL,
          str(sum(t.count(",") for _c, _v, t in allv)))
    check("Korean period: 0 verses", ko_period == [], str(ko_period[:5]))
    check("Korean square bracket: 0 verses", ko_bracket == [], str(ko_bracket[:5]))
    check("Korean ellipsis: 0 verses", ko_ellipsis == [], str(ko_ellipsis[:5]))
    check("Korean 낫표/quote: 0 verses", ko_quote == [], str(ko_quote[:5]))

    # per-chapter paseq / maqqef counts
    paseq_by_ch = [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]]
    maqqef_by_ch = [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]]
    check(f"paseq verses by chapter 1..{loaded_n} match pinned counts",
          paseq_by_ch == EXPECTED_PASEQ_BY_CHAPTER[:loaded_n], str(paseq_by_ch))
    check(f"maqqef slots by chapter 1..{loaded_n} match pinned counts",
          maqqef_by_ch == EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n], str(maqqef_by_ch))

    # chapter-level summary checks
    if loaded_n <= 15:
        check("chapters 1..15 slot counts = KRV counts = WLC counts (33, 22, 35, 27, 23, 35, 27, 36, 18, 32, 31, 28, 25, 35, 33 = 440)",
              [c["verse_count"] for c in data["chapters"][:15]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:15]
              and [c["ko_count"] for c in data["chapters"][:15]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:15]
              and [c["he_count"] for c in data["chapters"][:15]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:15]
              and sum(c["verse_count"] for c in data["chapters"][:15]) == 440
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:15]),
              str([c["verse_count"] for c in data["chapters"][:15]]))
        check("batch 1 (chapters 1..15): 440 slots, 440 KRV, 440 WLC verses, no he_ref, 18 he_note (ketiv/qere), total_chapters 31",
              total_slots == 440 and total_ko == 440 and total_he == 440
              and sum(1 for c in data["chapters"] for x in c["verses"] if "he_ref" in x) == 0
              and sum(1 for c in data["chapters"] for x in c["verses"] if "he_note" in x) == 18
              and data["book"]["total_chapters"] == 31
              and data["counts"]["ko_omitted"] == [] and data["counts"]["verse_slots"] == 440,
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, is_partial={data['book']['is_partial']}")
    else:
        check("chapters 1..31 slot counts = KRV counts = WLC counts (1..15: 33, 22, 35, 27, 23, 35, 27, 36, 18, 32, 31, 28, 25, 35, 33 · 16..31: 33, 28, 24, 29, 30, 31, 29, 35, 34, 28, 28, 27, 28, 27, 33, 31 = 915)",
              [c["verse_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS
              and [c["ko_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS
              and [c["he_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS
              and sum(c["verse_count"] for c in data["chapters"]) == 915
              and sum(c["verse_count"] for c in data["chapters"][:15]) == 440
              and sum(c["verse_count"] for c in data["chapters"][15:]) == 475
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"]),
              str([c["verse_count"] for c in data["chapters"]]))
        check("Proverbs complete (chapters 1..31): 915 slots, 915 KRV, 915 WLC verses, no he_ref, 63 he_note (ketiv/qere), total_chapters 31, is_partial false",
              loaded_n == 31 and total_slots == 915 and total_ko == 915 and total_he == 915
              and sum(1 for c in data["chapters"] for x in c["verses"] if "he_ref" in x) == 0
              and sum(1 for c in data["chapters"] for x in c["verses"] if "he_note" in x) == 63
              and data["book"]["total_chapters"] == 31 and data["book"]["is_partial"] is False
              and data["counts"] == {"chapters": 31, "verse_slots": 915, "ko_verses": 915, "he_verses": 915, "ko_omitted": []},
              f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, is_partial={data['book']['is_partial']}")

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
