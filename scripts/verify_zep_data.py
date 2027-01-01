#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Zephaniah data (data/books/zep.json).

Zephaniah is a 3-chapter Old Testament book added in one complete batch
(chapters 1..3, 53 verse slots — 개역한글 53 · WLC 53, is_partial false,
total_chapters 3; the thirty-sixth OT book, placed after NAH, before the
New Testament entries — 66 entries = OT 39 + NT 27). Zephaniah is entirely Hebrew
(no Aramaic section, no aramaic_span metadata).

Checks (exit non-zero on any failure):
  1. index.json ZEP entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 3, total_chapters 3, is_partial
     false, verse_slots 53) + zep.json structure, chapters 1..3, contiguous
     verse numbers; GEN .. HAB (first thirty-five OT books) unchanged, ZEP
     thirty-sixth (index 35, after HAB, before the New Testament); the 27 NT
     entries (MAT .. REV) present, in order and untouched; index has 66 book
     entries (39 OT + 27 NT) and no partial book.
  2. No "undefined"/"null"/"empty-string leaks" (no aramaic_span key either);
     no ko_omitted and no he_omitted verse anywhere in Zephaniah (both sources have
     all 53 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks; WLC sof pasuq 53/53 (no exception); no reversed nun (U+05C6);
     no puncta extraordinaria (U+05C4/U+05C5); no large/small/suspended letter.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 53 Zephaniah rows (no ko omission).
  5. Hebrew (WLC) text is verbatim identical to the reading text parsed from
     the pinned WLC Zeph.xml (openscriptures/morphhb, when --wlc is given) —
     1:1 slot mapping (see 10). Every WLC verse is used exactly
     once (53).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (53 WLC verses / 53 KRV rows · 53
     slots, 3 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: commas in 3 verses
     / 6 marks (1:10 ×2 · 2:2 ×3 · 3:1 ×1); no parentheses, no square bracket,
     no period, no 낫표, no ellipsis and no 셀라.
  9. Ketiv/qere: 2 verses / 2 pairs — 2:7 שבותם → שְׁבִיתָֽם ·
     2:9 גוי → גּוֹיִ֖י (reading text carries the qere; no qere-only and
     no ketiv-only verse).
 10. Versification: 0 he_ref slots — the whole book is 1:1 with WLC 4.20
     Zeph.xml (18, 15, 20 = 53 verses both sides; WLC KJV cross-reference
     notes 0), no merged or split verse.
 11. Special marks (WLC 4.20 Zephaniah 1:1..3:20, slot chapters 1..3):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5);
     - no large/small/suspended letters anywhere in Zephaniah;
     - paseq 5 slots / 5 marks (1:1 · 2:2 · 2:15 · 3:11 · 3:15 slot refs);
       maqqef 40 slots / 104 marks (slot chapters 15, 10, 15 ·
       slot marks 47, 26, 31);
     - x-pe 0 and x-samekh 5 are paragraph markers (not verse text, skipped);
     - WLC <note> 8 = 2 variant + 6 editorial (Q 2 · C 1 · c 1 · n 1 · p 1) +
       0 KJV notes (no KJV cross-reference note at all).

Usage:
  python3 scripts/verify_zep_data.py \\
      --data data/books/zep.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Zeph.xml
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
EXPECTED_WLC_ZEP_SHA256 = "eb5bd2a745fba1ffeed31dfafd834ce7c290929c992390be1a2b9451d22dea2e"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 53
EXPECTED_KRV_VERSES = 53
TOTAL_CHAPTERS = 3
BATCH_CHAPTERS = 3
BATCH_BOUNDARIES = (3,)
# WLC Zeph.xml chapter verse counts (WLC numbering, 3 chapters, 53 verses total):
# WLC ch1 = 18, ch2 = 15, ch3 = 20 — same as 개역한글 (1:1 alignment).
EXPECTED_CHAPTER_VERSE_COUNTS = [18, 15, 20]
WLC_CHAPTERS = 3
# KRV 1961 chapter verse counts (pinned sqlite, 53 rows, KJV numbering).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [18, 15, 20]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [18, 15, 20]

# WLC 4.20 verses (WLC numbering) with no sof pasuq in the source: none (53/53).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Zephaniah is aligned 1:1 with WLC 4.20 Zeph.xml for the whole book
    (18, 15, 20 verses; WLC KJV cross-reference notes 0, no boundary shift).
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): none in Zephaniah (1:1 for 53/53).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Zephaniah 1..3 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. Whole book: 2 verses / 2 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 7): [("שבותם", "שְׁבִיתָֽם")],
    (2, 9): [("גוי", "גּוֹיִ֖י")],
}
# Verses with a qere reading and no ketiv word: none in Zephaniah.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Zephaniah.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 10), (2, 2), (3, 1),
]
EXPECTED_COMMA_MARKS = 6
EXPECTED_COMMA_PER_VERSE: dict[tuple[int, int], int] = {
    (1, 10): 2, (2, 2): 3, (3, 1): 1,
}
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (slot chapters 1..3, data).
EXPECTED_PASEQ_BY_CHAPTER = [1, 2, 2]
EXPECTED_MAQQEF_BY_CHAPTER = [15, 10, 15]
EXPECTED_PASEQ_MARKS = 5
EXPECTED_MAQQEF_MARKS = 104
EXPECTED_PASEQ_SLOTS: list[tuple[int, int]] = [(1, 1), (2, 2), (2, 15), (3, 11), (3, 15)]

# The 35 OT entries before Zephaniah (GEN .. HAB), unchanged — GEN..NAH from origin/main,
# HAB as merged in PR #121.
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
    {"code": "DAN", "slug": "dan", "name": "다니엘", "name_en": "Daniel", "testament": "OT", "chapters": 12, "total_chapters": 12, "is_partial": False, "verse_slots": 357, "ko_verses": 357, "he_verses": 357, "path": "data/books/dan.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "HOS", "slug": "hos", "name": "호세아", "name_en": "Hosea", "testament": "OT", "chapters": 14, "total_chapters": 14, "is_partial": False, "verse_slots": 197, "ko_verses": 197, "he_verses": 197, "path": "data/books/hos.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOL", "slug": "jol", "name": "요엘", "name_en": "Joel", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 73, "ko_verses": 73, "he_verses": 73, "path": "data/books/jol.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "AMO", "slug": "amo", "name": "아모스", "name_en": "Amos", "testament": "OT", "chapters": 9, "total_chapters": 9, "is_partial": False, "verse_slots": 146, "ko_verses": 146, "he_verses": 146, "path": "data/books/amo.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "OBA", "slug": "oba", "name": "오바댜", "name_en": "Obadiah", "testament": "OT", "chapters": 1, "total_chapters": 1, "is_partial": False, "verse_slots": 21, "ko_verses": 21, "he_verses": 21, "path": "data/books/oba.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JON", "slug": "jon", "name": "요나", "name_en": "Jonah", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 48, "ko_verses": 48, "he_verses": 48, "path": "data/books/jon.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "MIC", "slug": "mic", "name": "미가", "name_en": "Micah", "testament": "OT", "chapters": 7, "total_chapters": 7, "is_partial": False, "verse_slots": 105, "ko_verses": 105, "he_verses": 105, "path": "data/books/mic.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NAM", "slug": "nah", "name": "나훔", "name_en": "Nahum", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 47, "ko_verses": 47, "he_verses": 47, "path": "data/books/nah.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "HAB", "slug": "hab", "name": "하박국", "name_en": "Habakkuk", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 56, "ko_verses": 56, "he_verses": 56, "path": "data/books/hab.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]

EXPECTED_JOL_ENTRY = {"code": "JOL", "slug": "jol", "name": "요엘", "name_en": "Joel", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 73, "ko_verses": 73, "he_verses": 73, "path": "data/books/jol.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_AMO_ENTRY = {"code": "AMO", "slug": "amo", "name": "아모스", "name_en": "Amos", "testament": "OT", "chapters": 9, "total_chapters": 9, "is_partial": False, "verse_slots": 146, "ko_verses": 146, "he_verses": 146, "path": "data/books/amo.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_OBA_ENTRY = {"code": "OBA", "slug": "oba", "name": "오바댜", "name_en": "Obadiah", "testament": "OT", "chapters": 1, "total_chapters": 1, "is_partial": False, "verse_slots": 21, "ko_verses": 21, "he_verses": 21, "path": "data/books/oba.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_JON_ENTRY = {"code": "JON", "slug": "jon", "name": "요나", "name_en": "Jonah", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 48, "ko_verses": 48, "he_verses": 48, "path": "data/books/jon.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_MIC_ENTRY = {"code": "MIC", "slug": "mic", "name": "미가", "name_en": "Micah", "testament": "OT", "chapters": 7, "total_chapters": 7, "is_partial": False, "verse_slots": 105, "ko_verses": 105, "he_verses": 105, "path": "data/books/mic.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_NAH_ENTRY = {"code": "NAM", "slug": "nah", "name": "나훔", "name_en": "Nahum", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 47, "ko_verses": 47, "he_verses": 47, "path": "data/books/nah.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_HAB_ENTRY = {"code": "HAB", "slug": "hab", "name": "하박국", "name_en": "Habakkuk", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 56, "ko_verses": 56, "he_verses": 56, "path": "data/books/hab.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_ZEP_ENTRY = {"code": "ZEP", "slug": "zep", "name": "스바냐", "name_en": "Zephaniah", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 53, "ko_verses": 53, "he_verses": 53, "path": "data/books/zep.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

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
    """Reading text only (qere at the ketiv slot), same rules as build_zep_data.py.

    Zephaniah has no qere-only and no ketiv-only verse; editorial notes and
    KJV cross-reference notes (KJV:Zeph.x.y) are not verse text.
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
    ap.add_argument("--data", default="data/books/zep.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Zeph.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Zephaniah
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Zephaniah
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    zep_entries = [b for b in entries if b.get("code") == "ZEP" or b.get("slug") == "zep"]
    check("index has exactly one ZEP entry", len(zep_entries) == 1, str(len(zep_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("JOL is the twenty-ninth entry (after HOS, before AMO) and unchanged",
          len(entries) > 28 and entries[28] == EXPECTED_JOL_ENTRY,
          str(entries[28]) if len(entries) > 28 else None)
    check("AMO is the thirtieth entry (after JOL, before OBA) and unchanged",
          len(entries) > 29 and entries[29] == EXPECTED_AMO_ENTRY,
          str(entries[29]) if len(entries) > 29 else None)
    check("OBA is the thirty-first entry (after AMO, before JON) and unchanged",
          len(entries) > 30 and entries[30] == EXPECTED_OBA_ENTRY,
          str(entries[30]) if len(entries) > 30 else None)
    check("JON is the thirty-second entry (after OBA, before MIC) and unchanged",
          len(entries) > 31 and entries[31] == EXPECTED_JON_ENTRY,
          str(entries[31]) if len(entries) > 31 else None)
    check("MIC is the thirty-third entry (after JON, before NAH) and unchanged",
          len(entries) > 32 and entries[32] == EXPECTED_MIC_ENTRY,
          str(entries[32]) if len(entries) > 32 else None)
    check("NAH is the thirty-fourth entry (after MIC, before HAB) and unchanged",
          len(entries) > 33 and entries[33] == EXPECTED_NAH_ENTRY,
          str(entries[33]) if len(entries) > 33 else None)
    check("HAB is the thirty-fifth entry (after NAH, before ZEP) and unchanged",
          len(entries) > 34 and entries[34] == EXPECTED_HAB_ENTRY,
          str(entries[34]) if len(entries) > 34 else None)
    check("ZEP is the thirty-sixth entry (after HAB, before NT)",
          len(entries) > 35 and entries[35] == EXPECTED_ZEP_ENTRY,
          str(entries[35]) if len(entries) > 35 else None)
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
    if zep_entries:
        entry = zep_entries[0]
        check("index ZEP path", entry.get("path") == "data/books/zep.json")
        check("index ZEP slug", entry.get("slug") == "zep")
        check("index ZEP name", entry.get("name") == "스바냐")
        check("index ZEP name_en", entry.get("name_en") == "Zephaniah")
        check("index ZEP testament OT", entry.get("testament") == "OT")
        check("index ZEP chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index ZEP total_chapters == 3", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index ZEP is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index ZEP editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index ZEP he_is_translation = false", entry.get("he_is_translation") is False)
        check("index ZEP verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index ZEP ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index ZEP he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index ZEP entry equals expected (complete 3 chapters, 53 slots, 53 he)", entry == EXPECTED_ZEP_ENTRY, str(entry))
    check("index has no partial book (66/66 complete: 39 OT is_partial false + 27 NT without is_partial)",
          all(b.get("is_partial") is False for b in entries if b.get("testament") == "OT")
          and all("is_partial" not in b for b in entries if b.get("testament") == "NT"),
          str([b.get("code") for b in entries if b.get("is_partial")]))

    check("book code ZEP", data["book"]["code"] == "ZEP")
    check("book slug hab", data["book"]["slug"] == "zep")
    check("book name 스바냐", data["book"]["name"] == "스바냐")
    check("book name_en Zephaniah", data["book"].get("name_en") == "Zephaniah")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 3", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (3 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (3/3 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")
    check("book has no aramaic_span (Zephaniah is entirely Hebrew)",
          "aramaic_span" not in data["book"], str(data["book"].get("aramaic_span")))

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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='ZEP'"):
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
        check("WLC Zeph.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_ZEP_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Zeph"]', OSIS_NS)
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
    expected_wlc_total = sum(EXPECTED_CHAPTER_VERSE_COUNTS)
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned 개역한글 slot counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check("verse-number difference verses (he_ref + he_note): 0 in Zephaniah (1:1 for all 53 slots)",
          sorted(he_ref_found) == expected_refs and len(expected_refs) == 0
          and EXPECTED_HE_REF == {},
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("no he_ref anywhere in Zephaniah 1..3 (all 53 slots 1:1 with WLC)",
          sorted(k for ch in data["chapters"] for x in ch["verses"] if "he_ref" in x
                 for k in [(ch["chapter"], x["v"])]) == [],
          str(sorted(he_ref_found)[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Zephaniah: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Zephaniah", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (53, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("sof pasuq: 53/53 verses end with it; no exceptions as in WLC",
          sof_pasuq_missing == 0 and no_sof_expected_found == expected_no_sof == [],
          f"missing {sof_pasuq_missing}; exceptions {no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Zephaniah 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Zephaniah)",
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
        check("WLC Zeph.xml WLC verses == 53 (3 chapters: 18, 15, 20)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        check("WLC <note> stats: 8 = 2 variant + 6 editorial (exegesis 0) + 0 KJV",
              (wlc_notes_total, wlc_variant, wlc_editorial, wlc_exegesis, wlc_kjv) == (8, 2, 6, 0, 0),
              f"total {wlc_notes_total} variant {wlc_variant} editorial {wlc_editorial} exegesis {wlc_exegesis} KJV {wlc_kjv}")
        check("WLC KJV cross-reference notes: none in Zephaniah (no verse-number difference)",
              len(kjv_seen) == 0, str(sorted(kjv_seen.items())[:3]))
        check("no mid-verse KJV marker split (no KJV note in WLC Zephaniah; 53/53 verses whole)",
              all(len(t.split("׃")) <= 2 for t in wlc_src.values()), "split")
        check("x-pe 0 · x-samekh 5 paragraph markers in used WLC verses",
              (pe_count, samekh_count) == (0, 5), f"{pe_count} / {samekh_count}")
        check("WLC ketiv/qere pairs: 2 used verses / 2 pairs",
              (qere_wlc_verses, qere_wlc_pairs) == (2, 2), f"{qere_wlc_verses} / {qere_wlc_pairs}")
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite ZEP rows == 53", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Zeph.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover the whole WLC Zephaniah source (chapters 1..3) exactly once",
              set(wlc_used) == set(wlc_src),
              f"used {len(set(wlc_used))} vs source {len(wlc_src)}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = set(wlc_src)
            check(f"source Zephaniah 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Zephaniah 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Zephaniah 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_hab = json.dumps(data, ensure_ascii=False)
    check("zep.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_hab and '"badge":"번역본"' not in raw_hab)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_ZEP_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("zep.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 7), (1, 10), (1, 14), (2, 1), (2, 2), (2, 4), (2, 7), (2, 9), (2, 15), (3, 1), (3, 8), (3, 11), (3, 15), (3, 20),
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
    check("bracketed verses in loaded Zephaniah chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Zephaniah chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:10 · 2:2 · 3:1 — 3 verses / 6 commas)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("comma count total == 6", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma count per verse matches expected (1:10 ×2 · 2:2 ×3 · 3:1 ×1)", {r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES} == EXPECTED_COMMA_PER_VERSE,
          str({r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES}))
    check("ellipsis verses in loaded Zephaniah chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Zephaniah chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Zephaniah chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 verses in loaded Zephaniah chapters (1961): none, matches expected", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (아몬의 아들 유다 왕 요시아의 시대에 스바냐에게 임한 여호와의 말씀이라)",
          vmap.get((1, 1), {}).get("ko") == '아몬의 아들 유다 왕 요시아의 시대에 스바냐에게 임한 여호와의 말씀이라 스바냐는 히스기야의 현손이요 아마랴의 증손이요 그다랴의 손자요 구시의 아들이었더라',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (דְּבַר־יְהוָ֣ה ׀ אֲשֶׁ֣ר הָיָ֗ה אֶל־צְפַנְיָה֙ …)",
          vmap.get((1, 1), {}).get("he") == 'דְּבַר־יְהוָ֣ה ׀ אֲשֶׁ֣ר הָיָ֗ה אֶל־צְפַנְיָה֙ בֶּן־כּוּשִׁ֣י בֶן־גְּדַלְיָ֔ה בֶּן־אֲמַרְיָ֖ה בֶּן־חִזְקִיָּ֑ה בִּימֵ֛י יֹאשִׁיָּ֥הוּ בֶן־אָמ֖וֹן מֶ֥לֶךְ יְהוּדָֽה׃',
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 18 slots, all aligned 1:1 with WLC (no he_ref)",
          data["chapters"][0]["verse_count"] == 18 and data["chapters"][0]["ko_count"] == 18
          and data["chapters"][0]["he_count"] == 18
          and data["chapters"][0]["omitted_ko_verses"] == []
          and [x.get("he_ref") for x in data["chapters"][0]["verses"]] == [None] * 18,
          str([x.get("he_ref") for x in data["chapters"][0]["verses"]][-3:]))
    x12 = vmap.get((1, 2), {})
    check("1:2 Korean verbatim 1961 (여호와께서 가라사대 내가 지면에서 모든 것을 진멸하리라) + WLC",
          x12.get("ko") == '여호와께서 가라사대 내가 지면에서 모든 것을 진멸하리라'
          and x12.get("he") == 'אָסֹ֨ף אָסֵ֜ף כֹּ֗ל מֵעַ֛ל פְּנֵ֥י הָאֲדָמָ֖ה נְאֻם־יְהוָֽה׃',
          str(x12)[:300])
    x17 = vmap.get((1, 7), {})
    check("1:7 Korean verbatim 1961 (잠잠할찌어다) — 「-찌-」 kept, no modernization",
          x17.get("ko") == '주 여호와 앞에서 잠잠할찌어다 이는 여호와의 날이 가까왔으므로 여호와가 희생을 준비하고 그 청할 자를 구별하였음이니라'
          and "잠잠할찌어다" in x17.get("ko", ""),
          str(x17.get("ko"))[:200])
    x110 = vmap.get((1, 10), {})
    check("1:10 two commas verbatim (곡성이, … 소리가, … 소리가) — 2 commas",
          x110.get("ko") == '나 여호와가 말하노라 그 날에 어문에서는 곡성이, 제 이 구역에서는 부르짖는 소리가, 작은 산들에서는 무너지는 소리가 일어나리라'
          and x110.get("ko", "").count(",") == 2
          and "곡성이, 제 이 구역에서는 부르짖는 소리가, 작은 산들에서는" in x110.get("ko", ""),
          str(x110.get("ko"))[:250])
    x21 = vmap.get((2, 1), {})
    check("2:1 Korean verbatim 1961 (수치를 모르는 백성아 모일찌어다 모일찌어다)",
          x21.get("ko") == '수치를 모르는 백성아 모일찌어다 모일찌어다'
          and x21.get("ko", "").count("모일찌어다") == 2,
          str(x21.get("ko"))[:200])
    x22 = vmap.get((2, 2), {})
    check("2:2 three commas verbatim (전, … 전, … 전, …) — 3 commas",
          x22.get("ko") == '명령이 시행되기 전, 광음이 겨 같이 날아 지나가기 전, 여호와의 진노가 너희에게 임하기 전, 여호와의 분노의 날이 너희에게 이르기 전에 그리할찌어다'
          and x22.get("ko", "").count(",") == 3,
          str(x22.get("ko"))[:250])
    check("2:2 paseq slot (בְּטֶ֣רֶם ׀ לֹא־יָב֣וֹא)",
          PASEQ in x22.get("he", "") and "בְּטֶ֣רֶם ׀ לֹא־יָב֣וֹא" in x22.get("he", ""),
          str(x22.get("he"))[:160])
    x24 = vmap.get((2, 4), {})
    check("2:4 (가사가 버리우며 아스글론이 황폐되며 아스돗이 백주에 쫓겨나며 에그론이 뽑히우리라) + WLC",
          x24.get("ko") == '가사가 버리우며 아스글론이 황폐되며 아스돗이 백주에 쫓겨나며 에그론이 뽑히우리라'
          and x24.get("he") == 'כִּ֤י עַזָּה֙ עֲזוּבָ֣ה תִֽהְיֶ֔ה וְאַשְׁקְל֖וֹן לִשְׁמָמָ֑ה אַשְׁדּ֗וֹד בַּֽצָּהֳרַ֨יִם֙ יְגָ֣רְשׁ֔וּהָ וְעֶקְר֖וֹן תֵּעָקֵֽר׃',
          str(x24)[:300])
    x27 = vmap.get((2, 7), {})
    check("2:7 ketiv/qere (שבותם → שְׁבִיתָֽם) — qere in he, ketiv/qere fields + he_note, no he_ref",
          x27.get("ketiv") == "שבותם" and x27.get("qere") == "שְׁבִיתָֽם"
          and "שְׁבִיתָֽם" in x27.get("he", "") and "שבותם" not in x27.get("he", "")
          and "케티브/케레" in x27.get("he_note", "")
          and "쓰인 말(케티브) שבותם" in x27.get("he_note", "")
          and "읽는 말(케레) שְׁבִיתָֽם" in x27.get("he_note", "")
          and "he_ref" not in x27
          and x27.get("he", "").endswith('וְשָׁ֥ב שְׁבִיתָֽם׃'),
          str(x27)[:400])
    x29 = vmap.get((2, 9), {})
    check("2:9 ketiv/qere (גוי → גּוֹיִ֖י) — qere in he, ketiv/qere fields + he_note, no he_ref",
          x29.get("ketiv") == "גוי" and x29.get("qere") == "גּוֹיִ֖י"
          and "גּוֹיִ֖י" in x29.get("he", "") and "גוי" not in x29.get("he", "").replace("גּוֹיִ֖י", "")
          and "케티브/케레" in x29.get("he_note", "")
          and "쓰인 말(케티브) גוי" in x29.get("he_note", "")
          and "읽는 말(케레) גּוֹיִ֖י" in x29.get("he_note", "")
          and "he_ref" not in x29
          and "וְיֶ֥תֶר גּוֹיִ֖י יִנְחָלֽוּם׃" in x29.get("he", ""),
          str(x29)[:400])
    check("1:1 paseq slot (דְּבַר־יְהוָ֣ה ׀ אֲשֶׁ֣ר)",
          PASEQ in vmap.get((1, 1), {}).get("he", "") and "דְּבַר־יְהוָ֣ה ׀ אֲשֶׁ֣ר" in vmap.get((1, 1), {}).get("he", ""),
          str(vmap.get((1, 1), {}).get("he"))[:120])
    check("2:15 paseq slot (אֵ֣יךְ ׀ הָיְתָ֣ה לְשַׁמָּ֗ה)",
          PASEQ in vmap.get((2, 15), {}).get("he", "") and "אֵ֣יךְ ׀ הָיְתָ֣ה לְשַׁמָּ֗ה" in vmap.get((2, 15), {}).get("he", ""),
          str(vmap.get((2, 15), {}).get("he"))[:120])
    check("3:11 paseq slot (כִּי־אָ֣ז ׀ אָסִ֣יר)",
          PASEQ in vmap.get((3, 11), {}).get("he", "") and "כִּי־אָ֣ז ׀ אָסִ֣יר" in vmap.get((3, 11), {}).get("he", ""),
          str(vmap.get((3, 11), {}).get("he"))[:120])
    check("3:15 paseq slot (מֶ֣לֶךְ יִשְׂרָאֵ֤ל ׀ יְהוָה֙)",
          PASEQ in vmap.get((3, 15), {}).get("he", "") and "מֶ֣לֶךְ יִשְׂרָאֵ֤ל ׀ יְהוָה֙" in vmap.get((3, 15), {}).get("he", ""),
          str(vmap.get((3, 15), {}).get("he"))[:120])
    check("chapter 2 has 15 slots, all aligned 1:1 with WLC (no he_ref)",
          data["chapters"][1]["verse_count"] == 15 and data["chapters"][1]["ko_count"] == 15
          and data["chapters"][1]["he_count"] == 15
          and data["chapters"][1]["omitted_ko_verses"] == []
          and [x.get("he_ref") for x in data["chapters"][1]["verses"]] == [None] * 15,
          str([x.get("he_ref") for x in data["chapters"][1]["verses"]][:5]))
    check("chapter 3 has 20 slots, all aligned 1:1 with WLC (no he_ref)",
          len(data["chapters"][2]["verses"]) == 20
          and [x.get("he_ref") for x in data["chapters"][2]["verses"]] == [None] * 20,
          str([x.get("he_ref") for x in data["chapters"][2]["verses"]][:5]))
    x320 = vmap.get((3, 20), {})
    check("3:20 = last verse of Zephaniah (1:1 with WLC 3:20; ends with sof pasuq; 내가 그 때에 너희를 이끌고 …)",
          x320.get("ko") == '내가 그 때에 너희를 이끌고 그 때에 너희를 모을찌라 내가 너희 목전에서 너희 사로잡힘을 돌이킬 때에 너희로 천하 만민 중에서 명성과 칭찬을 얻게 하리라 나 여호와의 말이니라'
          and x320.get("he") == 'בָּעֵ֤ת הַהִיא֙ אָבִ֣יא אֶתְכֶ֔ם וּבָעֵ֖ת קַבְּצִ֣י אֶתְכֶ֑ם כִּֽי־אֶתֵּ֨ן אֶתְכֶ֜ם לְשֵׁ֣ם וְלִתְהִלָּ֗ה בְּכֹל֙ עַמֵּ֣י הָאָ֔רֶץ בְּשׁוּבִ֧י אֶת־שְׁבוּתֵיכֶ֛ם לְעֵינֵיכֶ֖ם אָמַ֥ר יְהוָֽה׃'
          and "he_ref" not in x320 and ends_with_sof_pasuq(x320.get("he", ""))
          and "בְּשׁוּבִ֧י אֶת־שְׁבוּתֵיכֶ֛ם" in x320.get("he", ""),
          str(x320)[:300])
    check("paseq verses: 1:1 · 2:2 · 2:15 · 3:11 · 3:15 (5 slots / 5 marks)",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"]) == EXPECTED_PASEQ_SLOTS
          and sum(x["he"].count(PASEQ) for x in vmap.values()) == 5,
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check("complete state: 3/3 chapters, is_partial false, total_chapters 3 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 3 and data["book"]["total_chapters"] == 3
          and zep_entries and zep_entries[0].get("is_partial") is False
          and zep_entries[0].get("chapters") == 3,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..3: 18, 15, 20 verse slots (53; KRV 53)",
          [c["verse_count"] for c in data["chapters"]] == [18, 15, 20]
          and [c["ko_count"] for c in data["chapters"]] == [18, 15, 20]
          and sum(c["verse_count"] for c in data["chapters"]) == 53
          and sum(c["ko_count"] for c in data["chapters"]) == 53,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..3: he_count 18, 15, 20 (53; WLC 53 verses mapped by slot)",
          [c["he_count"] for c in data["chapters"]] == [18, 15, 20]
          and sum(c["he_count"] for c in data["chapters"]) == 53,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 53/53 Hebrew slots end with sof pasuq · paseq 5 verses (5 marks) · maqqef 40 verses (104 marks)",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 53
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 5
          and sum(x["he"].count(PASEQ) for c in data["chapters"] for x in c["verses"]) == 5
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 40
          and sum(x["he"].count(MAQQEF) for c in data["chapters"] for x in c["verses"]) == 104,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..3 = 1, 2, 2 · maqqef = 15, 10, 15",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == [1, 2, 2]
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == [15, 10, 15],
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("maqqef marks by chapter 1..3 = 47, 26, 31 (104)",
          [sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]] == [47, 26, 31],
          str([sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]]))
    check("whole book totals: 53 slots · 53 KRV · 53 WLC · ko_omitted 0 · he_omitted 0 · sof pasuq exceptions 0",
          total_slots == 53 and total_ko == 53 and total_he == 53 and omitted_found == []
          and sof_pasuq_missing == 0 and len(no_sof_expected_found) == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Zephaniah 1..3 = 2 verses / 2 pairs (2:7 · 2:9)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys()) == [(2, 7), (2, 9)]
          and len(EXPECTED_QERE) == 2 and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 2,
          f"{len([r for r, x in vmap.items() if 'ketiv' in x and 'qere' in x])} / {sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE)}")
    check("qere-only verses in Zephaniah 1..3: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Zephaniah 1..3: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at the 2 ketiv/qere slots (2:7 · 2:9); no he_ref/he_note elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())) == [(2, 7), (2, 9)],
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())))[:5]))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Zephaniah 1..3 = 0 (1:1 alignment for all 53 slots)",
          he_ref_in_data == sorted(EXPECTED_HE_REF.keys()) and len(he_ref_in_data) == 0,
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
