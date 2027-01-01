"""Integrity audit for the Malachi data (data/books/mal.json).

Malachi is a 4-chapter Old Testament book added in one complete batch
(chapters 1..4, 55 verse slots — 개역한글 55 · WLC 55, is_partial false,
total_chapters 4; the thirty-ninth OT book — the last book of the Bible, placed
after ZEC, before the New Testament entries — 66 entries = OT 39 + NT 27).
Malachi is entirely Hebrew (no Aramaic section, no aramaic_span metadata).

Checks (exit non-zero on any failure):
  1. index.json MAL entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 4, total_chapters 4, is_partial
     false, verse_slots 55) + mal.json structure, chapters 1..4, contiguous
     verse numbers; GEN .. ZEC (first thirty-eight OT books) unchanged, MAL
     thirty-ninth (index 38, after ZEC, before the New Testament); the 27 NT
     entries (MAT .. REV) present, in order and untouched; index has 66 book
     entries (39 OT + 27 NT) and no partial book.
  2. No "undefined"/"null"/"empty-string leaks" (no aramaic_span key either);
     no ko_omitted and no he_omitted verse anywhere in Malachi (both sources have
     all 55 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks; WLC sof pasuq 55/55 (no exception); no reversed nun (U+05C6);
     no puncta extraordinaria (U+05C4/U+05C5); no large/small/suspended letter.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 55 Malachi rows (no ko omission).
  5. Hebrew (WLC) text is verbatim identical to the reading text parsed from
     the pinned WLC Mal.xml (openscriptures/morphhb, when --wlc is given) —
     versification-aware slot mapping (see 10). Every WLC verse is used exactly
     once (55).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (55 WLC verses / 55 KRV rows · 55
     slots, 4 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: commas in 4 verses
     / 4 marks (1:6 · 1:8 · 1:13 · 3:3); no parentheses, no square bracket, no
     period, no 낫표, no ellipsis and no 셀라. 「-찌-」 in 7 verses kept verbatim.
  9. Ketiv/qere: none (0 verses / 0 pairs) — WLC Malachi has no variant note.
 10. Versification: 6 he_ref slots — 4:1..4:6 = WLC 3:19..3:24 (WLC has THREE
     chapters: 14, 17, 24; WLC KJV cross-reference notes 6 at 3:19..3:24:
     KJV:Mal.4.1..4.6); slots 1:1..3:18 are 1:1. No merged or split verse.
 11. Special marks (WLC 4.20 Malachi 1:1..3:24, slot chapters 1..4):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5);
     - no large/small/suspended letters anywhere in Malachi;
     - paseq 7 slots / 7 marks (slot chapters 1, 4, 2, 0: 1:6 · 2:5 · 2:11 ·
       2:14 · 2:17 · 3:1 · 3:5 · marks 1, 4, 2, 0);
     - maqqef 42 slots / 97 marks (slot chapters 11, 14, 13, 4 · marks 29, 28,
       28, 12);
     - x-pe 3 and x-samekh 4 are paragraph markers (not verse text, skipped);
     - WLC <note> 10 = 0 variant + 4 editorial (Q 1 · n 1 · p 1 at 1:8, U 1 at
       1:9) + 6 KJV notes (KJV:Mal.4.1..4.6 at WLC 3:19..3:24).

Usage:
  python3 scripts/verify_mal_data.py \\
      --data data/books/mal.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Mal.xml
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
EXPECTED_WLC_MAL_SHA256 = "1583e6a701406dce7b8c2bf85e3522ec31383756de130685fc7c2eb6df8964b2"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 55
EXPECTED_KRV_VERSES = 55
TOTAL_CHAPTERS = 4
BATCH_CHAPTERS = 4
BATCH_BOUNDARIES = (4,)
# WLC Mal.xml chapter verse counts (WLC numbering, THREE chapters, 55 verses total):
# WLC chapters 1..3 = 14, 17, 24 — WLC 3:19..3:24 = 개역한글 4:1..4:6.
EXPECTED_CHAPTER_VERSE_COUNTS = [14, 17, 24]
WLC_CHAPTERS = 3
# KRV 1961 chapter verse counts (pinned sqlite, 55 rows, KJV numbering).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [14, 17, 18, 6]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [14, 17, 18, 6]

# WLC 4.20 verses (WLC numbering) with no sof pasuq in the source: none (55/55).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Malachi has a chapter boundary difference vs WLC 4.20 Mal.xml — WLC has
    THREE chapters (14, 17, 24 verses) and carries KJV cross-reference notes 6
    in WLC chapter 3 (one per verse, verse-initial):
      4:1..4:6 → WLC 3:19..3:24  (KJV:Mal.4.1..4.6)
    All other slots (1:1..3:18) are 1:1 (WLC 1:1..3:18).
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 4:
        return ((3, 18 + v),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): 6 slots (4:1..4:6 = WLC 3:19..3:24).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Malachi 1..4 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. Whole book: 0 verses / 0 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {}
# Verses with a qere reading and no ketiv word: none in Malachi.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Malachi.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 6), (1, 8), (1, 13), (3, 3),
]
EXPECTED_COMMA_MARKS = 4
EXPECTED_COMMA_PER_VERSE: dict[tuple[int, int], int] = {
    (1, 6): 1, (1, 8): 1, (1, 13): 1, (3, 3): 1,
}
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (slot chapters 1..4, data).
EXPECTED_PASEQ_BY_CHAPTER = [1, 4, 2, 0]
EXPECTED_MAQQEF_BY_CHAPTER = [11, 14, 13, 4]
EXPECTED_PASEQ_MARKS = 7
EXPECTED_MAQQEF_MARKS = 97
EXPECTED_PASEQ_SLOTS: list[tuple[int, int]] = [
    (1, 6), (2, 5), (2, 11), (2, 14), (2, 17), (3, 1), (3, 5),
]

# The 38 OT entries before Malachi (GEN .. ZEC), unchanged — GEN..HAG from origin/main,
# ZEC as merged in PR #124. MAL is the thirty-ninth (index 38).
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
    {"code": "ZEP", "slug": "zep", "name": "스바냐", "name_en": "Zephaniah", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 53, "ko_verses": 53, "he_verses": 53, "path": "data/books/zep.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "HAG", "slug": "hag", "name": "학개", "name_en": "Haggai", "testament": "OT", "chapters": 2, "total_chapters": 2, "is_partial": False, "verse_slots": 38, "ko_verses": 38, "he_verses": 38, "path": "data/books/hag.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "ZEC", "slug": "zec", "name": "스가랴", "name_en": "Zechariah", "testament": "OT", "chapters": 14, "total_chapters": 14, "is_partial": False, "verse_slots": 211, "ko_verses": 211, "he_verses": 211, "path": "data/books/zec.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]

EXPECTED_JOL_ENTRY = {"code": "JOL", "slug": "jol", "name": "요엘", "name_en": "Joel", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 73, "ko_verses": 73, "he_verses": 73, "path": "data/books/jol.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_AMO_ENTRY = {"code": "AMO", "slug": "amo", "name": "아모스", "name_en": "Amos", "testament": "OT", "chapters": 9, "total_chapters": 9, "is_partial": False, "verse_slots": 146, "ko_verses": 146, "he_verses": 146, "path": "data/books/amo.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_OBA_ENTRY = {"code": "OBA", "slug": "oba", "name": "오바댜", "name_en": "Obadiah", "testament": "OT", "chapters": 1, "total_chapters": 1, "is_partial": False, "verse_slots": 21, "ko_verses": 21, "he_verses": 21, "path": "data/books/oba.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_JON_ENTRY = {"code": "JON", "slug": "jon", "name": "요나", "name_en": "Jonah", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 48, "ko_verses": 48, "he_verses": 48, "path": "data/books/jon.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_MIC_ENTRY = {"code": "MIC", "slug": "mic", "name": "미가", "name_en": "Micah", "testament": "OT", "chapters": 7, "total_chapters": 7, "is_partial": False, "verse_slots": 105, "ko_verses": 105, "he_verses": 105, "path": "data/books/mic.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_NAH_ENTRY = {"code": "NAM", "slug": "nah", "name": "나훔", "name_en": "Nahum", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 47, "ko_verses": 47, "he_verses": 47, "path": "data/books/nah.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_HAB_ENTRY = {"code": "HAB", "slug": "hab", "name": "하박국", "name_en": "Habakkuk", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 56, "ko_verses": 56, "he_verses": 56, "path": "data/books/hab.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_ZEP_ENTRY = {"code": "ZEP", "slug": "zep", "name": "스바냐", "name_en": "Zephaniah", "testament": "OT", "chapters": 3, "total_chapters": 3, "is_partial": False, "verse_slots": 53, "ko_verses": 53, "he_verses": 53, "path": "data/books/zep.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_HAG_ENTRY = {"code": "HAG", "slug": "hag", "name": "학개", "name_en": "Haggai", "testament": "OT", "chapters": 2, "total_chapters": 2, "is_partial": False, "verse_slots": 38, "ko_verses": 38, "he_verses": 38, "path": "data/books/hag.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_ZEC_ENTRY = {"code": "ZEC", "slug": "zec", "name": "스가랴", "name_en": "Zechariah", "testament": "OT", "chapters": 14, "total_chapters": 14, "is_partial": False, "verse_slots": 211, "ko_verses": 211, "he_verses": 211, "path": "data/books/zec.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}
EXPECTED_MAL_ENTRY = {"code": "MAL", "slug": "mal", "name": "말라기", "name_en": "Malachi", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 55, "ko_verses": 55, "he_verses": 55, "path": "data/books/mal.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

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
    """Reading text only (qere at the ketiv slot), same rules as build_hag_data.py.

    Malachi has no qere-only and no ketiv-only verse and no variant note;
    editorial notes and KJV cross-reference notes (KJV:Mal.x.y) are not verse text.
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
    ap.add_argument("--data", default="data/books/mal.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Mal.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Malachi
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Malachi
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    mal_entries = [b for b in entries if b.get("code") == "MAL" or b.get("slug") == "mal"]
    check("index has exactly one MAL entry", len(mal_entries) == 1, str(len(mal_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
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
    check("ZEP is the thirty-sixth entry (after HAB, before HAG) and unchanged",
          len(entries) > 35 and entries[35] == EXPECTED_ZEP_ENTRY,
          str(entries[35]) if len(entries) > 35 else None)
    check("HAG is the thirty-seventh entry (after ZEP, before ZEC) and unchanged",
          len(entries) > 36 and entries[36] == EXPECTED_HAG_ENTRY,
          str(entries[36]) if len(entries) > 36 else None)
    check("ZEC is the thirty-eighth entry (after HAG, before MAL) and unchanged",
          len(entries) > 37 and entries[37] == EXPECTED_ZEC_ENTRY,
          str(entries[37]) if len(entries) > 37 else None)
    check("MAL is the thirty-ninth entry (after ZEC, before NT)",
          len(entries) > 38 and entries[38] == EXPECTED_MAL_ENTRY,
          str(entries[38]) if len(entries) > 38 else None)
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
    if mal_entries:
        entry = mal_entries[0]
        check("index MAL path", entry.get("path") == "data/books/mal.json")
        check("index MAL slug", entry.get("slug") == "mal")
        check("index MAL name", entry.get("name") == "말라기")
        check("index MAL name_en", entry.get("name_en") == "Malachi")
        check("index MAL testament OT", entry.get("testament") == "OT")
        check("index MAL chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index MAL total_chapters == 4", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index MAL is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index MAL editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index MAL he_is_translation = false", entry.get("he_is_translation") is False)
        check("index MAL verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index MAL ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index MAL he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index MAL entry equals expected (complete 4 chapters, 55 slots, 55 he)", entry == EXPECTED_MAL_ENTRY, str(entry))
    check("index has no partial book (66/66 complete: 39 OT is_partial false + 27 NT without is_partial)",
          all(b.get("is_partial") is False for b in entries if b.get("testament") == "OT")
          and all("is_partial" not in b for b in entries if b.get("testament") == "NT"),
          str([b.get("code") for b in entries if b.get("is_partial")]))

    check("book code MAL", data["book"]["code"] == "MAL")
    check("book slug mal", data["book"]["slug"] == "mal")
    check("book name 말라기", data["book"]["name"] == "말라기")
    check("book name_en Malachi", data["book"].get("name_en") == "Malachi")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 4", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (4 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (4/4 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")
    check("book has no aramaic_span (Malachi is entirely Hebrew)",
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='MAL'"):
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
    mid_verse_kjv: list[tuple[int, int]] = []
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
        check("WLC Mal.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_MAL_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Mal"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                wlc_src[(cn, vn)] = parse_wlc_verse(v_el)
                if (cn, vn) not in used_wlc_keys:
                    continue
                kids = list(v_el)
                for idx_k, n in enumerate(kids):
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
                            if any(k2.tag.split("}")[-1] in ("w", "seg") for k2 in kids[:idx_k]):
                                mid_verse_kjv.append((cn, vn))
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
    check("verse-number difference verses (he_ref + he_note): 6 in Malachi (4:1..4:6 = WLC 3:19..3:24)",
          sorted(he_ref_found) == expected_refs and len(expected_refs) == 6
          and sorted(expected_refs) == [(4, v) for v in range(1, 7)],
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("he_ref only at the 6 shifted slots (4:1..4:6 = WLC 3:19..3:24); other 49 slots 1:1",
          sorted(k for ch in data["chapters"] for x in ch["verses"] if "he_ref" in x
                 for k in [(ch["chapter"], x["v"])]) == sorted(expected_refs),
          str(sorted(he_ref_found)[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Malachi: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Malachi", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (55, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("sof pasuq: 55/55 verses end with it; no exceptions as in WLC",
          sof_pasuq_missing == 0 and no_sof_expected_found == expected_no_sof == [],
          f"missing {sof_pasuq_missing}; exceptions {no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Malachi 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Malachi)",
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
        check("WLC Mal.xml WLC verses == 55 (3 chapters: 14, 17, 24)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        check("WLC <note> stats: 10 = 0 variant + 4 editorial (exegesis 0; Q 1 · n 1 · p 1 at 1:8, U 1 at 1:9) + 6 KJV",
              (wlc_notes_total, wlc_variant, wlc_editorial, wlc_exegesis, wlc_kjv) == (10, 0, 4, 0, 6),
              f"total {wlc_notes_total} variant {wlc_variant} editorial {wlc_editorial} exegesis {wlc_exegesis} KJV {wlc_kjv}")
        check("WLC KJV cross-reference notes: 6 in Malachi (WLC 3:19..3:24 → KJV:Mal.4.1..4.6)",
              len(kjv_seen) == 6 and sorted(kjv_seen) == [(3, v) for v in range(19, 25)]
              and kjv_seen[(3, 19)] == "KJV:Mal.4.1" and kjv_seen[(3, 24)] == "KJV:Mal.4.6"
              and all(kjv_seen[(3, 18 + k)] == f"KJV:Mal.4.{k}" for k in range(1, 7)),
              str(sorted(kjv_seen.items())))
        check("no mid-verse KJV marker split (all 6 KJV notes are verse-initial in WLC Malachi; 55/55 verses whole)",
              mid_verse_kjv == [] and all(len(t.split("׃")) <= 2 for t in wlc_src.values()),
              str(mid_verse_kjv))
        check("x-pe 3 · x-samekh 4 paragraph markers in used WLC verses",
              (pe_count, samekh_count) == (3, 4), f"{pe_count} / {samekh_count}")
        check("WLC ketiv/qere pairs: 0 used verses / 0 pairs",
              (qere_wlc_verses, qere_wlc_pairs) == (0, 0), f"{qere_wlc_verses} / {qere_wlc_pairs}")
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite MAL rows == 55", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Mal.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover the whole WLC Malachi source (3 chapters) exactly once",
              set(wlc_used) == set(wlc_src),
              f"used {len(set(wlc_used))} vs source {len(wlc_src)}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = set(wlc_src)
            check(f"source Malachi 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Malachi 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Malachi 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_mal = json.dumps(data, ensure_ascii=False)
    check("mal.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_mal and '"badge":"번역본"' not in raw_mal)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_MAL_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("mal.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 4), (1, 6), (1, 8), (1, 13), (2, 1), (2, 5), (2, 17),
        (3, 1), (3, 3), (3, 18), (4, 1), (4, 2), (4, 6),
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
    check("bracketed verses in loaded Malachi chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Malachi chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (4 verses: 1:6 · 1:8 · 1:13 · 3:3)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("comma count total == 4", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma count per verse matches expected (1:6 · 1:8 · 1:13 · 3:3, one each)",
          {r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES} == EXPECTED_COMMA_PER_VERSE,
          str({r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES}))
    check("ellipsis verses in loaded Malachi chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Malachi chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Malachi chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 verses in loaded Malachi chapters (1961): none, matches expected", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")
    check("「-찌-」 verses kept verbatim: 7 verses (1:4 · 1:8 · 2:10 · 2:14 · 2:15 · 2:16 · 3:8)",
          sorted(ref for ref, x in vmap.items() if "찌" in x["ko"]) == [(1, 4), (1, 8), (2, 10), (2, 14), (2, 15), (2, 16), (3, 8)],
          str(sorted(ref for ref, x in vmap.items() if "찌" in x["ko"])))

    check("1:1 Korean text (여호와께서 말라기로 이스라엘에게 말씀하신 경고라)",
          vmap.get((1, 1), {}).get("ko") == '여호와께서 말라기로 이스라엘에게 말씀하신 경고라',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (מַשָּׂ֥א דְבַר־יְהוָ֖ה אֶל־יִשְׂרָאֵ֑ל בְּיַ֖ד מַלְאָכִֽי׃)",
          vmap.get((1, 1), {}).get("he") == 'מַשָּׂ֥א דְבַר־יְהוָ֖ה אֶל־יִשְׂרָאֵ֑ל בְּיַ֖ד מַלְאָכִֽי׃',
          str(vmap.get((1, 1), {}).get("he")))
    # chapter 1: 14 slots; no he_ref; no ketiv/qere; paseq 1 (1:6); comma 3 (1:6·1:8·1:13); maqqef 11/29
    check("chapter 1: 14 slots, he_ref 0, ketiv/qere 0, paseq 1 (1:6), maqqef 11 slots / 29 marks, sof pasuq 14/14, comma 3 (1:6·1:8·1:13)",
          data["chapters"][0]["verse_count"] == 14 and data["chapters"][0]["ko_count"] == 14
          and data["chapters"][0]["he_count"] == 14 and data["chapters"][0]["omitted_ko_verses"] == []
          and not any("he_ref" in x for x in data["chapters"][0]["verses"])
          and not any("qere" in x for x in data["chapters"][0]["verses"])
          and [x["v"] for x in data["chapters"][0]["verses"] if PASEQ in x["he"]] == [6]
          and sum(1 for x in data["chapters"][0]["verses"] if MAQQEF in x["he"]) == 11
          and sum(x["he"].count(MAQQEF) for x in data["chapters"][0]["verses"]) == 29
          and sum(1 for x in data["chapters"][0]["verses"] if ends_with_sof_pasuq(x["he"])) == 14
          and [x["v"] for x in data["chapters"][0]["verses"] if "," in x["ko"]] == [6, 8, 13],
          str([x.get("he_ref") for x in data["chapters"][0]["verses"] if x.get("he_ref")]))
    x16 = vmap.get((1, 6), {})
    check("1:6 comma verbatim (아들은 그 아비를, 종은 그 주인을 공경하나니) — 1 comma; paseq 1 (אָמַ֣ר ׀ יְהוָ֣ה)",
          x16.get("ko") == '내 이름을 멸시하는 제사장들아 나 만군의 여호와가 너희에게 이르기를 아들은 그 아비를, 종은 그 주인을 공경하나니 내가 아비일찐대 나를 공경함이 어디 있느냐 내가 주인일찐대 나를 두려워함이 어디 있느냐 하나 너희는 이르기를 우리가 어떻게 주의 이름을 멸시하였나이까 하는도다'
          and x16.get("ko", "").count(",") == 1
          and x16.get("he", "").count(PASEQ) == 1
          and "אָמַ֣ר ׀ יְהוָ֣ה" in x16.get("he", "")
          and "he_ref" not in x16 and "he_note" not in x16,
          str(x16.get("ko"))[:200])
    x18 = vmap.get((1, 8), {})
    check("1:8 comma verbatim (저는 것, 병든 것으로 드리는 것이) — 1 comma; WLC 1:8 exact (3 editorial notes are not verse text)",
          x18.get("ko") == '만군의 여호와가 이르노라 너희가 눈 먼 희생으로 드리는 것이 어찌 악하지 아니하며 저는 것, 병든 것으로 드리는 것이 어찌 악하지 아니하냐 이제 그것을 너희 총독에게 드려보라 그가 너를 기뻐하겠느냐 너를 가납하겠느냐'
          and x18.get("ko", "").count(",") == 1
          and x18.get("he") == 'וְכִֽי־תַגִּשׁ֨וּן עִוֵּ֤ר לִזְבֹּ֨חַ֙ אֵ֣ין רָ֔ע וְכִ֥י תַגִּ֛ישׁוּ פִּסֵּ֥חַ וְחֹלֶ֖ה אֵ֣ין רָ֑ע הַקְרִיבֵ֨הוּ נָ֜א לְפֶחָתֶ֗ךָ הֲיִּרְצְךָ֙ א֚וֹ הֲיִשָּׂ֣א פָנֶ֔יךָ אָמַ֖ר יְהוָ֥ה צְבָאֽוֹת׃'
          and "he_note" not in x18,
          str(x18.get("ko"))[:200])
    # chapter 2: 17 slots; 1:1 with WLC 2:1..2:17; paseq 4 (2:5·2:11·2:14·2:17); maqqef 14/28; comma 0
    check("chapter 2: 17 slots, 1:1 with WLC 2:1..2:17 (he_ref 0), paseq 4 (2:5·2:11·2:14·2:17), maqqef 14/28, comma 0",
          data["chapters"][1]["verse_count"] == 17 and data["chapters"][1]["ko_count"] == 17
          and data["chapters"][1]["he_count"] == 17 and data["chapters"][1]["omitted_ko_verses"] == []
          and not any("he_ref" in x for x in data["chapters"][1]["verses"])
          and [x["v"] for x in data["chapters"][1]["verses"] if PASEQ in x["he"]] == [5, 11, 14, 17]
          and sum(1 for x in data["chapters"][1]["verses"] if MAQQEF in x["he"]) == 14
          and sum(x["he"].count(MAQQEF) for x in data["chapters"][1]["verses"]) == 28
          and not any("," in x["ko"] for x in data["chapters"][1]["verses"]),
          str([x["v"] for x in data["chapters"][1]["verses"] if PASEQ in x["he"]]))
    x217 = vmap.get((2, 17), {})
    check("2:17 paseq (ט֣וֹב ׀ בְּעֵינֵ֣י יְהוָ֗ה); 2:17 WLC 2:17 exact; no he_ref/he_note",
          x217.get("he") == 'הוֹגַעְתֶּ֤ם יְהוָה֙ בְּדִבְרֵיכֶ֔ם וַאֲמַרְתֶּ֖ם בַּמָּ֣ה הוֹגָ֑עְנוּ בֶּאֱמָרְכֶ֗ם כָּל־עֹ֨שֵׂה רָ֜ע ט֣וֹב ׀ בְּעֵינֵ֣י יְהוָ֗ה וּבָהֶם֙ ה֣וּא חָפֵ֔ץ א֥וֹ אַיֵּ֖ה אֱלֹהֵ֥י הַמִּשְׁפָּֽט׃'
          and x217.get("he", "").count(PASEQ) == 1
          and "he_ref" not in x217 and "he_note" not in x217,
          str(x217.get("he"))[:200])
    # chapter 3: 18 slots (WLC 3:1..3:18); paseq 2 (3:1·3:5); maqqef 13/28; comma 1 (3:3)
    check("chapter 3: 18 slots (WLC 3:1..3:18), he_ref 0, paseq 2 (3:1·3:5), maqqef 13/28, comma 1 (3:3)",
          data["chapters"][2]["verse_count"] == 18 and data["chapters"][2]["ko_count"] == 18
          and data["chapters"][2]["he_count"] == 18 and data["chapters"][2]["omitted_ko_verses"] == []
          and not any("he_ref" in x for x in data["chapters"][2]["verses"])
          and [x["v"] for x in data["chapters"][2]["verses"] if PASEQ in x["he"]] == [1, 5]
          and sum(1 for x in data["chapters"][2]["verses"] if MAQQEF in x["he"]) == 13
          and sum(x["he"].count(MAQQEF) for x in data["chapters"][2]["verses"]) == 28
          and [x["v"] for x in data["chapters"][2]["verses"] if "," in x["ko"]] == [3],
          str([x["v"] for x in data["chapters"][2]["verses"] if PASEQ in x["he"]]))
    x33 = vmap.get((3, 3), {})
    check("3:3 comma verbatim (금, 은 같이 그들을 연단하리니) — 1 comma",
          x33.get("ko") == '그가 은을 연단하여 깨끗케 하는 자 같이 앉아서 레위 자손을 깨끗케 하되 금, 은 같이 그들을 연단하리니 그들이 의로운 제물을 나 여호와께 드릴 것이라' and x33.get("ko", "").count(",") == 1,
          str(x33.get("ko"))[:200])
    x318 = vmap.get((3, 18), {})
    check("3:18 = WLC 3:18 (last 1:1 slot; no he_ref/he_note; sof pasuq)",
          "he_ref" not in x318 and "he_note" not in x318 and ends_with_sof_pasuq(x318.get("he", "")),
          str(x318)[:200])
    # chapter 4: 6 slots; all 6 he_ref 4:1..4:6 = WLC 3:19..3:24; paseq 0; maqqef 4/12; comma 0
    check("chapter 4: 6 slots, all 6 he_ref → WLC 3:19..3:24 (unique), paseq 0, maqqef 4/12, comma 0, ketiv/qere 0",
          data["chapters"][3]["verse_count"] == 6 and data["chapters"][3]["ko_count"] == 6
          and data["chapters"][3]["he_count"] == 6 and data["chapters"][3]["omitted_ko_verses"] == []
          and [(x["v"], x.get("he_ref")) for x in data["chapters"][3]["verses"]]
          == [(v, f"3:{18 + v}") for v in range(1, 7)]
          and not any(PASEQ in x["he"] for x in data["chapters"][3]["verses"])
          and sum(1 for x in data["chapters"][3]["verses"] if MAQQEF in x["he"]) == 4
          and sum(x["he"].count(MAQQEF) for x in data["chapters"][3]["verses"]) == 12
          and not any("," in x["ko"] for x in data["chapters"][3]["verses"])
          and not any("qere" in x for x in data["chapters"][3]["verses"]),
          str([(x["v"], x.get("he_ref")) for x in data["chapters"][3]["verses"]]))
    x41 = vmap.get((4, 1), {})
    check("4:1 = WLC 3:19 (he_ref 3:19, he_note 절 번호 차이, KO/HE exact, sof pasuq)",
          x41.get("he_ref") == "3:19"
          and x41.get("he_note") == "절 번호 차이: 개역한글 4:1 = 히브리어 WLC 3:19 — 히브리어 본문 칸에는 WLC 3:19 절 본문을 실었습니다."
          and x41.get("ko") == '만군의 여호와가 이르노라 보라 극렬한 풀무불 같은 날이 이르리니 교만한 자와 악을 행하는 자는 다 초개 같을 것이라 그 이르는 날이 그들을 살라 그 뿌리와 가지를 남기지 아니할 것이로되'
          and x41.get("he") == 'כִּֽי־הִנֵּ֤ה הַיּוֹם֙ בָּ֔א בֹּעֵ֖ר כַּתַּנּ֑וּר וְהָי֨וּ כָל־זֵדִ֜ים וְכָל־עֹשֵׂ֤ה רִשְׁעָה֙ קַ֔שׁ וְלִהַ֨ט אֹתָ֜ם הַיּ֣וֹם הַבָּ֗א אָמַר֙ יְהוָ֣ה צְבָא֔וֹת אֲשֶׁ֛ר לֹא־יַעֲזֹ֥ב לָהֶ֖ם שֹׁ֥רֶשׁ וְעָנָֽף׃'
          and ends_with_sof_pasuq(x41.get("he", "")),
          str(x41)[:300])
    x42 = vmap.get((4, 2), {})
    check("4:2 = WLC 3:20 (he_ref 3:20, he_note exact, ko verbatim)",
          x42.get("he_ref") == "3:20"
          and x42.get("he_note") == "절 번호 차이: 개역한글 4:2 = 히브리어 WLC 3:20 — 히브리어 본문 칸에는 WLC 3:20 절 본문을 실었습니다."
          and x42.get("ko") == '내 이름을 경외하는 너희에게는 의로운 해가 떠올라서 치료하는 광선을 발하리니 너희가 나가서 외양간에서 나온 송아지 같이 뛰리라'
          and x42.get("he") == 'וְזָרְחָ֨ה לָכֶ֜ם יִרְאֵ֤י שְׁמִי֙ שֶׁ֣מֶשׁ צְדָקָ֔ה וּמַרְפֵּ֖א בִּכְנָפֶ֑יהָ וִֽיצָאתֶ֥ם וּפִשְׁתֶּ֖ם כְּעֶגְלֵ֥י מַרְבֵּֽק׃',
          str(x42)[:300])
    x46 = vmap.get((4, 6), {})
    check("4:6 = WLC 3:24 = last verse of Malachi (and the Bible) — he_ref 3:24, he_note 절 번호 차이, KO/HE exact, sof pasuq",
          x46.get("he_ref") == "3:24"
          and x46.get("he_note") == "절 번호 차이: 개역한글 4:6 = 히브리어 WLC 3:24 — 히브리어 본문 칸에는 WLC 3:24 절 본문을 실었습니다."
          and x46.get("ko") == '그가 아비의 마음을 자녀에게로 돌이키게 하고 자녀들의 마음을 그들의 아비에게로 돌이키게 하리라 돌이키지 아니하면 두렵건대 내가 와서 저주로 그 땅을 칠까 하노라 하시니라'
          and x46.get("he") == 'וְהֵשִׁ֤יב לֵב־אָבוֹת֙ עַל־בָּנִ֔ים וְלֵ֥ב בָּנִ֖ים עַל־אֲבוֹתָ֑ם פֶּן־אָב֕וֹא וְהִכֵּיתִ֥י אֶת־הָאָ֖רֶץ חֵֽרֶם׃'
          and ends_with_sof_pasuq(x46.get("he", "")),
          str(x46)[:300])
    check("paseq verses: 7 slots / 7 marks, exact slots expected",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"]) == EXPECTED_PASEQ_SLOTS
          and sum(x["he"].count(PASEQ) for x in vmap.values()) == 7,
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check("complete state: 4/4 chapters, is_partial false, total_chapters 4 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 4 and data["book"]["total_chapters"] == 4
          and mal_entries and mal_entries[0].get("is_partial") is False
          and mal_entries[0].get("chapters") == 4,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..4: 14, 17, 18, 6 verse slots (55; KRV 55)",
          [c["verse_count"] for c in data["chapters"]] == [14, 17, 18, 6]
          and [c["ko_count"] for c in data["chapters"]] == [14, 17, 18, 6]
          and sum(c["verse_count"] for c in data["chapters"]) == 55
          and sum(c["ko_count"] for c in data["chapters"]) == 55,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..4: he_count 14, 17, 18, 6 (55; WLC 55 verses mapped by slot — slot 4 = WLC 3:19..3:24)",
          [c["he_count"] for c in data["chapters"]] == [14, 17, 18, 6]
          and sum(c["he_count"] for c in data["chapters"]) == 55,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 55/55 Hebrew slots end with sof pasuq · paseq 7 slots (7 marks) · maqqef 42 slots (97 marks)",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 55
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 7
          and sum(x["he"].count(PASEQ) for c in data["chapters"] for x in c["verses"]) == 7
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 42
          and sum(x["he"].count(MAQQEF) for c in data["chapters"] for x in c["verses"]) == 97,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..4 = 1, 4, 2, 0 (7) · maqqef = 11, 14, 13, 4 (42)",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == EXPECTED_PASEQ_BY_CHAPTER
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == EXPECTED_MAQQEF_BY_CHAPTER,
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("paseq marks by chapter = 1, 4, 2, 0 (7) · maqqef marks = 29, 28, 28, 12 (97)",
          [sum(x["he"].count(PASEQ) for x in c["verses"]) for c in data["chapters"]] == [1, 4, 2, 0]
          and [sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]] == [29, 28, 28, 12],
          str([sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]]))
    check("whole book totals: 55 slots · 55 KRV · 55 WLC · ko_omitted 0 · he_omitted 0 · sof pasuq exceptions 0",
          total_slots == 55 and total_ko == 55 and total_he == 55 and omitted_found == []
          and sof_pasuq_missing == 0 and len(no_sof_expected_found) == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Malachi 1..4 = 0 verses / 0 pairs",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x) == []
          and EXPECTED_QERE == {} and EXPECTED_KETIV_ONLY == {}
          and not any("ketiv" in x or "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x or "qere" in x]))
    check("he_note present only at the 6 verse-number difference slots (he_ref, 4:1..4:6), none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(EXPECTED_HE_REF.keys())
          and len(EXPECTED_HE_REF) == 6,
          str(sorted(ref for ref, x in vmap.items() if "he_note" in x)))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Malachi 1..4 = 6 (4:1..4:6 = WLC 3:19..3:24)",
          he_ref_in_data == sorted(EXPECTED_HE_REF.keys()) and len(he_ref_in_data) == 6
          and [vmap[r]["he_ref"] for r in [(4, 1), (4, 2), (4, 5), (4, 6)]] == ["3:19", "3:20", "3:23", "3:24"],
          f"{len(he_ref_in_data)} / {[vmap[r].get('he_ref') for r in he_ref_in_data[:3]]}…")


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
