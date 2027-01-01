#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Nehemiah sequential data (data/books/neh.json).

Nehemiah is a 13-chapter Old Testament book added in one complete batch
(chapters 1..13, 406 verse slots — 개역한글 406 · WLC 405 + 히브리어 WLC 미수록
1절, is_partial false, total_chapters 13).

Checks (exit non-zero on any failure):
  1. index.json NEH entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 13, is_partial false) + neh.json
     structure, chapters 1..13, contiguous verse numbers; GEN first, EXO second,
     LEV third, NUM fourth, DEU fifth, JOS sixth, ... 2CH fourteenth (index 13),
     EZR fifteenth (index 14), NEH sixteenth (index 15, after EZR, before the
     New Testament); the 27 NT entries (MAT .. REV) present, in order and
     untouched; the previous entries (GEN .. EZR + NT) are exactly unchanged;
     index has 43 book entries.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Nehemiah: none); `he: null` only for the
     explicitly flagged `he_omitted` verse (Nehemiah 7:68 — 개역한글에만 있고
     히브리어 WLC/MT에는 없는 절).
  3. Every verse with Hebrew carries Hebrew letters (U+05D0-U+05EA) and
     niqqud/cantillation marks, and ends with sof pasuq (U+05C3) — all 405 WLC
     verses in WLC 4.20 Nehemiah end with sof pasuq (no exception).
     7:68 has no Hebrew: he null, he_omitted true, he_note 안내.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 406 Nehemiah rows (no ko omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Neh.xml (openscriptures/morphhb, when --wlc is given) — slot numbers are
     the 개역한글 1961 chapter·verse numbers, mapped to WLC by wlc_refs_for:
       4:1~6 = WLC 3:33~38 · 4:7~23 = WLC 4:1~17 · 7:69~73 = WLC 7:68~72 ·
       9:38 = WLC 10:1 · 10:1~39 = WLC 10:2~40 · 7:68 = no WLC verse (he_omitted)
     Every WLC verse 1..13 is used exactly once (405).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (405 WLC verses / 406 KRV rows · 406 slots,
     13 chapters; ko_omitted 0, he_omitted 7:68).
  8. Punctuation printed in the 1961 text is kept verbatim: comma at 2:17,
     4:2, 8:2, 8:3, 8:16 and 10:1~10:27; parentheses at 3:26. Nehemiah 1..13
     has no square brackets, periods, 낫표 or ellipsis.
  9. Ketiv/qere (slot = 개역한글 chapter:verse):
     - 22 slots carry 23 ketiv/qere pairs (13:23 has two pairs): 1:1 (כסלו /
       כִּסְלֵיו֙), 1:9 (והבואתים / וַהֲבִֽיאוֹתִים֙), 2:13 (המפרוצים /
       הֵ֣ם ׀פְּרוּצִ֔ים — qere carries a paseq), 3:15 (ויעמידו / וְיַעֲמִיד֙),
       3:20 (זבי / זַכַּ֖י), 3:30 (אחרי / אַחֲרָ֨יו), 3:31 (אחרי / אַחֲרָ֣יו),
       4:13 (בצחחיים / בַּצְּחִיחִ֑ים, WLC 4:7), 4:15 (ונשוב / וַנָּ֤שָׁב,
       WLC 4:9), 5:7 (נשאים / נֹשִׁ֑ים), 5:9 (ויאמר / וָאוֹמַ֕ר), 7:3 (ויאמר /
       וָאֹמַ֣ר), 7:52 (נפושסים / נְפִֽישְׁסִֽים), 9:6 (את / אַתָּ֣ה),
       9:17 (וחסד / חֶ֖סֶד), 10:19 (נובי / נֵיבָֽי, WLC 10:20), 11:17 (ידיתון /
       יְדוּתֽוּן), 12:9 (וענו / וְעֻנִּ֧י), 12:14 (למלוכי / לִמְלִ֨יכוּ֙),
       12:16 (לעדיא / לְעִדּ֥וֹא), 12:46 (ראש / רָאשֵׁי֙), 13:23 (two pairs
       אשדודיות / אַשְׁדֳּדִיּ֔וֹת · עמוניות / עַמֳּנִיּ֖וֹת).
       `he` carries the qere reading and the verse keeps ketiv, qere and
       he_note fields. Morpheme dividers ("/") are removed from ketiv/qere.
     - No qere-only verse and no ketiv-only verse anywhere in Nehemiah.
 10. Versification: 68 slots carry a he_ref verse-number note — 4:1~6 (3:33~38),
     4:7~23 (4:1~17), 7:69~73 (7:68~72), 9:38 (10:1), 10:1~39 (10:2~40); the
     other slots are aligned 1:1 with WLC (7:68 is he_omitted, not he_ref).
 11. Special marks (WLC 4.20 Nehemiah 1..13):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5)
       anywhere in Nehemiah;
     - no large/small/suspended letters anywhere in Nehemiah;
     - paseq / maqqef presence by 개역한글 slot chapter (1..13, from the source):
       paseq 1, 6, 2, 2, 1, 1, 1, 6, 0, 0, 2, 0, 2 = 24 verses · maqqef
       9, 19, 25, 19, 15, 12, 33, 17, 35, 13, 24, 20, 28 = 269 verses;
     - no-sof-pasuq exceptions: none in the whole book (405/405).

Usage:
  python3 scripts/verify_neh_data.py \\
      --data data/books/neh.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Neh.xml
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
EXPECTED_WLC_NEH_SHA256 = "be082e95c206469122455b9849d4dd08da50c817732d8198c1beece90402801a"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = [(7, 68)]
EXPECTED_WLC_VERSES = 405
EXPECTED_KRV_VERSES = 406
TOTAL_CHAPTERS = 13
BATCH_CHAPTERS = 13
BATCH_BOUNDARIES = (13,)
# WLC Neh.xml chapter verse counts (WLC numbering, 405 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [11, 20, 38, 17, 19, 19, 72, 18, 37, 40, 36, 47, 31]
# KRV 1961 chapter verse counts (pinned sqlite, 406 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31]
# Hebrew verses (he_count) by slot chapter: slots minus he_omitted (7:68).
EXPECTED_SLOT_HE_COUNTS = [11, 20, 32, 23, 19, 19, 72, 18, 38, 39, 36, 47, 31]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
HE_OMITTED_NOTE = "히브리어 WLC(4.20)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Returns () for a slot that has no WLC verse (개역한글에만 있는 절, 7:68).
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 4:
        if 1 <= v <= 6:
            return ((3, v + 32),)
        if 7 <= v <= 23:
            return ((4, v - 6),)
    if ch == 7:
        if 1 <= v <= 67:
            return ((7, v),)
        if v == 68:
            return ()
        if 69 <= v <= 73:
            return ((7, v - 1),)
    if ch == 9 and v == 38:
        return ((10, 1),)
    if ch == 10 and 1 <= v <= 39:
        return ((10, v + 1),)
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): 68 slots.
# 4:1~6 -> 3:33~38 · 4:7~23 -> 4:1~17 · 7:69~73 -> 7:68~72 · 9:38 -> 10:1 ·
# 10:1~39 -> 10:2~40. (7:68 has no WLC verse: he_omitted, not he_ref.)
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _v in range(1, 7):
    EXPECTED_HE_REF[(4, _v)] = f"3:{_v + 32}"
for _v in range(7, 24):
    EXPECTED_HE_REF[(4, _v)] = f"4:{_v - 6}"
for _v in range(69, 74):
    EXPECTED_HE_REF[(7, _v)] = f"7:{_v - 1}"
EXPECTED_HE_REF[(9, 38)] = "10:1"
for _v in range(1, 40):
    EXPECTED_HE_REF[(10, _v)] = f"10:{_v + 1}"

# Ketiv/qere in Nehemiah 1..13 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 22 verses / 23 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 1): [("כסלו", "כִּסְלֵיו֙")],
    (1, 9): [("והבואתים", "וַהֲבִֽיאוֹתִים֙")],
    (2, 13): [("המפרוצים", "הֵ֣ם ׀פְּרוּצִ֔ים")],
    (3, 15): [("ויעמידו", "וְיַעֲמִיד֙")],
    (3, 20): [("זבי", "זַכַּ֖י")],
    (3, 30): [("אחרי", "אַחֲרָ֨יו")],
    (3, 31): [("אחרי", "אַחֲרָ֣יו")],
    (4, 13): [("בצחחיים", "בַּצְּחִיחִ֑ים")],
    (4, 15): [("ונשוב", "וַנָּ֤שָׁב")],
    (5, 7): [("נשאים", "נֹשִׁ֑ים")],
    (5, 9): [("ויאמר", "וָאוֹמַ֕ר")],
    (7, 3): [("ויאמר", "וָאֹמַ֣ר")],
    (7, 52): [("נפושסים", "נְפִֽישְׁסִֽים")],
    (9, 6): [("את", "אַתָּ֣ה")],
    (9, 17): [("וחסד", "חֶ֖סֶד")],
    (10, 19): [("נובי", "נֵיבָֽי")],
    (11, 17): [("ידיתון", "יְדוּתֽוּן")],
    (12, 9): [("וענו", "וְעֻנִּ֧י")],
    (12, 14): [("למלוכי", "לִמְלִ֨יכוּ֙")],
    (12, 16): [("לעדיא", "לְעִדּ֥וֹא")],
    (12, 46): [("ראש", "רָאשֵׁי֙")],
    (13, 23): [("אשדודיות", "אַשְׁדֳּדִיּ֔וֹת"), ("עמוניות", "עַמֳּנִיּ֖וֹת")],
}
# Verses with a qere reading and no ketiv word: none in Nehemiah.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Nehemiah.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(3, 26)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (2, 17), (4, 2), (8, 2), (8, 3), (8, 16),
] + [(10, v) for v in range(1, 28)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []

# Per-slot-chapter verse counts carrying paseq / maqqef (WLC Neh.xml, 1..13).
EXPECTED_PASEQ_BY_CHAPTER = [1, 6, 2, 2, 1, 1, 1, 6, 0, 0, 2, 0, 2]
EXPECTED_MAQQEF_BY_CHAPTER = [9, 19, 25, 19, 15, 12, 33, 17, 35, 13, 24, 20, 28]

EXPECTED_2CH_ENTRY = {
    "code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT",
    "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822,
    "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_EZR_ENTRY = {
    "code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT",
    "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280,
    "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_NEH_ENTRY = {
    "code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT",
    "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406,
    "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_GEN_ENTRY = {
    "code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT",
    "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533,
    "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_EXO_ENTRY = {
    "code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT",
    "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213,
    "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_LEV_ENTRY = {
    "code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT",
    "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859,
    "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_NUM_ENTRY = {
    "code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT",
    "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288,
    "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_DEU_ENTRY = {
    "code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT",
    "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959,
    "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
EXPECTED_JOS_ENTRY = {
    "code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT",
    "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658,
    "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json",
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


def parse_wlc_verse(v_el) -> str:
    """Reading text only (qere at the ketiv slot), same rules as build_neh_data.py.

    Nehemiah has no qere-only and no ketiv-only verse.
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            wtxt = ((el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
            )).strip().replace("/", "")
            if el.attrib.get("type") == "x-ketiv":
                pending_ketivs.append(wtxt)
                continue
            append_word(out, wtxt, after_maqqef)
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
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/neh.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Neh.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Nehemiah
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Nehemiah
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_he_omitted = [(c, v) for (c, v) in EXPECTED_HE_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    ch2_entries = [b for b in entries if b.get("code") == "2CH" or b.get("slug") == "2ch"]
    check("index has exactly one 2CH entry", len(ch2_entries) == 1, str(len(ch2_entries)))
    ezr_entries = [b for b in entries if b.get("code") == "EZR" or b.get("slug") == "ezr"]
    check("index has exactly one EZR entry", len(ezr_entries) == 1, str(len(ezr_entries)))
    neh_entries = [b for b in entries if b.get("code") == "NEH" or b.get("slug") == "neh"]
    check("index has exactly one NEH entry", len(neh_entries) == 1, str(len(neh_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    if entries:
        check("GEN stays the first entry", entries[0] == EXPECTED_GEN_ENTRY, str(entries[0]))
        check("EXO stays the second entry (after GEN, before NT)", len(entries) > 1 and entries[1] == EXPECTED_EXO_ENTRY,
              str(entries[1] if len(entries) > 1 else None))
        check("LEV stays the third entry (after EXO, before NT)", len(entries) > 2 and entries[2] == EXPECTED_LEV_ENTRY,
              str(entries[2] if len(entries) > 2 else None))
        check("NUM stays the fourth entry (after LEV, before DEU/NT)",
              len(entries) > 3 and entries[3] == EXPECTED_NUM_ENTRY,
              str(entries[3] if len(entries) > 3 else None))
        check("DEU stays the fifth entry (after NUM, before JOS/JDG/NT)",
              len(entries) > 4 and entries[4] == EXPECTED_DEU_ENTRY,
              str(entries[4] if len(entries) > 4 else None))
        check("JOS stays the sixth entry (after DEU, before JDG/NT)",
              len(entries) > 5 and entries[5] == EXPECTED_JOS_ENTRY,
              str(entries[5] if len(entries) > 5 else None))
        check("2CH is the fourteenth entry (after 1CH, before EZR/NEH/NT) and unchanged", len(entries) > 13 and entries[13] == EXPECTED_2CH_ENTRY,
              str(entries[13] if len(entries) > 13 else None))
        check("EZR is the fifteenth entry (after 2CH, before NEH/NT) and unchanged", len(entries) > 14 and entries[14] == EXPECTED_EZR_ENTRY,
              str(entries[14] if len(entries) > 14 else None))
        check("NEH is the sixteenth entry (after EZR, before NT)", len(entries) > 15 and entries[15].get("slug") == "neh",
              str(entries[15].get("slug") if len(entries) > 15 else None))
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
    if ch2_entries:
        check("index 2CH entry unchanged (chapters 36, verse_slots 822)", ch2_entries[0] == EXPECTED_2CH_ENTRY, str(ch2_entries[0]))
    if ezr_entries:
        check("index EZR entry unchanged (chapters 10, verse_slots 280)", ezr_entries[0] == EXPECTED_EZR_ENTRY, str(ezr_entries[0]))
    if neh_entries:
        entry = neh_entries[0]
        check("index NEH path", entry.get("path") == "data/books/neh.json")
        check("index NEH slug", entry.get("slug") == "neh")
        check("index NEH name", entry.get("name") == "느헤미야")
        check("index NEH name_en", entry.get("name_en") == "Nehemiah")
        check("index NEH testament OT", entry.get("testament") == "OT")
        check("index NEH chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index NEH total_chapters == 13", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index NEH is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index NEH editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index NEH he_is_translation = false", entry.get("he_is_translation") is False)
        check("index NEH verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index NEH ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index NEH he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index NEH entry equals expected (complete 13 chapters, 406 slots, 405 he)", entry == EXPECTED_NEH_ENTRY, str(entry))

    check("book code NEH", data["book"]["code"] == "NEH")
    check("book slug neh", data["book"]["slug"] == "neh")
    check("book name 느헤미야", data["book"]["name"] == "느헤미야")
    check("book name_en Nehemiah", data["book"].get("name_en") == "Nehemiah")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 13", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (13 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (13/13 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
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
    check("no null/undefined/empty string leaks (only ko/he omission slots)", len(bad_leaks) == 0, str(bad_leaks[:5]))

    # 3-5. per-chapter audit
    print()
    print(f"{'장':>3} | {'KRV':>4} | {'WLC':>5} | {'상태':<8} | 비고")
    print("----+------+-------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    he_omitted_found = []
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='NEH'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Neh.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_NEH_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Neh"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                wlc_src[(cn, vn)] = parse_wlc_verse(v_el)
                if cn <= loaded_n:
                    for el in v_el.iter():
                        if el.tag.endswith("seg") and el.attrib.get("type") in ("x-large", "x-small"):
                            large_letters.append((cn, vn, el.text or ""))

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        contiguous = vs == list(range(1, len(vs) + 1))
        ko_count = sum(1 for x in verses if x.get("ko") is not None)
        he_count = sum(1 for x in verses if isinstance(x.get("he"), str) and x["he"])
        om = [x["v"] for x in verses if x.get("ko_omitted") is True]
        ho = [x["v"] for x in verses if x.get("he_omitted") is True]
        notes = []
        if om:
            notes.append("개역한글 미수록: " + ", ".join(f"{i}:{v}" for v in om) + " (히브리어만 표시)")
            for v in om:
                omitted_found.append((i, v))
        if ho:
            notes.append("히브리어 WLC 미수록: " + ", ".join(f"{i}:{v}" for v in ho) + " (개역한글만 표시)")
            for v in ho:
                he_omitted_found.append((i, v))
        if not ch_ok:
            notes.append("chapter index mismatch")
        if not contiguous:
            notes.append("verse numbers not contiguous")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if ch.get("omitted_he_verses", []) != ho:
            notes.append("omitted_he_verses mismatch")
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")
        if i <= BATCH_CHAPTERS and he_count != EXPECTED_SLOT_HE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_HE_COUNTS[i - 1]} WLC verses (slot chapter)")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            refs = wlc_refs_for(i, x.get("v"))
            if not refs:
                # 개역한글에만 있는 절: he null + he_omitted + he_note 안내.
                if he is not None:
                    missing_hebrew += 1
                    notes.append(f"expected he null (he_omitted) at {ref}")
                if x.get("he_omitted") is not True:
                    notes.append(f"he null without he_omitted at {ref}")
                if x.get("he_note") != HE_OMITTED_NOTE:
                    notes.append(f"he_note mismatch at he_omitted {ref}")
                if ref not in expected_he_omitted:
                    notes.append(f"unexpected he omission at {ref}")
                if "he_ref" in x:
                    notes.append(f"unexpected he_ref at he_omitted {ref}")
                if "ketiv" in x or "qere" in x:
                    notes.append(f"unexpected ketiv/qere at he_omitted {ref}")
            else:
                if x.get("he_omitted") is not False:
                    notes.append(f"he present but he_omitted not false at {ref}")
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
                if ref in expected_he_omitted:
                    notes.append(f"expected he omission at {ref}")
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
            expected_ref_str = wlc_ref_label(refs) if refs and refs != ((i, x.get("v")),) else None
            he_ref = x.get("he_ref")
            wlc_used.extend(refs)
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None and refs:
                expected_he = " ".join(wlc_src.get(r, "") for r in refs)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(refs)})")
            # ketiv/qere fields (a verse may carry several pairs)
            expected_q = EXPECTED_QERE.get(ref)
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
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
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
            elif "he_note" in x and expected_q is None and expected_ko is None and ref not in expected_he_omitted:
                notes.append(f"unexpected he_note at {ref}")

        status = "OK" if not notes else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>5} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>5} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절, 히브리어 WLC 미수록 {len(he_omitted_found)}절")
    print()

    expected_slots = sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_wlc_total = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned 개역한글 slot counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check(f"verse-number difference verses (he_ref + he_note): 68 slots in 1..{loaded_n}",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("WLC verse count matches slots minus he_omitted", total_he == total_slots - len(expected_he_omitted),
          f"{total_he} vs {total_slots - len(expected_he_omitted)}")
    check("KRV verse count matches slots minus ko omitted", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Nehemiah: ko none, he 7:68)",
          omitted_found == expected_omitted and he_omitted_found == expected_he_omitted,
          f"ko {omitted_found} he {he_omitted_found}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
        "he_omitted": [{"chapter": c, "verse": v} for c, v in he_omitted_found],
    }, str(data["counts"]))
    check("every verse with Hebrew has Hebrew letters (405, 7:68 he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse with Hebrew has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse with Hebrew ends with sof pasuq (WLC 4.20 Nehemiah 405/405, no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Nehemiah 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Nehemiah)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] if wlc_src is not None else not any("x-large" in (x.get("he") or "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite NEH rows == 406", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Neh.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        check("Neh.xml WLC verses == 405", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Nehemiah 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Nehemiah 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Nehemiah 1..{loaded_n}: KRV rows == slots minus ko omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Nehemiah 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_neh = json.dumps(data, ensure_ascii=False)
    check("neh.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_neh and '\"badge\":\"번역본\"' not in raw_neh)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_NEH_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("neh.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 9), (2, 13), (3, 26), (3, 32), (4, 1), (4, 6), (4, 7),
        (4, 13), (4, 23), (5, 1), (7, 3), (7, 67), (7, 68), (7, 69), (7, 73),
        (8, 1), (9, 1), (9, 38), (10, 1), (10, 19), (10, 39), (11, 1),
        (12, 1), (12, 46), (13, 1), (13, 23), (13, 31),
    ]
    for ref in spot:
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko'] if x['ko'] is not None else '(개역한글 미수록)'}")
            print(f"  {ref[0]}:{ref[1]} HE: {x['he'] if x['he'] is not None else '(히브리어 WLC 미수록)'}")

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
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Nehemiah chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (3:26 only)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (2:17·4:2·8:2·8:3·8:16·10:1~10:27 — 32 verses)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Nehemiah chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Nehemiah chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Nehemiah chapters (1961): none, matches expected", period_found == [],
          str(period_found))

    check("1:1 Korean text (하가랴의 아들 느헤미야의 말이라 … 수산궁에 있더니)",
          vmap.get((1, 1), {}).get("ko") == "하가랴의 아들 느헤미야의 말이라 아닥사스다왕 제 이십년 기슬르월에 내가 수산궁에 있더니",
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (דִּבְרֵ֥י נְחֶמְיָ֖ה … הַבִּירָֽה׃) with ketiv/qere כסלו→כִּסְלֵיו֙",
          vmap.get((1, 1), {}).get("he") == "דִּבְרֵ֥י נְחֶמְיָ֖ה בֶּן־חֲכַלְיָ֑ה וַיְהִ֤י בְחֹֽדֶשׁ־כִּסְלֵיו֙ שְׁנַ֣ת עֶשְׂרִ֔ים וַאֲנִ֥י הָיִ֖יתִי בְּשׁוּשַׁ֥ן הַבִּירָֽה׃"
          and vmap.get((1, 1), {}).get("ketiv") == "כסלו" and vmap.get((1, 1), {}).get("qere") == "כִּסְלֵיו֙",
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 11 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 11 and data["chapters"][0]["ko_count"] == 11
          and data["chapters"][0]["he_count"] == 11
          and data["chapters"][0]["omitted_ko_verses"] == []
          and data["chapters"][0]["omitted_he_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses", "omitted_he_verses")}))
    x213 = vmap.get((2, 13), {})
    check("2:13 ketiv/qere with paseq: ketiv המפרוצים, qere הֵ֣ם ׀פְּרוּצִ֔ים kept",
          x213.get("ketiv") == "המפרוצים" and x213.get("qere") == "הֵ֣ם ׀פְּרוּצִ֔ים",
          str(x213)[:200])
    check("2:13 he carries the qere reading (הֵ֣ם ׀פְּרוּצִ֔ים) and not the ketiv",
          "הֵ֣ם ׀פְּרוּצִ֔ים" in x213.get("he", "") and "המפרוצים" not in x213.get("he", ""), x213.get("he", ""))
    check("3:26 Korean text keeps parentheses ((때에 느디님 사람은 오벨에 거하여 … 미쳤느니라))",
          vmap.get((3, 26), {}).get("ko", "").startswith("(때에 느디님 사람은 오벨에 거하여")
          and vmap.get((3, 26), {}).get("ko", "").endswith("미쳤느니라)"),
          str(vmap.get((3, 26), {}).get("ko")))
    check("chapter 3 has 32 verses (개역한글 3:1~32 = WLC 3:1~32), no he_ref",
          data["chapters"][2]["verse_count"] == 32 and data["chapters"][2]["he_count"] == 32
          and not any("he_ref" in x for x in data["chapters"][2]["verses"]),
          str({k: data["chapters"][2][k] for k in ("verse_count", "ko_count", "he_count")}))
    x41 = vmap.get((4, 1), {})
    check("4:1 = WLC 3:33 (he_ref 3:33): he starts וַיְהִ֞י כַּאֲשֶׁ֧ר שָׁמַ֣ע סַנְבַלַּ֗ט כִּֽי־אֲנַ֤חְנוּ בוֹנִים֙",
          x41.get("he_ref") == "3:33" and x41.get("he", "").startswith("וַיְהִ֞י כַּאֲשֶׁ֧ר שָׁמַ֣ע סַנְבַלַּ֗ט כִּֽי־אֲנַ֤חְנוּ בוֹנִים֙"), str(x41)[:200])
    x46 = vmap.get((4, 6), {})
    check("4:6 = WLC 3:38 (he_ref 3:38): he ends וַיְהִ֧י לֵ֦ב לָעָ֖ם לַעֲשֽׂוֹת׃ (sof pasuq)",
          x46.get("he_ref") == "3:38" and x46.get("he", "").endswith("וַיְהִ֧י לֵ֦ב לָעָ֖ם לַעֲשֽׂוֹת׃"), str(x46)[:200])
    x47 = vmap.get((4, 7), {})
    check("4:7 = WLC 4:1 (he_ref 4:1): he starts וַיְהִ֣י כַאֲשֶׁ֣ר שָׁמַ֣ע סַנְבַלַּ֡ט",
          x47.get("he_ref") == "4:1" and x47.get("he", "").startswith("וַיְהִ֣י כַאֲשֶׁ֣ר שָׁמַ֣ע סַנְבַלַּ֡ט"), str(x47)[:200])
    x413 = vmap.get((4, 13), {})
    check("4:13 = WLC 4:7: ketiv בצחחיים (slash removed) → qere בַּצְּחִיחִ֑ים, he_note carries both ketiv/qere and verse-ref note",
          x413.get("ketiv") == "בצחחיים" and x413.get("qere") == "בַּצְּחִיחִ֑ים" and x413.get("he_ref") == "4:7"
          and "케티브" in x413.get("he_note", "") and "절 번호 차이" in x413.get("he_note", ""),
          str(x413)[:250])
    check("4:23 = WLC 4:17 (he_ref 4:17): last verse of chapter 4",
          vmap.get((4, 23), {}).get("he_ref") == "4:17", str(vmap.get((4, 23), {}).get("he_ref")))
    check("chapter 4 has 23 verses (4:1~6 = WLC 3:33~38, 4:7~23 = WLC 4:1~17): 23 he_ref slots",
          data["chapters"][3]["verse_count"] == 23 and data["chapters"][3]["he_count"] == 23
          and sum(1 for x in data["chapters"][3]["verses"] if "he_ref" in x) == 23,
          str({k: data["chapters"][3][k] for k in ("verse_count", "ko_count", "he_count")}))
    x767 = vmap.get((7, 67), {})
    check("7:67 = WLC 7:67 (no he_ref): 노비가 칠천 삼백 삼십 칠명이요 노래하는 남녀가 이백 사십 오명이요",
          x767.get("ko") == "그 외에 노비가 칠천 삼백 삼십 칠명이요 노래하는 남녀가 이백 사십 오명이요"
          and "he_ref" not in x767 and "he_omitted" in x767 and x767.get("he_omitted") is False,
          str(x767)[:200])
    x768 = vmap.get((7, 68), {})
    check("7:68 he omitted (개역한글만): ko 말이 칠백 삼십 륙이요 노새가 이백 사십 오요, he null, he_omitted true, he_note 안내",
          x768.get("ko") == "말이 칠백 삼십 륙이요 노새가 이백 사십 오요"
          and x768.get("he") is None and x768.get("he_omitted") is True
          and x768.get("he_note") == HE_OMITTED_NOTE
          and "he_ref" not in x768,
          str(x768))
    x769 = vmap.get((7, 69), {})
    check("7:69 = WLC 7:68 (he_ref 7:68): 약대가 사백 삼십 오요 나귀가 육천 칠백 이십이었느니라 / גְּמַלִּ֕ים … וְעֶשְׂרִֽים׃",
          x769.get("ko") == "약대가 사백 삼십 오요 나귀가 육천 칠백 이십이었느니라"
          and x769.get("he_ref") == "7:68"
          and x769.get("he", "").startswith("גְּמַלִּ֕ים אַרְבַּ֥ע מֵא֖וֹת שְׁלֹשִׁ֣ים וַחֲמִשָּׁ֑ה")
          and x769.get("he", "").endswith("וְעֶשְׂרִֽים׃"),
          str(x769)[:250])
    x773 = vmap.get((7, 73), {})
    check("7:73 = WLC 7:72 (he_ref 7:72): he carries the full WLC 7:72 incl. וַיִּגַּע֙ הַחֹ֣דֶשׁ הַשְּׁבִיעִ֔י (KRV 8:1로 이어지는 부분 포함)",
          x773.get("he_ref") == "7:72" and "וַיִּגַּע֙ הַחֹ֣דֶשׁ הַשְּׁבִיעִ֔י" in x773.get("he", "")
          and x773.get("he", "").endswith("בְּעָרֵיהֶֽם׃"), str(x773)[:250])
    check("chapter 7 has 73 slots (개역한글 73 · 히브리어 72): he_omitted [68] only",
          data["chapters"][6]["verse_count"] == 73 and data["chapters"][6]["ko_count"] == 73
          and data["chapters"][6]["he_count"] == 72
          and data["chapters"][6]["omitted_he_verses"] == [68]
          and data["chapters"][6]["omitted_ko_verses"] == [],
          str({k: data["chapters"][6][k] for k in ("verse_count", "ko_count", "he_count", "omitted_he_verses")}))
    check("8:1 aligned 1:1 (no he_ref): he starts וַיֵּאָסְפ֤וּ כָל־הָעָם (KRV 8:1의 첫머리 칠월 구절은 WLC 7:72 끝부분)",
          "he_ref" not in vmap.get((8, 1), {})
          and vmap.get((8, 1), {}).get("he", "").startswith("וַיֵּאָסְפ֤וּ כָל־הָעָם֙ כְּאִ֣ישׁ אֶחָ֔ד")
          and vmap.get((8, 1), {}).get("ko", "").startswith("이스라엘 자손이 그 본성에 거하였더니 칠월에 이르러는"),
          str(vmap.get((8, 1), {}))[:200])
    check("9:37 = WLC 9:37 (no he_ref) ends with sof pasuq",
          "he_ref" not in vmap.get((9, 37), {}) and ends_with_sof_pasuq(vmap.get((9, 37), {}).get("he", "")),
          str(vmap.get((9, 37), {}).get("he_ref")))
    x938 = vmap.get((9, 38), {})
    check("9:38 = WLC 10:1 (he_ref 10:1): 우리가 이 모든 일을 인하여 … 인을 치나이다 하였느니라 / וּבְכָל־זֹ֕את … כֹּהֲנֵֽינוּ׃",
          x938.get("he_ref") == "10:1"
          and x938.get("he", "").startswith("וּבְכָל־זֹ֕את אֲנַ֛חְנוּ כֹּרְתִ֥ים אֲמָנָ֖ה וְכֹתְבִ֑ים")
          and x938.get("he", "").endswith("לְוִיֵּ֖נוּ כֹּהֲנֵֽינוּ׃"),
          str(x938)[:250])
    x101 = vmap.get((10, 1), {})
    check("10:1 = WLC 10:2 (he_ref 10:2): 그 인친 자는 하가랴의 아들 방백 느헤미야와 시드기야, / וְעַ֖ל הַחֲתוּמִ֑ים … וְצִדְקִיָּֽה׃",
          x101.get("he_ref") == "10:2"
          and x101.get("ko") == "그 인친 자는 하가랴의 아들 방백 느헤미야와 시드기야,"
          and x101.get("he", "").startswith("וְעַ֖ל הַחֲתוּמִ֑ים נְחֶמְיָ֧ה הַתִּרְשָׁ֛תָא"),
          str(x101)[:250])
    x1019 = vmap.get((10, 19), {})
    check("10:19 = WLC 10:20 (he_ref 10:20): ketiv נובי → qere נֵיבָֽי, Korean keeps comma (하립, 아나돗, 노배,)",
          x1019.get("he_ref") == "10:20" and x1019.get("ketiv") == "נובי" and x1019.get("qere") == "נֵיבָֽי"
          and x1019.get("ko") == "하립, 아나돗, 노배,",
          str(x1019)[:250])
    x1039 = vmap.get((10, 39), {})
    check("10:39 = WLC 10:40 (he_ref 10:40): last verse of chapter 10 ends with sof pasuq",
          x1039.get("he_ref") == "10:40" and ends_with_sof_pasuq(x1039.get("he", "")),
          str(x1039)[:200])
    check("chapter 10 has 39 verses (10:1~39 = WLC 10:2~40): 39 he_ref slots",
          data["chapters"][9]["verse_count"] == 39 and data["chapters"][9]["he_count"] == 39
          and sum(1 for x in data["chapters"][9]["verses"] if "he_ref" in x) == 39,
          str({k: data["chapters"][9][k] for k in ("verse_count", "ko_count", "he_count")}))
    check("chapters 5, 6, 8, 11, 12, 13 aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ci in (4, 5, 7, 10, 11, 12) for x in data["chapters"][ci]["verses"]),
          str([r for ci in (4, 5, 7, 10, 11, 12) for r in [x["v"] for x in data["chapters"][ci]["verses"] if "he_ref" in x]][:5]))
    x1323 = vmap.get((13, 23), {})
    check("13:23 ketiv/qere two pairs: ketiv אשדודיות עמוניות, qere אַשְׁדֳּדִיּ֔וֹת עַמֳּנִיּ֖וֹת",
          x1323.get("ketiv") == "אשדודיות עמוניות" and x1323.get("qere") == "אַשְׁדֳּדִיּ֔וֹת עַמֳּנִיּ֖וֹת",
          str(x1323)[:250])
    check("13:31 Korean text (last verse of Nehemiah — 또 정한 기한에 나무와 처음 익은 것을 드리게 하였사오니 …)",
          vmap.get((13, 31), {}).get("ko") == "또 정한 기한에 나무와 처음 익은 것을 드리게 하였사오니 내 하나님이여 나를 기억하사 복을 주옵소서",
          str(vmap.get((13, 31), {}).get("ko")))
    check("13:31 WLC Hebrew text (last verse of Nehemiah — וּלְקֻרְבַּ֧ן הָעֵצִ֛ים … לְטוֹבָֽה׃)",
          vmap.get((13, 31), {}).get("he") == "וּלְקֻרְבַּ֧ן הָעֵצִ֛ים בְּעִתִּ֥ים מְזֻמָּנ֖וֹת וְלַבִּכּוּרִ֑ים זָכְרָה־לִּ֥י אֱלֹהַ֖י לְטוֹבָֽה׃",
          str(vmap.get((13, 31), {}).get("he")))
    check("complete state: 13/13 chapters, is_partial false, total_chapters 13 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 13 and data["book"]["total_chapters"] == 13
          and neh_entries and neh_entries[0].get("is_partial") is False
          and neh_entries[0].get("chapters") == 13,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..13: 11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31 verse slots (406; KRV 406)",
          [c["verse_count"] for c in data["chapters"]] == [11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31]
          and [c["ko_count"] for c in data["chapters"]] == [11, 20, 32, 23, 19, 19, 73, 18, 38, 39, 36, 47, 31]
          and sum(c["verse_count"] for c in data["chapters"]) == 406
          and sum(c["ko_count"] for c in data["chapters"]) == 406,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..13: he_count 11, 20, 32, 23, 19, 19, 72, 18, 38, 39, 36, 47, 31 (405; he_omitted 7:68)",
          [c["he_count"] for c in data["chapters"]] == [11, 20, 32, 23, 19, 19, 72, 18, 38, 39, 36, 47, 31]
          and sum(c["he_count"] for c in data["chapters"]) == 405
          and [v for c in data["chapters"] for v in c["verses"] if v.get("he_omitted") is True]
          and [(c["chapter"], v["v"]) for c in data["chapters"] for v in c["verses"] if v.get("he_omitted") is True] == [(7, 68)],
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 405/405 Hebrew slots end with sof pasuq · paseq 24 verses · maqqef 269 verses",
          sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and ends_with_sof_pasuq(x["he"])) == 405
          and sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and PASEQ in x["he"]) == 24
          and sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and MAQQEF in x["he"]) == 269,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and MAQQEF in x['he'])}")
    check("paseq by slot chapter 1..13 = 1, 6, 2, 2, 1, 1, 1, 6, 0, 0, 2, 0, 2 · maqqef = 9, 19, 25, 19, 15, 12, 33, 17, 35, 13, 24, 20, 28",
          [sum(1 for x in c["verses"] if x.get("he") and PASEQ in x["he"]) for c in data["chapters"]] == [1, 6, 2, 2, 1, 1, 1, 6, 0, 0, 2, 0, 2]
          and [sum(1 for x in c["verses"] if x.get("he") and MAQQEF in x["he"]) for c in data["chapters"]] == [9, 19, 25, 19, 15, 12, 33, 17, 35, 13, 24, 20, 28],
          f"{[sum(1 for x in c['verses'] if x.get('he') and PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if x.get('he') and MAQQEF in x['he']) for c in data['chapters']]}")
    check("whole book totals: 406 slots · 406 KRV · 405 WLC · ko_omitted 0 · he_omitted 7:68",
          total_slots == 406 and total_ko == 406 and total_he == 405 and omitted_found == []
          and he_omitted_found == [(7, 68)] and sof_pasuq_missing == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Nehemiah 1..13 = 22 verses / 23 pairs (1:1·1:9·2:13·3:15·3:20·3:30·3:31·4:13·4:15·5:7·5:9·7:3·7:52·9:6·9:17·10:19·11:17·12:9·12:14·12:16·12:46·13:23)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys())
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 23,
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check("qere-only verses in Nehemiah 1..13: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Nehemiah 1..13: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at ketiv/qere (22) + he_ref (68) + he_omitted (1) verses, none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()) | set(EXPECTED_HE_OMITTED_ALL)),
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()) | set(EXPECTED_HE_OMITTED_ALL)))[:5]))

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(EXPECTED_QERE.keys())
    check("ketiv/qere verses in Nehemiah 1..13 match expected (22 verses)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
              "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Nehemiah 1..13 match expected (68 verses)", he_ref_in_data == sorted(EXPECTED_HE_REF.keys()),
          f"{len(he_ref_in_data)} vs {len(EXPECTED_HE_REF)}")
    check("he_ref verses: 40 slots in ch10, 23 in ch4, 5 in ch7, 1 in ch9 — he_ref strings equal expected mapping",
          all(vmap[ref].get("he_ref") == EXPECTED_HE_REF[ref] for ref in EXPECTED_HE_REF),
          "he_ref mismatch")

    check("he_omitted verses in loaded Nehemiah chapters match expected (7:68 only)",
          he_omitted_found == expected_he_omitted, f"{he_omitted_found} vs {expected_he_omitted}")
    check("ko_omitted verses in loaded Nehemiah chapters match expected (none)",
          omitted_found == expected_omitted, f"{omitted_found} vs {expected_omitted}")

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
