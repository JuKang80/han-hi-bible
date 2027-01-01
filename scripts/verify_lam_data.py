#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Lamentations sequential data (data/books/lam.json).

Lamentations (예레미야애가) is a 5-chapter Old Testament book added in one
complete batch (chapters 1..5, 154 verse slots — 개역한글 154 · WLC 154,
is_partial false, total_chapters 5).

Checks (exit non-zero on any failure):
  1. index.json LAM entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 5, is_partial false) + lam.json
     structure, chapters 1..5, contiguous verse numbers; GEN .. JER (first
     twenty-four OT books) unchanged, LAM twenty-fifth (index 24, after JER,
     before the New Testament); the 27 NT entries (MAT .. REV) present, in
     order and untouched; index has 52 book entries (25 OT + 27 NT).
  2. No "undefined"/"null"/"empty-string leaks"; no ko_omitted and no
     he_omitted verse anywhere in Lamentations (both sources cover every
     slot: 개역한글 154 rows, WLC 154 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks. Every slot ends with sof pasuq (U+05C3) — WLC 4.20 Lam.xml: all
     154 WLC verses end with sof pasuq (no exception).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 154 Lamentations rows (no ko omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Lam.xml (openscriptures/morphhb, when --wlc is given).
     Versification is 1:1 in all 5 chapters (154/154).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (154 WLC verses / 154 KRV rows · 154 slots,
     5 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: comma in 5 verses
     (6 commas: 2:15·3:38·4:15 has two·5:2·5:11). Lamentations 1..5 has no
     parentheses, square brackets, periods, 낫표, ellipsis or 셀라.
  9. Ketiv/qere (slot = 개역한글 chapter:verse = WLC verse):
     - 20 verses carry 22 ketiv/qere pairs: 1:6 (two ketiv words מן · בת
       joined by a ketiv maqqef <seg subType="x-ketiv"> → qere מִבַּת) ·
       1:11 · 1:18 · 2:2 · 2:14 · 2:19 · 3:10 · 3:20 · 3:32 · 3:39 ·
       4:3 (two pairs: תנין→תַּנִּים֙ · כי ענים→כַּיְעֵנִ֖ים) · 4:12 ·
       4:16 · 4:17 · 4:21 · 5:1 · 5:3 · 5:5 · 5:7 (two pairs:
       אינם→וְאֵינָ֔ם · אנחנו→וַאֲנַ֖חְנוּ) · 5:21.
       `he` carries the qere reading and the verse keeps ketiv, qere and
       he_note fields. Morpheme dividers ("/") are removed from ketiv/qere;
       the ketiv maqqef <seg subType="x-ketiv"> is not mixed into the qere.
     - No qere-only verse and no ketiv-only verse anywhere in Lamentations.
 10. Versification: 1:1 with WLC in all 5 chapters — no he_ref and no
     verse-ref he_note anywhere (WLC Lam.xml has 0 KJV cross-reference notes).
 11. Special marks (WLC 4.20 Lam.xml 1..5):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5)
       anywhere in Lamentations;
     - no large/small/suspended letters anywhere in Lamentations;
     - paseq / maqqef presence by slot chapter (1..5, from the data):
       paseq 3, 6, 0, 0, 1 = 10 slots (11 marks — 1:16 has two) ·
       maqqef 20, 20, 25, 16, 5 = 86 slots (164 marks);
     - no-sof-pasuq exceptions: none (154/154 slots end with sof pasuq);
     - x-pe 5 and x-samekh 84 are paragraph markers (not verse text, skipped);
       one <seg subType="x-ketiv"> maqqef (1:6) belongs to the ketiv.
     - WLC <note> 47 = 22 variant + 25 editorial (Q 8 · p 6 · n 5 · y 1 ·
       P 1 · q 1 · v 1 · a 1 · c 1) + 0 KJV.

Usage:
  python3 scripts/verify_lam_data.py \\
      --data data/books/lam.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Lam.xml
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
EXPECTED_WLC_LAM_SHA256 = "be68fc6a913313367280c2596e28733ee8cf877c12a65227237733b40d0248c4"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 154
EXPECTED_KRV_VERSES = 154
TOTAL_CHAPTERS = 5
BATCH_CHAPTERS = 5
BATCH_BOUNDARIES = (5,)
# WLC Lam.xml chapter verse counts (WLC numbering, 154 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [22, 22, 66, 22, 22]
# KRV 1961 chapter verse counts (pinned sqlite, 154 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [22, 22, 66, 22, 22]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [22, 22, 66, 22, 22]

# Slots that do NOT end with sof pasuq: none (154/154 end with sof pasuq).
EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Versification: 1:1 in all 5 chapters — no he_ref anywhere.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {}
EXPECTED_WLC_NOTES_TOTAL = 47
EXPECTED_WLC_KJV_NOTES = 0
EXPECTED_WLC_VARIANT_NOTES = 22
EXPECTED_WLC_EDITORIAL_NOTES = 25
EXPECTED_WLC_EXEGESIS_NOTES = 0

# Ketiv/qere in Lamentations 1..5 (slot = 개역한글 chapter:verse = WLC verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 20 verses / 22 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 6): [("מן בת", "מִבַּת")],
    (1, 11): [("מחמודיהם", "מַחֲמַדֵּיהֶ֛ם")],
    (1, 18): [("עמים", "הָֽעַמִּ֗ים")],
    (2, 2): [("לא", "וְלֹ֣א")],
    (2, 14): [("שביתך", "שְׁבוּתֵ֑ךְ")],
    (2, 19): [("בליל", "בַלַּ֗יְלָה")],
    (3, 10): [("אריה", "אֲרִ֖י")],
    (3, 20): [("ותשיח", "וְתָשׁ֥וֹחַ")],
    (3, 32): [("חסדו", "חֲסָדָֽיו")],
    (3, 39): [("חטאו", "חֲטָאָֽיו")],
    (4, 3): [("תנין", "תַּנִּים֙"), ("כי ענים", "כַּיְעֵנִ֖ים")],
    (4, 12): [("וכל", "כֹּ֖ל")],
    (4, 16): [("זקנים", "וּזְקֵנִ֖ים")],
    (4, 17): [("עודינה", "עוֹדֵ֨ינוּ֙")],
    (4, 21): [("יושבתי", "יוֹשֶׁ֖בֶת")],
    (5, 1): [("הביט", "הַבִּ֖יטָה")],
    (5, 3): [("אין", "וְאֵ֣ין")],
    (5, 5): [("לא", "וְלֹ֥א")],
    (5, 7): [("אינם", "וְאֵינָ֔ם"), ("אנחנו", "וַאֲנַ֖חְנוּ")],
    (5, 21): [("ונשוב", "וְֽנָשׁ֔וּבָה")],
}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (2, 15), (3, 38), (4, 15), (5, 2), (5, 11),
]
EXPECTED_COMMA_MARKS = 6
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter slot counts carrying paseq / maqqef (slot chapters 1..5, data).
EXPECTED_PASEQ_BY_CHAPTER = [3, 6, 0, 0, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [20, 20, 25, 16, 5]
EXPECTED_PASEQ_MARKS = 11
EXPECTED_MAQQEF_MARKS = 164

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
]

EXPECTED_LAM_ENTRY = {"code": "LAM", "slug": "lam", "name": "예레미야애가", "name_en": "Lamentations", "testament": "OT", "chapters": 5, "total_chapters": 5, "is_partial": False, "verse_slots": 154, "ko_verses": 154, "he_verses": 154, "path": "data/books/lam.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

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


def vmap_find(data: dict, ch_num: int, v_num: int) -> dict:
    for c in data.get("chapters", []):
        if c.get("chapter") == ch_num:
            for x in c.get("verses", []):
                if x.get("v") == v_num:
                    return x
    return {}


def parse_wlc_verse(v_el):
    """Reading text (+ ketiv/qere pairs, ketiv-only, KJV-marked parts).

    Same rules as build_lam_data.py: qere at the ketiv slot, "/" dropped,
    a <seg subType="x-ketiv"> layout mark (the maqqef between ketiv words of
    1:6) skipped, notes not verse text; a KJV marker after text would start a
    new part (none in Lamentations — 0 KJV notes).
    """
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


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/lam.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Lam.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Lamentations
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Lamentations
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    lam_entries = [b for b in entries if b.get("code") == "LAM" or b.get("slug") == "lam"]
    check("index has exactly one LAM entry", len(lam_entries) == 1, str(len(lam_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("JER is the twenty-fourth entry (before LAM) and unchanged",
          len(entries) > 23 and entries[23] == EXPECTED_OT_ENTRIES[23],
          str(entries[23]) if len(entries) > 23 else None)
    check("LAM is the twenty-fifth entry (after JER, before NT)",
          len(entries) > 24 and entries[24] == EXPECTED_LAM_ENTRY,
          str(entries[24]) if len(entries) > 24 else None)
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
    if lam_entries:
        entry = lam_entries[0]
        check("index LAM path", entry.get("path") == "data/books/lam.json")
        check("index LAM slug", entry.get("slug") == "lam")
        check("index LAM name", entry.get("name") == "예레미야애가")
        check("index LAM name_en", entry.get("name_en") == "Lamentations")
        check("index LAM testament OT", entry.get("testament") == "OT")
        check("index LAM chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index LAM total_chapters == 5", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index LAM is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index LAM editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index LAM he_is_translation = false", entry.get("he_is_translation") is False)
        check("index LAM verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index LAM ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index LAM he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index LAM entry equals expected (complete 5 chapters, 154 slots, 154 he slots)", entry == EXPECTED_LAM_ENTRY, str(entry))

    check("book code LAM", data["book"]["code"] == "LAM")
    check("book slug lam", data["book"]["slug"] == "lam")
    check("book name 예레미야애가", data["book"]["name"] == "예레미야애가")
    check("book name_en Lamentations", data["book"].get("name_en") == "Lamentations")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 5", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (5 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (5/5 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")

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
    he_ref_found: list[tuple[int, int]] = []
    wlc_used: list[tuple[int, int]] = []
    no_sof_expected_found: list[tuple[int, int]] = []
    reversed_found: list[tuple[int, int]] = []
    puncta_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='LAM'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    split_wlc_verses: list[tuple[int, int]] = []
    large_letters: list[tuple[int, int, str]] = []
    small_letters: list[tuple[int, int, str]] = []
    suspended_wlc: list[tuple[int, int]] = []
    ketiv_maqqef_segs: list[tuple[int, int]] = []
    pe_count = 0
    samekh_count = 0
    wlc_notes_total = 0
    wlc_kjv = 0
    wlc_variant = 0
    wlc_editorial = 0
    wlc_exegesis = 0
    kjv_seen: dict[tuple[int, int], str] = {}
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Lam.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_LAM_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Lam"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                if len(parts) > 1:
                    split_wlc_verses.append((cn, vn))
                if pairs:
                    qere_wlc_verses += 1
                    qere_wlc_pairs += len(pairs)
                if cn <= loaded_n:
                    for el in v_el.iter():
                        if el.tag.endswith("seg"):
                            st = el.attrib.get("type")
                            if el.attrib.get("subType") == "x-ketiv":
                                ketiv_maqqef_segs.append((cn, vn))
                            if st in ("x-large", "x-small"):
                                (large_letters if st == "x-large" else small_letters).append((cn, vn, el.text or ""))
                            if st == "x-suspended":
                                suspended_wlc.append((cn, vn))
                            if st == "x-pe":
                                pe_count += 1
                            if st == "x-samekh":
                                samekh_count += 1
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
        if i <= BATCH_CHAPTERS and he_count != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} Hebrew slots")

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
                if MAQQEF in he:
                    maqqef_verses += 1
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
            # versification: 1:1 in all 5 chapters — no he_ref anywhere
            wlc_used.append((i, x.get("v")))
            if "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                if wlc_src.get(ref) != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref}")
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
            elif "he_note" in x:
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
    check("total verse slots matches pinned 개역한글 slot counts (154 at 1..5)", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts (154 at 1..5)", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    check("verse-number difference verses (he_ref + he_note): none — Lamentations is 1:1 with WLC in all 5 chapters",
          he_ref_found == [] and EXPECTED_HE_REF == {},
          f"{he_ref_found[:5]} ({len(he_ref_found)})")
    check("no verse carries he_ref (1:1 with WLC in all 5 chapters)",
          not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]))
    check("WLC verse count matches slots (154 he texts over 154 WLC verses, 1:1)",
          total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Lamentations: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Lamentations", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (154, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every slot ends with sof pasuq (154/154, no exception)", sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq exception list is empty and none found", no_sof_expected_found == expected_no_sof == [],
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("no reversed nun (U+05C6) anywhere in Lamentations 1..5", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Lamentations)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] and small_letters == [] if wlc_src is not None
          else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters) + " / " + str(small_letters))
    if wlc_src is not None:
        check("WLC x-suspended <seg> (suspended letter inside a word): none in Lamentations",
              suspended_wlc == [], str(suspended_wlc))
        check("WLC x-ketiv maqqef <seg>: 1:6 only (belongs to the ketiv words, not the qere reading)",
              ketiv_maqqef_segs == [(1, 6)], str(ketiv_maqqef_segs))
        check("WLC x-pe 5 and x-samekh 84 paragraph markers skipped (not verse text)",
              (pe_count, samekh_count) == (5, 84), f"{pe_count} / {samekh_count}")
        check("WLC reading text has no x-pe/x-samekh letters mixed in (no lone ס/פ word)",
              not any(tok in ("ס", "פ") for t in wlc_src.values() for tok in t.split(" ")))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite LAM rows == 154", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Lam.xml (reading text, qere at the ketiv slot)", he_mismatch == 0, str(he_mismatch))
        check("Lam.xml WLC verses == 154 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (c, v)
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
        ]
        check("every WLC verse 1..5 is used once (154 slots = 154 WLC verses, 1:1)",
              wlc_used == exp_used and len(wlc_used) == expected_slots,
              f"used {len(wlc_used)} expected {len(exp_used)}")
        check("mapped WLC refs cover WLC Lam 1..5 source exactly",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        check("no WLC verse has a mid-verse KJV marker split (0 KJV notes in Lamentations)",
              split_wlc_verses == [], str(split_wlc_verses))
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check("source Lamentations 1..5: KRV 154 rows and WLC 154 verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check("source WLC chapter counts 1..5 match pinned counts (22, 22, 66, 22, 22)",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check("source KRV chapter counts 1..5 match pinned counts (22, 22, 66, 22, 22)",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check("source WLC verses 1..5 all end with sof pasuq (154/154)",
                  all(ends_with_sof_pasuq(t) for k, t in wlc_src.items() if k[0] <= loaded_n))
            check("WLC notes 1..5: 47 total = 0 KJV markers + 22 variant + 25 editorial (0 exegesis)",
                  (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial, wlc_exegesis)
                  == (EXPECTED_WLC_NOTES_TOTAL, EXPECTED_WLC_KJV_NOTES, EXPECTED_WLC_VARIANT_NOTES,
                      EXPECTED_WLC_EDITORIAL_NOTES, EXPECTED_WLC_EXEGESIS_NOTES),
                  f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial} (exegesis {wlc_exegesis})")
            check("WLC KJV note map: none in Lamentations",
                  kjv_seen == EXPECTED_KJV_NOTES and EXPECTED_KJV_NOTES == {},
                  str(sorted(kjv_seen.items())[:5]))
            check("WLC ketiv/qere in 1..5: 20 verses / 22 pairs",
                  (qere_wlc_verses, qere_wlc_pairs) == (20, 22),
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_lam = json.dumps(data, ensure_ascii=False)
    check("lam.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_lam and '"badge":"번역본"' not in raw_lam)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_LAM_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("lam.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 6), (1, 11), (1, 15), (1, 16), (1, 18), (2, 2), (2, 14),
        (2, 15), (2, 19), (3, 1), (3, 38), (3, 66), (4, 3), (4, 15), (4, 17),
        (4, 21), (5, 1), (5, 7), (5, 21), (5, 22),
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
        if isinstance(x.get("ko"), str) and ("「" in x["ko"] or "」" in x["ko"])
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
    check("bracketed verses in loaded Lamentations chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Lamentations chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (5 verses: 2:15·3:38·4:15·5:2·5:11)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("comma count total == 6 (4:15 has two)", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("ellipsis verses in loaded Lamentations chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Lamentations chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Lamentations chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 verses in loaded Lamentations chapters (1961): none, matches expected", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (슬프다 이 성이여 … 조공 드리는 자가 되었도다)",
          vmap.get((1, 1), {}).get("ko") == '슬프다 이 성이여 본래는 거민이 많더니 이제는 어찌 그리 적막히 앉았는고 본래는 열국 중에 크던 자가 이제는 과부 같고 본래는 열방 중에 공주 되었던 자가 이제는 조공 드리는 자가 되었도다',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (אֵיכָ֣ה ׀ יָשְׁבָ֣ה … לָמַֽס׃ — paseq kept)",
          vmap.get((1, 1), {}).get("he") == 'אֵיכָ֣ה ׀ יָשְׁבָ֣ה בָדָ֗ד הָעִיר֙ רַבָּ֣תִי עָ֔ם הָיְתָ֖ה כְּאַלְמָנָ֑ה רַּבָּ֣תִי בַגּוֹיִ֗ם שָׂרָ֨תִי֙ בַּמְּדִינ֔וֹת הָיְתָ֖ה לָמַֽס׃'
          and PASEQ in vmap.get((1, 1), {}).get("he", ""),
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 22 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 22 and data["chapters"][0]["ko_count"] == 22
          and data["chapters"][0]["he_count"] == 22
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses")}))
    x16 = vmap.get((1, 6), {})
    check("1:6 ketiv/qere: two ketiv words מן · בת (joined with a space; ketiv maqqef seg skipped) → qere מִבַּת, he carries qere not ketiv, no maqqef in he",
          x16.get("ketiv") == "מן בת" and x16.get("qere") == "מִבַּת"
          and "מִבַּת" in x16.get("he", "") and "מן" not in x16.get("he", "")
          and MAQQEF not in x16.get("he", "").split("מִבַּת")[0]
          and "케티브" in x16.get("he_note", "") and "he_ref" not in x16
          and x16.get("he") == 'וַיֵּצֵ֥א מִבַּת־צִיּ֖וֹן כָּל־הֲדָרָ֑הּ הָי֣וּ שָׂרֶ֗יהָ כְּאַיָּלִים֙ לֹא־מָצְא֣וּ מִרְעֶ֔ה וַיֵּלְכ֥וּ בְלֹא־כֹ֖חַ לִפְנֵ֥י רוֹדֵֽף׃',
          str(x16)[:300])
    x43 = vmap.get((4, 3), {})
    check("4:3 ketiv/qere: two pairs (תנין→תַּנִּים֙ · כי ענים→כַּיְעֵנִ֖ים), he carries both qere readings",
          x43.get("ketiv") == "תנין כי ענים" and x43.get("qere") == "תַּנִּים֙ כַּיְעֵנִ֖ים"
          and "תַּנִּים֙" in x43.get("he", "") and "כַּיְעֵנִ֖ים" in x43.get("he", "")
          and "תנין" not in x43.get("he", "") and "ענים" not in x43.get("he", "")
          and "케티브" in x43.get("he_note", ""),
          str(x43)[:300])
    x57 = vmap.get((5, 7), {})
    check("5:7 ketiv/qere: two pairs (אינם→וְאֵינָ֔ם · אנחנו→וַאֲנַ֖חְנוּ), he carries both qere readings",
          x57.get("ketiv") == "אינם אנחנו" and x57.get("qere") == "וְאֵינָ֔ם וַאֲנַ֖חְנוּ"
          and "וְאֵינָ֔ם" in x57.get("he", "") and "וַאֲנַ֖חְנוּ" in x57.get("he", "")
          and "אינם" not in x57.get("he", "") and "אנחנו" not in x57.get("he", "")
          and "케티브" in x57.get("he_note", ""),
          str(x57)[:300])
    for ref, ket, qer in [((1, 11), "מחמודיהם", "מַחֲמַדֵּיהֶ֛ם"), ((2, 19), "בליל", "בַלַּ֗יְלָה"),
                          ((3, 10), "אריה", "אֲרִ֖י"), ((4, 17), "עודינה", "עוֹדֵ֨ינוּ֙"),
                          ((5, 1), "הביט", "הַבִּ֖יטָה"), ((5, 21), "ונשוב", "וְֽנָשׁ֔וּבָה")]:
        xq = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket} → qere {qer}, he carries qere",
              xq.get("ketiv") == ket and xq.get("qere") == qer and qer in xq.get("he", "")
              and "케티브" in xq.get("he_note", ""), str(xq)[:240])
    x216 = vmap.get((1, 16), {})
    check("1:16 carries two paseq marks (paseq 11 marks over 10 verses — 1:16 has two)",
          x216.get("he", "").count(PASEQ) == 2, str(x216.get("he", "").count(PASEQ)))
    check("2:15 keeps one comma (온전한 영광이라, 천하의 희락이라)",
          vmap.get((2, 15), {}).get("ko") == '무릇 지나가는 자는 다 너를 향하여 박장하며 처녀 예루살렘을 향하여 비소하고 머리를 흔들며 말하기를 온전한 영광이라, 천하의 희락이라 일컫던 성이 이 성이냐 하며'
          and vmap.get((2, 15), {}).get("ko", "").count(",") == 1,
          str(vmap.get((2, 15), {}).get("ko")))
    check("4:15 keeps both commas (부정하다 가라 가라, 가라, 만지지 말라)",
          vmap.get((4, 15), {}).get("ko") == '사람이 저희에게 외쳐 이르기를 부정하다 가라 가라, 가라, 만지지 말라 하였음이여 저희가 도망하여 방황할 때에 이방인이 이르기를 저희가 다시는 여기 거하지 못하리라 하였도다'
          and vmap.get((4, 15), {}).get("ko", "").count(",") == 2,
          str(vmap.get((4, 15), {}).get("ko")))
    x322 = vmap.get((5, 22), {})
    check("5:22 Korean text (last verse of Lamentations — 주께서 우리를 아주 버리셨사오며 …) and WLC 5:22, no he_ref",
          x322.get("ko") == '주께서 우리를 아주 버리셨사오며 우리에게 진노하심이 특심하시니이다'
          and x322.get("he") == 'כִּ֚י אִם־מָאֹ֣ס מְאַסְתָּ֔נוּ קָצַ֥פְתָּ עָלֵ֖ינוּ עַד־מְאֹֽד׃'
          and "he_ref" not in x322,
          str(x322)[:240])
    check("complete state: 5/5 chapters, is_partial false, total_chapters 5 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 5 and data["book"]["total_chapters"] == 5
          and lam_entries and lam_entries[0].get("is_partial") is False
          and lam_entries[0].get("chapters") == 5,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..5: 22, 22, 66, 22, 22 verse slots (154; KRV 154)",
          [c["verse_count"] for c in data["chapters"]] == [22, 22, 66, 22, 22]
          and [c["ko_count"] for c in data["chapters"]] == [22, 22, 66, 22, 22]
          and sum(c["verse_count"] for c in data["chapters"]) == 154
          and sum(c["ko_count"] for c in data["chapters"]) == 154,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..5: he_count 22, 22, 66, 22, 22 (154 he slots over 154 WLC verses)",
          [c["he_count"] for c in data["chapters"]] == [22, 22, 66, 22, 22]
          and sum(c["he_count"] for c in data["chapters"]) == 154,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 154/154 Hebrew slots end with sof pasuq · paseq 10 slots (11 marks) · maqqef 86 slots (164 marks)",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 154
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 10
          and sum(x["he"].count(PASEQ) for c in data["chapters"] for x in c["verses"]) == 11
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 86
          and sum(x["he"].count(MAQQEF) for c in data["chapters"] for x in c["verses"]) == 164,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..5 = 3, 6, 0, 0, 1 · maqqef = 20, 20, 25, 16, 5",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == [3, 6, 0, 0, 1]
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == [20, 20, 25, 16, 5],
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("paseq verses are 1:1·1:15·1:16·2:1·2:5·2:6·2:7·2:8·2:19·5:21 (slot keys)",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])
          == [(1, 1), (1, 15), (1, 16), (2, 1), (2, 5), (2, 6), (2, 7), (2, 8), (2, 19), (5, 21)],
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check("whole book totals: 154 slots · 154 KRV · 154 he slots (154 WLC verses) · ko_omitted 0 · he_omitted 0",
          total_slots == 154 and total_ko == 154 and total_he == 154 and omitted_found == []
          and sof_pasuq_missing == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Lamentations 1..5 = 20 verses / 22 pairs (4:3 and 5:7 two pairs each)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys())
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 22,
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check("qere-only verses in Lamentations 1..5: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Lamentations 1..5: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at ketiv/qere verses (20), none elsewhere; no he_ref anywhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x) == sorted(EXPECTED_QERE.keys())
          and not any("he_ref" in x for x in vmap.values()),
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ set(EXPECTED_QERE.keys()))[:5]))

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
