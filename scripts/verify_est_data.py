#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Esther sequential data (data/books/est.json).

Esther is a 10-chapter Old Testament book added in one complete batch
(chapters 1..10, 167 verse slots — 개역한글 167 · WLC 167, is_partial false,
total_chapters 10).

Checks (exit non-zero on any failure):
  1. index.json EST entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 10, is_partial false) + est.json
     structure, chapters 1..10, contiguous verse numbers; GEN first .. NEH
     sixteenth (index 15), EST seventeenth (index 16, after NEH, before the
     New Testament); the 27 NT entries (MAT .. REV) present, in order and
     untouched; the previous entries (GEN .. NEH + NT) are exactly unchanged;
     index has 44 book entries (17 OT + 27 NT).
  2. No "undefined"/"null"/empty-string leaks; no ko_omitted and no he_omitted
     verse anywhere in Esther (both sources have all 167 verses).
  3. Every verse carries Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation
     marks, and ends with sof pasuq (U+05C3) — all 167 WLC verses in WLC 4.20
     Esther end with sof pasuq (no exception).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 167 Esther rows (no ko omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Esth.xml (openscriptures/morphhb, when --wlc is given) — slot numbers are
     the 개역한글 1961 chapter·verse numbers, aligned 1:1 with WLC Esth.xml in
     every chapter (chapter verse counts 22, 23, 15, 17, 14, 14, 10, 17, 32, 3).
     Every WLC verse 1..10 is used exactly once (167).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (167 WLC verses / 167 KRV rows · 167 slots,
     10 chapters; ko_omitted 0, he_omitted 0).
  8. Punctuation printed in the 1961 text is kept verbatim: comma at 1:6, 5:7,
     8:17, 9:2, 9:28; parentheses opened at 1:13 and closed at 1:14. Esther 1..10
     has no square brackets, periods, 낫표 or ellipsis.
  9. Ketiv/qere (slot = 개역한글 chapter:verse):
     - 11 slots carry 12 ketiv/qere pairs (8:13 has two pairs): 1:16 (מומכן /
       מְמוּכָ֗ן), 3:4 (באמרם / כְּאָמְרָ֤ם), 4:7 (ביהודיים / בַּיְּהוּדִ֖ים),
       8:1 (היהודיים / הַיְּהוּדִ֑ים), 8:7 (ביהודיים / בַּיְּהוּדִֽים),
       8:13 (היהודיים / הַיְּהוּדִ֤ים · עתודים / עֲתִידִים֙),
       9:15 (היהודיים / הַיְּהוּדִ֣ים), 9:18 (והיהודיים / וְהַיְּהוּדִ֣ים),
       9:19 (הפרוזים / הַפְּרָזִ֗ים), 9:27 (וקבל / וְקִבְּל֣וּ),
       10:1 (אחשרש / אֲחַשְׁוֵר֧וֹשׁ).
       `he` carries the qere reading and the verse keeps ketiv, qere and
       he_note fields. Morpheme dividers ("/") are removed from ketiv/qere.
     - No qere-only verse and no ketiv-only verse anywhere in Esther.
 10. Versification: 0 slots carry a he_ref verse-number note — Esther 1..10 is
     aligned 1:1 with WLC (no KJV cross-reference note in Esth.xml; KRV and
     WLC chapter verse counts are identical in every chapter).
 11. Special marks (WLC 4.20 Esther 1..10):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5)
       anywhere in Esther;
     - no large/small/suspended letters anywhere in Esther;
     - paseq / maqqef presence by chapter (1..10, from the source):
       paseq 8, 2, 3, 1, 2, 0, 1, 3, 5, 2 = 27 verses · maqqef
       16, 21, 13, 15, 13, 13, 9, 12, 26, 3 = 141 verses;
     - no-sof-pasuq exceptions: none in the whole book (167/167).

Usage:
  python3 scripts/verify_est_data.py \\
      --data data/books/est.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Esth.xml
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
EXPECTED_WLC_EST_SHA256 = "f9b5b8adaf504dcac409bb6a27c9328967f47eeb4e920070cd53ef5301299019"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 167
EXPECTED_KRV_VERSES = 167
TOTAL_CHAPTERS = 10
BATCH_CHAPTERS = 10
BATCH_BOUNDARIES = (10,)
# WLC Esth.xml chapter verse counts (WLC numbering, 167 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
# KRV 1961 chapter verse counts (pinned sqlite, 167 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
# Hebrew verses (he_count) by slot chapter: slots minus he_omitted (none).
EXPECTED_SLOT_HE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]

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

    Esther 1..10 is aligned 1:1 with WLC 4.20 Esth.xml in every chapter.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (slot -> WLC ref): none in Esther (1:1 in every chapter).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere in Esther 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 11 verses / 12 pairs (8:13 two pairs).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 16): [("מומכן", "מְמוּכָ֗ן")],
    (3, 4): [("באמרם", "כְּאָמְרָ֤ם")],
    (4, 7): [("ביהודיים", "בַּיְּהוּדִ֖ים")],
    (8, 1): [("היהודיים", "הַיְּהוּדִ֑ים")],
    (8, 7): [("ביהודיים", "בַּיְּהוּדִֽים")],
    (8, 13): [("היהודיים", "הַיְּהוּדִ֤ים"), ("עתודים", "עֲתִידִים֙")],
    (9, 15): [("היהודיים", "הַיְּהוּדִ֣ים")],
    (9, 18): [("והיהודיים", "וְהַיְּהוּדִ֣ים")],
    (9, 19): [("הפרוזים", "הַפְּרָזִ֗ים")],
    (9, 27): [("וקבל", "וְקִבְּל֣וּ")],
    (10, 1): [("אחשרש", "אֲחַשְׁוֵר֧וֹשׁ")],
}
# Verses with a qere reading and no ketiv word: none in Esther.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Esther.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(1, 13), (1, 14)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 6), (5, 7), (8, 17), (9, 2), (9, 28),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Esth.xml, 1..10).
EXPECTED_PASEQ_BY_CHAPTER = [8, 2, 3, 1, 2, 0, 1, 3, 5, 2]
EXPECTED_MAQQEF_BY_CHAPTER = [16, 21, 13, 15, 13, 13, 9, 12, 26, 3]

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
EXPECTED_EST_ENTRY = {
    "code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT",
    "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167,
    "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json",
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
    """Reading text only (qere at the ketiv slot), same rules as build_est_data.py.

    Esther has no qere-only and no ketiv-only verse.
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
    ap.add_argument("--data", default="data/books/est.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Esth.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Esther
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Esther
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
    est_entries = [b for b in entries if b.get("code") == "EST" or b.get("slug") == "est"]
    check("index has exactly one EST entry", len(est_entries) == 1, str(len(est_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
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
        check("NEH is the sixteenth entry (after EZR, before EST/NT) and unchanged", len(entries) > 15 and entries[15] == EXPECTED_NEH_ENTRY,
              str(entries[15] if len(entries) > 15 else None))
        check("EST is the seventeenth entry (after NEH, before NT)", len(entries) > 16 and entries[16].get("slug") == "est",
              str(entries[16].get("slug") if len(entries) > 16 else None))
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
        check("index NEH entry unchanged (chapters 13, verse_slots 406, 405 he)", neh_entries[0] == EXPECTED_NEH_ENTRY, str(neh_entries[0]))
    if est_entries:
        entry = est_entries[0]
        check("index EST path", entry.get("path") == "data/books/est.json")
        check("index EST slug", entry.get("slug") == "est")
        check("index EST name", entry.get("name") == "에스더")
        check("index EST name_en", entry.get("name_en") == "Esther")
        check("index EST testament OT", entry.get("testament") == "OT")
        check("index EST chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index EST total_chapters == 10", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index EST is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index EST editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index EST he_is_translation = false", entry.get("he_is_translation") is False)
        check("index EST verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index EST ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index EST he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index EST entry equals expected (complete 10 chapters, 167 slots, 167 he)", entry == EXPECTED_EST_ENTRY, str(entry))

    check("book code EST", data["book"]["code"] == "EST")
    check("book slug est", data["book"]["slug"] == "est")
    check("book name 에스더", data["book"]["name"] == "에스더")
    check("book name_en Esther", data["book"].get("name_en") == "Esther")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 10", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is the complete batch boundary {BATCH_BOUNDARIES} (10 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at the complete batch boundary: is_partial false (10/10 complete)", loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False,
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='EST'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Esth.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_EST_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Esth"]', OSIS_NS)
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
    check(f"verse-number difference verses (he_ref + he_note): 0 slots in 1..{loaded_n} (1:1 in every chapter)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check("WLC verse count matches slots minus he_omitted", total_he == total_slots - len(expected_he_omitted),
          f"{total_he} vs {total_slots - len(expected_he_omitted)}")
    check("KRV verse count matches slots minus ko omitted", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Esther: ko none, he none)",
          omitted_found == expected_omitted and he_omitted_found == expected_he_omitted,
          f"ko {omitted_found} he {he_omitted_found}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
        "he_omitted": [{"chapter": c, "verse": v} for c, v in he_omitted_found],
    }, str(data["counts"]))
    check("every verse with Hebrew has Hebrew letters (167, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse with Hebrew has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse with Hebrew ends with sof pasuq (WLC 4.20 Esther 167/167, no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Esther 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Esther)",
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
        check("sqlite EST rows == 167", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Esth.xml (reading text, slot mapping)", he_mismatch == 0, str(he_mismatch))
        check("Esth.xml WLC verses == 167", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (chapters 1..{loaded_n})",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Esther 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Esther 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Esther 1..{loaded_n}: KRV rows == slots minus ko omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Esther 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_est = json.dumps(data, ensure_ascii=False)
    check("est.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_est and '\"badge\":\"번역본\"' not in raw_est)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_EST_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("est.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 6), (1, 13), (1, 14), (1, 16), (1, 22), (2, 23), (3, 4),
        (4, 7), (5, 7), (6, 14), (7, 10), (8, 1), (8, 7), (8, 13), (8, 17),
        (9, 2), (9, 15), (9, 18), (9, 19), (9, 27), (9, 28), (9, 32),
        (10, 1), (10, 2), (10, 3),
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
    check("bracketed verses in loaded Esther chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (1:13 open · 1:14 close — two verses)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:6·5:7·8:17·9:2·9:28 — 5 verses)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Esther chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Esther chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Esther chapters (1961): none, matches expected", period_found == [],
          str(period_found))

    check("1:1 Korean text (이 일은 아하수에로왕 때에 된 것이니 … 일백 이십 칠도를 치리하는 왕이라)",
          vmap.get((1, 1), {}).get("ko") == "이 일은 아하수에로왕 때에 된 것이니 아하수에로는 인도로 구스까지 일백 이십 칠도를 치리하는 왕이라",
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (וַיְהִ֖י בִּימֵ֣י אֲחַשְׁוֵר֑וֹשׁ … מְדִינָֽה׃)",
          vmap.get((1, 1), {}).get("he") == "וַיְהִ֖י בִּימֵ֣י אֲחַשְׁוֵר֑וֹשׁ ה֣וּא אֲחַשְׁוֵר֗וֹשׁ הַמֹּלֵךְ֙ מֵהֹ֣דּוּ וְעַד־כּ֔וּשׁ שֶׁ֛בַע וְעֶשְׂרִ֥ים וּמֵאָ֖ה מְדִינָֽה׃",
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 22 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 22 and data["chapters"][0]["ko_count"] == 22
          and data["chapters"][0]["he_count"] == 22
          and data["chapters"][0]["omitted_ko_verses"] == []
          and data["chapters"][0]["omitted_he_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses", "omitted_he_verses")}))
    x116 = vmap.get((1, 16), {})
    check("1:16 ketiv/qere: ketiv מומכן (slash removed) → qere מְמוּכָ֗ן, he carries qere not ketiv, he_note carries both",
          x116.get("ketiv") == "מומכן" and x116.get("qere") == "מְמוּכָ֗ן"
          and "מְמוּכָ֗ן" in x116.get("he", "") and "מומכן" not in x116.get("he", "")
          and "케티브" in x116.get("he_note", "") and "מודכם" not in x116.get("he_note", ""),
          str(x116)[:260])
    check("1:6 Korean text keeps all 5 commas (백색, 녹색, 청색 … 화반석, 백석, 운모석, 흑석을 …)",
          vmap.get((1, 6), {}).get("ko") == "백색, 녹색, 청색 휘장을 자색 가는 베줄로 대리석 기둥 은고리에 매고 금과 은으로 만든 걸상을 화반석, 백석, 운모석, 흑석을 깐 땅에 진설하고",
          str(vmap.get((1, 6), {}).get("ko")))
    check("1:13 Korean text opens parenthesis (… 박사들에게 묻되 (왕이 규례와 법률을 아는 자에게 묻는 전례가 있는데) and 1:14 closes it (… 므무간이라))",
          vmap.get((1, 13), {}).get("ko") == "왕이 사례를 아는 박사들에게 묻되 (왕이 규례와 법률을 아는 자에게 묻는 전례가 있는데"
          and vmap.get((1, 14), {}).get("ko") == "때에 왕에게 가까이 하여 왕의 기색을 살피며 나라 첫자리에 앉은 자는 바사와 메대의 일곱 방백 곧 가르스나와 세달과 아드마다와 다시스와 메레스와 마르스나와 므무간이라)",
          (vmap.get((1, 13), {}).get("ko"), vmap.get((1, 14), {}).get("ko", "")[-14:]))
    x34 = vmap.get((3, 4), {})
    check("3:4 ketiv/qere: ketiv באמרם (morpheme slashes removed from ב/אמר/ם) → qere כְּאָמְרָ֤ם",
          x34.get("ketiv") == "באמרם" and x34.get("qere") == "כְּאָמְרָ֤ם" and "כְּאָמְרָ֤ם" in x34.get("he", ""),
          str(x34)[:240])
    x47 = vmap.get((4, 7), {})
    check("4:7 ketiv/qere: ketiv ביהודיים → qere בַּיְּהוּדִ֖ים (slash removed from ב/יהודיים)",
          x47.get("ketiv") == "ביהודיים" and x47.get("qere") == "בַּיְּהוּדִ֖ים" and "בַּיְּהוּדִ֖ים" in x47.get("he", ""),
          str(x47)[:240])
    x57 = vmap.get((5, 7), {})
    check("5:7 Korean comma kept (나의 소청, 나의 요구가 이러하니이다)",
          x57.get("ko") == "에스더가 대답하여 가로되 나의 소청, 나의 요구가 이러하니이다", str(x57.get("ko")))
    for ref, ket, qer in [((8, 1), "היהודיים", "הַיְּהוּדִ֑ים"), ((8, 7), "ביהודיים", "בַּיְּהוּדִֽים"),
                          ((9, 15), "היהודיים", "הַיְּהוּדִ֣ים"), ((9, 18), "והיהודיים", "וְהַיְּהוּדִ֣ים"),
                          ((9, 19), "הפרוזים", "הַפְּרָזִ֗ים"), ((9, 27), "וקבל", "וְקִבְּל֣וּ")]:
        xq = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket} → qere {qer}, he carries qere",
              xq.get("ketiv") == ket and xq.get("qere") == qer and qer in xq.get("he", "")
              and "케티브" in xq.get("he_note", ""), str(xq)[:220])
    x813 = vmap.get((8, 13), {})
    check("8:13 ketiv/qere two pairs: ketiv היהודיים עתודים, qere הַיְּהוּדִ֤ים עֲתִידִים֙",
          x813.get("ketiv") == "היהודיים עתודים" and x813.get("qere") == "הַיְּהוּדִ֤ים עֲתִידִים֙"
          and "הַיְּהוּדִ֤ים" in x813.get("he", "") and "עֲתִידִים֙" in x813.get("he", ""),
          str(x813)[:260])
    check("8:17 Korean comma kept (각 도, 각 읍에서)", "," in vmap.get((8, 17), {}).get("ko", "")
          and vmap.get((8, 17), {}).get("ko", "").startswith("왕의 조명이 이르는 각 도, 각 읍에서"), str(vmap.get((8, 17), {}).get("ko"))[:60])
    check("9:2 · 9:28 Korean commas kept (각 도, 각 읍)", "," in vmap.get((9, 2), {}).get("ko", "") and "," in vmap.get((9, 28), {}).get("ko", "")
          and "각 도, 각 읍" in vmap.get((9, 2), {}).get("ko", "") and vmap.get((9, 28), {}).get("ko", "").startswith("각 도, 각 읍, 각 집에서"))
    x101 = vmap.get((10, 1), {})
    check("10:1 ketiv/qere: ketiv אחשרש → qere אֲחַשְׁוֵר֧וֹשׁ (앞 절 9:27의 וְקִבְּל֣וּ와 함께), Korean 아하수에로왕이 그 본토와 바다 섬들로 공을 바치게 하였더라",
          x101.get("ketiv") == "אחשרש" and x101.get("qere") == "אֲחַשְׁוֵר֧וֹשׁ"
          and x101.get("he", "").startswith("וַיָּשֶׂם֩ הַמֶּ֨לֶךְ אֲחַשְׁוֵר֧וֹשׁ ׀ מַ֛ס עַל־הָאָ֖רֶץ")
          and x101.get("ko") == "아하수에로왕이 그 본토와 바다 섬들로 공을 바치게 하였더라",
          str(x101)[:260])
    check("10:3 Korean text (last verse of Esther — 유다인 모르드개가 아하수에로왕의 다음이 되고 … 그 모든 종족을 안위하였더라)",
          vmap.get((10, 3), {}).get("ko") == "유다인 모르드개가 아하수에로왕의 다음이 되고 유다인 중에 존대하여 그 허다한 형제에게 굄을 받고 그 백성의 이익을 도모하며 그 모든 종족을 안위하였더라",
          str(vmap.get((10, 3), {}).get("ko")))
    check("10:3 WLC Hebrew text (last verse of Esther — כִּ֣י ׀ מָרְדֳּכַ֣י הַיְּהוּדִ֗י מִשְׁנֶה֙ לַמֶּ֣לֶךְ … לְכָל־זַרְעֽוֹ׃)",
          vmap.get((10, 3), {}).get("he") == "כִּ֣י ׀ מָרְדֳּכַ֣י הַיְּהוּדִ֗י מִשְׁנֶה֙ לַמֶּ֣לֶךְ אֲחַשְׁוֵר֔וֹשׁ וְגָדוֹל֙ לַיְּהוּדִ֔ים וְרָצ֖וּי לְרֹ֣ב אֶחָ֑יו דֹּרֵ֥שׁ טוֹב֙ לְעַמּ֔וֹ וְדֹבֵ֥ר שָׁל֖וֹם לְכָל־זַרְעֽוֹ׃",
          str(vmap.get((10, 3), {}).get("he")))
    check("complete state: 10/10 chapters, is_partial false, total_chapters 10 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 10 and data["book"]["total_chapters"] == 10
          and est_entries and est_entries[0].get("is_partial") is False
          and est_entries[0].get("chapters") == 10,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..10: 22, 23, 15, 17, 14, 14, 10, 17, 32, 3 verse slots (167; KRV 167)",
          [c["verse_count"] for c in data["chapters"]] == [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
          and [c["ko_count"] for c in data["chapters"]] == [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
          and sum(c["verse_count"] for c in data["chapters"]) == 167
          and sum(c["ko_count"] for c in data["chapters"]) == 167,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..10: he_count 22, 23, 15, 17, 14, 14, 10, 17, 32, 3 (167; no he_omitted)",
          [c["he_count"] for c in data["chapters"]] == [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
          and sum(c["he_count"] for c in data["chapters"]) == 167
          and not any(v.get("he_omitted") is True for c in data["chapters"] for v in c["verses"]),
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    check("whole book: 167/167 Hebrew slots end with sof pasuq · paseq 27 verses · maqqef 141 verses",
          sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and ends_with_sof_pasuq(x["he"])) == 167
          and sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and PASEQ in x["he"]) == 27
          and sum(1 for c in data["chapters"] for x in c["verses"] if x.get("he") and MAQQEF in x["he"]) == 141,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if x.get('he') and MAQQEF in x['he'])}")
    check("paseq by chapter 1..10 = 8, 2, 3, 1, 2, 0, 1, 3, 5, 2 · maqqef = 16, 21, 13, 15, 13, 13, 9, 12, 26, 3",
          [sum(1 for x in c["verses"] if x.get("he") and PASEQ in x["he"]) for c in data["chapters"]] == [8, 2, 3, 1, 2, 0, 1, 3, 5, 2]
          and [sum(1 for x in c["verses"] if x.get("he") and MAQQEF in x["he"]) for c in data["chapters"]] == [16, 21, 13, 15, 13, 13, 9, 12, 26, 3],
          f"{[sum(1 for x in c['verses'] if x.get('he') and PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if x.get('he') and MAQQEF in x['he']) for c in data['chapters']]}")
    check("whole book totals: 167 slots · 167 KRV · 167 WLC · ko_omitted 0 · he_omitted 0",
          total_slots == 167 and total_ko == 167 and total_he == 167 and omitted_found == []
          and he_omitted_found == [] and sof_pasuq_missing == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Esther 1..10 = 11 verses / 12 pairs (1:16·3:4·4:7·8:1·8:7·8:13·9:15·9:18·9:19·9:27·10:1)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys())
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 12,
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check("qere-only verses in Esther 1..10: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Esther 1..10: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at ketiv/qere (11) verses, none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x)
          == sorted(set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()) | set(EXPECTED_HE_OMITTED_ALL)),
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ (set(EXPECTED_QERE.keys()) | set(EXPECTED_HE_REF.keys()) | set(EXPECTED_HE_OMITTED_ALL)))[:5]))

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(EXPECTED_QERE.keys())
    check("ketiv/qere verses in Esther 1..10 match expected (11 verses)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
              "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    he_ref_in_data = sorted(ref for ref, x in vmap.items() if "he_ref" in x)
    check("he_ref verses in Esther 1..10: none (aligned 1:1 with WLC in every chapter)", he_ref_in_data == [] and EXPECTED_HE_REF == {},
          f"{len(he_ref_in_data)}")
    check("he_omitted verses in loaded Esther chapters: none",
          he_omitted_found == expected_he_omitted and expected_he_omitted == [], f"{he_omitted_found} vs {expected_he_omitted}")
    check("ko_omitted verses in loaded Esther chapters: none",
          omitted_found == expected_omitted and expected_omitted == [], f"{omitted_found} vs {expected_omitted}")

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
