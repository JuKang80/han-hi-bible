"""Integrity audit for the Zechariah data (data/books/zec.json).

Zechariah is a 14-chapter Old Testament book added in one complete batch
(chapters 1..14, 211 verse slots — 개역한글 211 · WLC 211, is_partial false,
total_chapters 14; the thirty-eighth OT book, placed after HAG, before the
New Testament entries — 66 entries = OT 39 + NT 27). Zechariah is entirely Hebrew
(no Aramaic section, no aramaic_span metadata).

Checks (exit non-zero on any failure):
  1. index.json ZEC entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 14, total_chapters 14, is_partial
     false, verse_slots 211) + zec.json structure, chapters 1..14, contiguous
     verse numbers; GEN .. HAG (first thirty-seven OT books) unchanged, ZEC
     thirty-eighth (index 37, after HAG, before the New Testament); the 27 NT
     entries (MAT .. REV) present, in order and untouched; index has 66 book
     entries (39 OT + 27 NT) and no partial book.
  2. No "undefined"/"null"/"empty-string leaks" (no aramaic_span key either);
     no ko_omitted and no he_omitted verse anywhere in Zechariah (both sources have
     all 211 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks; WLC sof pasuq 211/211 (no exception); no reversed nun (U+05C6);
     no puncta extraordinaria (U+05C4/U+05C5); no large/small/suspended letter.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 211 Zechariah rows (no ko omission).
  5. Hebrew (WLC) text is verbatim identical to the reading text parsed from
     the pinned WLC Zech.xml (openscriptures/morphhb, when --wlc is given) —
     versification-aware slot mapping (see 10). Every WLC verse is used exactly
     once (211).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (211 WLC verses / 211 KRV rows · 211
     slots, 14 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: commas in 17 verses
     / 22 marks (1:4 · 1:6 · 1:13 · 4:7 · 6:2 ×2 · 6:3 · 7:5 · 8:7 · 8:13 ×2 ·
     9:3 · 9:7 · 10:4 ×3 · 11:9 ×2 · 11:17 · 13:7 · 14:4 · 14:8); no parentheses,
     no square bracket, no period, no 낫표, no ellipsis and no 셀라.
  9. Ketiv/qere: 6 verses / 6 pairs — 1:4 · 1:16 · 4:2 · 11:2 · 14:2 · 14:6
     (reading text carries the qere; no qere-only and no ketiv-only verse).
 10. Versification: 17 he_ref slots — 1:18..1:21 = WLC 2:1..2:4 and
     2:1..2:13 = WLC 2:5..2:17 (WLC KJV cross-reference notes 17, all in
     WLC chapter 2: KJV:Zech.1.18..1.21 at 2:1..2:4, KJV:Zech.2.1..2.13 at
     2:5..2:17); slots 1:1..1:17 and 3:1..14:21 are 1:1. No merged or split
     verse.
 11. Special marks (WLC 4.20 Zechariah 1:1..14:21, slot chapters 1..14):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5);
     - no large/small/suspended letters anywhere in Zechariah;
     - paseq 17 slots / 18 marks (14:12 ×2; slot chapters 3, 0, 2, 1, 0, 1, 0,
       1, 0, 1, 1, 1, 3, 3 · marks 3, 0, 2, 1, 0, 1, 0, 1, 0, 1, 1, 1, 3, 4);
     - maqqef 171 slots / 400 marks (slot chapters 18, 12, 8, 14, 7, 11, 12,
       16, 14, 8, 14, 11, 6, 20 · marks 44, 19, 21, 26, 18, 24, 25, 38, 26, 17,
       32, 37, 17, 56);
     - x-pe 10 and x-samekh 27 are paragraph markers (not verse text, skipped);
     - WLC <note> 43 = 6 variant + 20 editorial (U 8 · Q 3 · C 2 · n 2 · q 1 ·
       p 1 · V 1 · v 1 · exegesis 1 at 2:13) + 17 KJV notes.

Usage:
  python3 scripts/verify_zec_data.py \\
      --data data/books/zec.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Zech.xml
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
EXPECTED_WLC_ZEC_SHA256 = "2e287c8d0e0abd3bf601eb8ef9b4ee6ca3ae12cf36c0ed1612a7dcca54a2e777"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 211
EXPECTED_KRV_VERSES = 211
TOTAL_CHAPTERS = 14
BATCH_CHAPTERS = 14
BATCH_BOUNDARIES = (14,)
# WLC Zech.xml chapter verse counts (WLC numbering, 14 chapters, 211 verses total):
# WLC ch1 = 17, ch2 = 17 (1..2 boundary shift vs 개역한글 21, 13).
EXPECTED_CHAPTER_VERSE_COUNTS = [17, 17, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]
WLC_CHAPTERS = 14
# KRV 1961 chapter verse counts (pinned sqlite, 211 rows, KJV numbering).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]

# WLC 4.20 verses (WLC numbering) with no sof pasuq in the source: none (211/211).
EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Zechariah has a 1..2 chapter boundary shift vs WLC 4.20 Zech.xml
    (WLC KJV cross-reference notes 17, all in WLC chapter 2):
      1:18..1:21 → WLC 2:1..2:4  (KJV:Zech.1.18..1.21)
      2:1..2:13  → WLC 2:5..2:17 (KJV:Zech.2.1..2.13)
    All other slots (1:1..1:17, 3:1..14:21) are 1:1.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 1 and 18 <= v <= 21:
        return ((2, v - 17),)
    if ch == 2:
        return ((2, v + 4),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): 17 slots (1:18..1:21, 2:1..2:13).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere in Zechariah 1..14 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. Whole book: 6 verses / 6 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 4): [("ומעליליכם", "וּמַֽעֲלְלֵיכֶ֖ם")],
    (1, 16): [("וקוה", "וְקָ֥ו")],
    (4, 2): [("ויאמר", "וָאֹמַ֡ר")],
    (11, 2): [("הבצור", "הַבָּצִֽיר")],
    (14, 2): [("תשגלנה", "תִּשָּׁכַ֑בְנָה")],
    (14, 6): [("יקפאון", "וְקִפָּאֽוֹן")],
}
# Verses with a qere reading and no ketiv word: none in Zechariah.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Zechariah.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 4), (1, 6), (1, 13), (4, 7), (6, 2), (6, 3), (7, 5), (8, 7), (8, 13),
    (9, 3), (9, 7), (10, 4), (11, 9), (11, 17), (13, 7), (14, 4), (14, 8),
]
EXPECTED_COMMA_MARKS = 22
EXPECTED_COMMA_PER_VERSE: dict[tuple[int, int], int] = {
    (1, 4): 1, (1, 6): 1, (1, 13): 1, (4, 7): 1, (6, 2): 2, (6, 3): 1,
    (7, 5): 1, (8, 7): 1, (8, 13): 2, (9, 3): 1, (9, 7): 1, (10, 4): 3,
    (11, 9): 2, (11, 17): 1, (13, 7): 1, (14, 4): 1, (14, 8): 1,
}
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (slot chapters 1..14, data).
EXPECTED_PASEQ_BY_CHAPTER = [3, 0, 2, 1, 0, 1, 0, 1, 0, 1, 1, 1, 3, 3]
EXPECTED_MAQQEF_BY_CHAPTER = [18, 12, 8, 14, 7, 11, 12, 16, 14, 8, 14, 11, 6, 20]
EXPECTED_PASEQ_MARKS = 18
EXPECTED_MAQQEF_MARKS = 400
EXPECTED_PASEQ_SLOTS: list[tuple[int, int]] = [
    (1, 6), (1, 8), (1, 17), (3, 8), (3, 9), (4, 2), (6, 15), (8, 17),
    (10, 6), (11, 12), (12, 10), (13, 2), (13, 4), (13, 9), (14, 2), (14, 8), (14, 12),
]

# The 37 OT entries before Zechariah (GEN .. HAG), unchanged — GEN..ZEP from origin/main,
# HAG as merged in PR #123. ZEC is the thirty-eighth (index 37).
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

    Zechariah has no qere-only and no ketiv-only verse; editorial notes and
    KJV cross-reference notes (KJV:Zech.x.y) are not verse text.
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
    ap.add_argument("--data", default="data/books/zec.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Zech.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Zechariah
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Zechariah
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    zec_entries = [b for b in entries if b.get("code") == "ZEC" or b.get("slug") == "zec"]
    check("index has exactly one ZEC entry", len(zec_entries) == 1, str(len(zec_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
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
    check("ZEC is the thirty-eighth entry (after HAG, before NT)",
          len(entries) > 37 and entries[37] == EXPECTED_ZEC_ENTRY,
          str(entries[37]) if len(entries) > 37 else None)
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
    if zec_entries:
        entry = zec_entries[0]
        check("index ZEC path", entry.get("path") == "data/books/zec.json")
        check("index ZEC slug", entry.get("slug") == "zec")
        check("index ZEC name", entry.get("name") == "스가랴")
        check("index ZEC name_en", entry.get("name_en") == "Zechariah")
        check("index ZEC testament OT", entry.get("testament") == "OT")
        check("index ZEC chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index ZEC total_chapters == 14", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index ZEC is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index ZEC editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index ZEC he_is_translation = false", entry.get("he_is_translation") is False)
        check("index ZEC verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index ZEC ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index ZEC he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index ZEC entry equals expected (complete 14 chapters, 211 slots, 211 he)", entry == EXPECTED_ZEC_ENTRY, str(entry))
    check("index has no partial book (66/66 complete: 39 OT is_partial false + 27 NT without is_partial)",
          all(b.get("is_partial") is False for b in entries if b.get("testament") == "OT")
          and all("is_partial" not in b for b in entries if b.get("testament") == "NT"),
          str([b.get("code") for b in entries if b.get("is_partial")]))

    check("book code ZEC", data["book"]["code"] == "ZEC")
    check("book slug zec", data["book"]["slug"] == "zec")
    check("book name 스가랴", data["book"]["name"] == "스가랴")
    check("book name_en Zechariah", data["book"].get("name_en") == "Zechariah")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 14", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (14 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (14/14 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")
    check("book has no aramaic_span (Zechariah is entirely Hebrew)",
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='ZEC'"):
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
        check("WLC Zech.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_ZEC_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Zech"]', OSIS_NS)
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
    check("verse-number difference verses (he_ref + he_note): 17 in Zechariah (1:18..1:21 = WLC 2:1..2:4; 2:1..2:13 = WLC 2:5..2:17)",
          sorted(he_ref_found) == expected_refs and len(expected_refs) == 17
          and sorted(expected_refs) == [(1, v) for v in range(18, 22)] + [(2, v) for v in range(1, 14)],
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("he_ref only at the 17 shifted slots (1:18..1:21 → 2:1..2:4; 2:1..2:13 → 2:5..2:17); other 194 slots 1:1",
          sorted(k for ch in data["chapters"] for x in ch["verses"] if "he_ref" in x
                 for k in [(ch["chapter"], x["v"])]) == sorted(expected_refs),
          str(sorted(he_ref_found)[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Zechariah: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("no he_omitted anywhere in Zechariah", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters (211, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("sof pasuq: 211/211 verses end with it; no exceptions as in WLC",
          sof_pasuq_missing == 0 and no_sof_expected_found == expected_no_sof == [],
          f"missing {sof_pasuq_missing}; exceptions {no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Zechariah 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Zechariah)",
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
        check("WLC Zech.xml WLC verses == 211 (14 chapters: 17, 17, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        check("WLC <note> stats: 43 = 6 variant + 20 editorial (exegesis 1 at 2:13) + 17 KJV",
              (wlc_notes_total, wlc_variant, wlc_editorial, wlc_exegesis, wlc_kjv) == (43, 6, 20, 1, 17),
              f"total {wlc_notes_total} variant {wlc_variant} editorial {wlc_editorial} exegesis {wlc_exegesis} KJV {wlc_kjv}")
        check("WLC KJV cross-reference notes: 17 in Zechariah (WLC 2:1..2:4 → KJV:Zech.1.18..1.21; WLC 2:5..2:17 → KJV:Zech.2.1..2.13)",
              len(kjv_seen) == 17 and sorted(kjv_seen) == [(2, v) for v in range(1, 18)]
              and kjv_seen[(2, 1)] == "KJV:Zech.1.18" and kjv_seen[(2, 4)] == "KJV:Zech.1.21"
              and kjv_seen[(2, 5)] == "KJV:Zech.2.1" and kjv_seen[(2, 17)] == "KJV:Zech.2.13",
              str(sorted(kjv_seen.items())[:3]) + " … " + str(sorted(kjv_seen.items())[-2:]))
        check("no mid-verse KJV marker split (all 17 KJV notes are verse-initial in WLC Zechariah; 211/211 verses whole)",
              mid_verse_kjv == [] and all(len(t.split("׃")) <= 2 for t in wlc_src.values()),
              str(mid_verse_kjv))
        check("x-pe 10 · x-samekh 27 paragraph markers in used WLC verses",
              (pe_count, samekh_count) == (10, 27), f"{pe_count} / {samekh_count}")
        check("WLC ketiv/qere pairs: 6 used verses / 6 pairs",
              (qere_wlc_verses, qere_wlc_pairs) == (6, 6), f"{qere_wlc_verses} / {qere_wlc_pairs}")
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite ZEC rows == 211", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Zech.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (versification-aware mapping, chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover the whole WLC Zechariah source (chapters 1..14) exactly once",
              set(wlc_used) == set(wlc_src),
              f"used {len(set(wlc_used))} vs source {len(wlc_src)}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = set(wlc_src)
            check(f"source Zechariah 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Zechariah 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Zechariah 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_zec = json.dumps(data, ensure_ascii=False)
    check("zec.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_zec and '"badge":"번역본"' not in raw_zec)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_ZEC_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("zec.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 4), (1, 16), (1, 18), (1, 21), (2, 1), (2, 13), (4, 2), (4, 7),
        (10, 4), (11, 2), (14, 2), (14, 6), (14, 12), (14, 21),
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
    check("bracketed verses in loaded Zechariah chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Zechariah chapters (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (17 verses: 1:4·1:6·1:13·4:7·6:2·6:3·7:5·8:7·8:13·9:3·9:7·10:4·11:9·11:17·13:7·14:4·14:8)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("comma count total == 22", sum(x.get("ko", "").count(",") for x in vmap.values()) == EXPECTED_COMMA_MARKS,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check("comma count per verse matches expected (6:2 ×2 · 8:13 ×2 · 10:4 ×3 · 11:9 ×2, others ×1)",
          {r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES} == EXPECTED_COMMA_PER_VERSE,
          str({r: vmap[r]["ko"].count(",") for r in EXPECTED_COMMA_VERSES}))
    check("ellipsis verses in loaded Zechariah chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Zechariah chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Zechariah chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check("셀라 verses in loaded Zechariah chapters (1961): none, matches expected", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (다리오왕 이년 팔월에 여호와의 말씀이 잇도의 손자 베레갸의 아들 선지자 스가랴에게 임하니라 가라사대)",
          vmap.get((1, 1), {}).get("ko") == '다리오왕 이년 팔월에 여호와의 말씀이 잇도의 손자 베레갸의 아들 선지자 스가랴에게 임하니라 가라사대',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (בַּחֹ֨דֶשׁ֙ הַשְּׁמִינִ֔י בִּשְׁנַ֥ת שְׁתַּ֖יִם לְדָרְיָ֑וֶשׁ …)",
          vmap.get((1, 1), {}).get("he") == 'בַּחֹ֨דֶשׁ֙ הַשְּׁמִינִ֔י בִּשְׁנַ֥ת שְׁתַּ֖יִם לְדָרְיָ֑וֶשׁ הָיָ֣ה דְבַר־יְהוָ֗ה אֶל־זְכַרְיָה֙ בֶּן־בֶּ֣רֶכְיָ֔ה בֶּן־עִדּ֥וֹ הַנָּבִ֖יא לֵאמֹֽר׃',
          str(vmap.get((1, 1), {}).get("he")))
    # chapter 1: 21 slots; he_ref 1:18..1:21 → WLC 2:1..2:4; ketiv/qere 1:4·1:16; paseq 3 (1:6·1:8·1:17)
    check("chapter 1: 21 slots, he_ref only 1:18..1:21 → WLC 2:1..2:4 (4 slots), ketiv/qere 1:4·1:16 (2 slots)",
          data["chapters"][0]["verse_count"] == 21 and data["chapters"][0]["ko_count"] == 21
          and data["chapters"][0]["he_count"] == 21 and data["chapters"][0]["omitted_ko_verses"] == []
          and [(x["v"], x.get("he_ref")) for x in data["chapters"][0]["verses"] if x.get("he_ref")]
          == [(18, "2:1"), (19, "2:2"), (20, "2:3"), (21, "2:4")]
          and [x["v"] for x in data["chapters"][0]["verses"] if "qere" in x] == [4, 16]
          and [x["v"] for x in data["chapters"][0]["verses"] if x.get("he_ref")][0] == 18,
          str([(x["v"], x.get("he_ref")) for x in data["chapters"][0]["verses"] if x.get("he_ref")]))
    x118 = vmap.get((1, 18), {})
    check("1:18 = WLC 2:1 (he_ref 2:1, he_note 절 번호 차이, WLC text וָאֶשָּׂ֥א … אַרְבַּ֥ע קְרָנֽוֹת׃)",
          x118.get("he_ref") == "2:1"
          and x118.get("he_note") == "절 번호 차이: 개역한글 1:18 = 히브리어 WLC 2:1 — 히브리어 본문 칸에는 WLC 2:1 절 본문을 실었습니다."
          and x118.get("ko") == '내가 눈을 들어 본즉 네 뿔이 보이기로'
          and x118.get("he") == 'וָאֶשָּׂ֥א אֶת־עֵינַ֖י וָאֵ֑רֶא וְהִנֵּ֖ה אַרְבַּ֥ע קְרָנֽוֹת׃'
          and ends_with_sof_pasuq(x118.get("he", "")),
          str(x118)[:300])
    x14 = vmap.get((1, 4), {})
    check("1:4 ketiv/qere (ומעליליכם → וּמַֽעֲלְלֵיכֶ֖ם) — qere in he, ketiv/qere fields + he_note, no he_ref",
          x14.get("ketiv") == "ומעליליכם" and x14.get("qere") == "וּמַֽעֲלְלֵיכֶ֖ם"
          and "וּמַֽעֲלְלֵיכֶ֖ם" in x14.get("he", "") and "ומעליליכם" not in x14.get("he", "").replace("וּמַֽעֲלְלֵיכֶ֖ם", "")
          and "케티브/케레" in x14.get("he_note", "")
          and "쓰인 말(케티브) ומעליליכם" in x14.get("he_note", "")
          and "읽는 말(케레) וּמַֽעֲלְלֵיכֶ֖ם" in x14.get("he_note", "")
          and "he_ref" not in x14
          and x14.get("ko") == '너희 열조를 본받지 말라 옛적 선지자들이 그들에게 외쳐 가로되 만군의 여호와께서 말씀하시기를 너희가 악한 길, 악한 행실을 떠나서 돌아오라 하셨다 하나 그들이 듣지 않고 내게 귀를 기울이지 아니하였느니라 나 여호와의 말이니라'
          and x14.get("ko", "").count(",") == 1,
          str(x14)[:400])
    x116 = vmap.get((1, 16), {})
    check("1:16 ketiv/qere (וקוה → וְקָ֥ו) — qere in he, ketiv/qere fields + he_note, no he_ref",
          x116.get("ketiv") == "וקוה" and x116.get("qere") == "וְקָ֥ו"
          and "וְקָ֥ו" in x116.get("he", "") and "he_ref" not in x116
          and "케티브/케레" in x116.get("he_note", ""),
          str(x116)[:300])
    # chapter 2: 13 slots; all 13 he_ref 2:1..2:13 → WLC 2:5..2:17; no ketiv; no paseq
    check("chapter 2: 13 slots, all 13 he_ref → WLC 2:5..2:17, ketiv/qere 0, paseq 0",
          data["chapters"][1]["verse_count"] == 13 and data["chapters"][1]["ko_count"] == 13
          and data["chapters"][1]["he_count"] == 13 and data["chapters"][1]["omitted_ko_verses"] == []
          and [(x["v"], x.get("he_ref")) for x in data["chapters"][1]["verses"]]
          == [(v, f"2:{v + 4}") for v in range(1, 14)]
          and not any("qere" in x for x in data["chapters"][1]["verses"])
          and not any(PASEQ in x["he"] for x in data["chapters"][1]["verses"]),
          str([x.get("he_ref") for x in data["chapters"][1]["verses"]][:3]))
    x21 = vmap.get((2, 1), {})
    x213 = vmap.get((2, 13), {})
    check("2:1 = WLC 2:5 · 2:13 = WLC 2:17 — he_ref/he_note exact, WLC text exact (2:13 ends with … מִמְּע֥וֹן קָדְשֽׁוֹ׃)",
          x21.get("he_ref") == "2:5" and x21.get("he") == 'וָאֶשָּׂ֥א עֵינַ֛י וָאֵ֖רֶא וְהִנֵּה־אִ֑ישׁ וּבְיָד֖וֹ חֶ֥בֶל מִדָּֽה׃'
          and x21.get("he_note") == "절 번호 차이: 개역한글 2:1 = 히브리어 WLC 2:5 — 히브리어 본문 칸에는 WLC 2:5 절 본문을 실었습니다."
          and x213.get("he_ref") == "2:17"
          and x213.get("he") == 'הַ֥ס כָּל־בָּשָׂ֖ר מִפְּנֵ֣י יְהוָ֑ה כִּ֥י נֵע֖וֹר מִמְּע֥וֹן קָדְשֽׁוֹ׃'
          and x213.get("he_note") == "절 번호 차이: 개역한글 2:13 = 히브리어 WLC 2:17 — 히브리어 본문 칸에는 WLC 2:17 절 본문을 실었습니다."
          and x213.get("ko") == '무릇 혈기 있는 자들이 여호와 앞에서 잠잠할 것은 여호와께서 그 성소에서 일어나심이니라 하라 하더라',
          str(x213)[:300])
    # remaining ketiv/qere slots
    for ref, kv, qv in [
        ((4, 2), "ויאמר", "וָאֹמַ֡ר"),
        ((11, 2), "הבצור", "הַבָּצִֽיר"),
        ((14, 2), "תשגלנה", "תִּשָּׁכַ֑בְנָה"),
        ((14, 6), "יקפאון", "וְקִפָּאֽוֹן"),
    ]:
        xr = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} ketiv/qere ({kv} → {qv}) — qere in he, ketiv/qere fields + he_note, no he_ref",
              xr.get("ketiv") == kv and xr.get("qere") == qv
              and qv in xr.get("he", "") and "he_ref" not in xr
              and "케티브/케레" in xr.get("he_note", ""),
              str(xr)[:250])
    x47 = vmap.get((4, 7), {})
    check("4:7 comma verbatim (은총, 은총이 그에게 있을찌어다) — 1 comma",
          x47.get("ko") == '큰 산아 네가 무엇이냐 네가 스룹바벨 앞에서 평지가 되리라 그가 머릿돌을 내어 놓을 때에 무리가 외치기를 은총, 은총이 그에게 있을찌어다 하리라 하셨고'
          and x47.get("ko", "").count(",") == 1,
          str(x47.get("ko"))[:250])
    x104 = vmap.get((10, 4), {})
    check("10:4 three commas verbatim (모퉁이 돌이 그에게로서, 말뚝이 그에게로서, 싸우는 활이 그에게로서, 권세 잡은 자가 …) — 3 commas",
          x104.get("ko") == '모퉁이 돌이 그에게로서, 말뚝이 그에게로서, 싸우는 활이 그에게로서, 권세 잡은 자가 다 일제히 그에게로서 나와서'
          and x104.get("ko", "").count(",") == 3,
          str(x104.get("ko"))[:250])
    x1412 = vmap.get((14, 12), {})
    check("14:12 paseq ×2 slot (וְזֹ֣את ׀ תִּֽהְיֶ֣ה / הָמֵ֣ק ׀ בְּשָׂר֗וֹ)",
          x1412.get("he", "").count(PASEQ) == 2
          and "וְזֹ֣את ׀ תִּֽהְיֶ֣ה" in x1412.get("he", "")
          and "הָמֵ֣ק ׀ בְּשָׂר֗וֹ" in x1412.get("he", ""),
          str(x1412.get("he"))[:200])
    x1421 = vmap.get((14, 21), {})
    check("14:21 = last verse of Zechariah (1:1 with WLC 14:21; ends with sof pasuq; … וְלֹא־יִהְיֶ֨ה כְנַעֲנִ֥י ע֛וֹד …)",
          x1421.get("ko") == '예루살렘과 유다의 모든 솥이 만군의 여호와의 성물이 될 것인즉 제사 드리는 자가 와서 이 솥을 취하여 그 가운데 고기를 삶으리라 그 날에는 만군의 여호와의 전에 가나안 사람이 다시 있지 아니하리라'
          and x1421.get("he") == 'וְ֠הָיָה כָּל־סִ֨יר בִּירוּשָׁלִַ֜ם וּבִֽיהוּדָ֗ה קֹ֚דֶשׁ לַיהוָ֣ה צְבָא֔וֹת וּבָ֨אוּ֙ כָּל־הַזֹּ֣בְחִ֔ים וְלָקְח֥וּ מֵהֶ֖ם וּבִשְּׁל֣וּ בָהֶ֑ם וְלֹא־יִהְיֶ֨ה כְנַעֲנִ֥י ע֛וֹד בְּבֵית־יְהוָ֥ה צְבָא֖וֹת בַּיּ֥וֹם הַהֽוּא׃'
          and "he_ref" not in x1421 and ends_with_sof_pasuq(x1421.get("he", "")),
          str(x1421)[:300])
    check("paseq verses: 17 slots / 18 marks, exact slots expected",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"]) == EXPECTED_PASEQ_SLOTS
          and sum(x["he"].count(PASEQ) for x in vmap.values()) == 18,
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check("complete state: 14/14 chapters, is_partial false, total_chapters 14 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 14 and data["book"]["total_chapters"] == 14
          and zec_entries and zec_entries[0].get("is_partial") is False
          and zec_entries[0].get("chapters") == 14,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..14: 21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21 verse slots (211; KRV 211)",
          [c["verse_count"] for c in data["chapters"]] == [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]
          and [c["ko_count"] for c in data["chapters"]] == [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]
          and sum(c["verse_count"] for c in data["chapters"]) == 211
          and sum(c["ko_count"] for c in data["chapters"]) == 211,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..14: he_count 21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21 (211; WLC 211 verses mapped by slot)",
          [c["he_count"] for c in data["chapters"]] == [21, 13, 10, 14, 11, 15, 14, 23, 17, 12, 17, 14, 9, 21]
          and sum(c["he_count"] for c in data["chapters"]) == 211,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 211/211 Hebrew slots end with sof pasuq · paseq 17 slots (18 marks) · maqqef 171 slots (400 marks)",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 211
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 17
          and sum(x["he"].count(PASEQ) for c in data["chapters"] for x in c["verses"]) == 18
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 171
          and sum(x["he"].count(MAQQEF) for c in data["chapters"] for x in c["verses"]) == 400,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..14 = 3, 0, 2, 1, 0, 1, 0, 1, 0, 1, 1, 1, 3, 3 (17) · maqqef = 18, 12, 8, 14, 7, 11, 12, 16, 14, 8, 14, 11, 6, 20 (171)",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == EXPECTED_PASEQ_BY_CHAPTER
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == EXPECTED_MAQQEF_BY_CHAPTER,
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("paseq marks by chapter = 3, 0, 2, 1, 0, 1, 0, 1, 0, 1, 1, 1, 3, 4 (18) · maqqef marks = 44, 19, 21, 26, 18, 24, 25, 38, 26, 17, 32, 37, 17, 56 (400)",
          [sum(x["he"].count(PASEQ) for x in c["verses"]) for c in data["chapters"]] == [3, 0, 2, 1, 0, 1, 0, 1, 0, 1, 1, 1, 3, 4]
          and [sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]] == [44, 19, 21, 26, 18, 24, 25, 38, 26, 17, 32, 37, 17, 56],
          str([sum(x["he"].count(MAQQEF) for x in c["verses"]) for c in data["chapters"]]))
    check("whole book totals: 211 slots · 211 KRV · 211 WLC · ko_omitted 0 · he_omitted 0 · sof pasuq exceptions 0",
          total_slots == 211 and total_ko == 211 and total_he == 211 and omitted_found == []
          and sof_pasuq_missing == 0 and len(no_sof_expected_found) == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Zechariah 1..14 = 6 verses / 6 pairs (1:4 · 1:16 · 4:2 · 11:2 · 14:2 · 14:6)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys()) == [(1, 4), (1, 16), (4, 2), (11, 2), (14, 2), (14, 6)]
          and len(EXPECTED_QERE) == 6 and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 6,
          f"{len([r for r, x in vmap.items() if 'ketiv' in x and 'qere' in x])} / {sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE)}")
    check("qere-only verses in Zechariah 1..14: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Zechariah 1..14: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at the 17 verse-number difference slots (he_ref) and 6 ketiv/qere slots (23), none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()))
          and len(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())) == 23,
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys())))[:5]))
    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Zechariah 1..14 = 17 (1:18..1:21 → WLC 2:1..2:4; 2:1..2:13 → WLC 2:5..2:17)",
          he_ref_in_data == sorted(EXPECTED_HE_REF.keys()) and len(he_ref_in_data) == 17
          and [vmap[r]["he_ref"] for r in [(1, 18), (1, 21), (2, 1), (2, 13)]] == ["2:1", "2:4", "2:5", "2:17"],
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
