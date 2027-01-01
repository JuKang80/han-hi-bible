#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Judges sequential data (data/books/jdg.json).

Two batches: batch 1 = chapters 1..10 (is_partial true, total_chapters 21) and
final batch 2 = cumulative chapters 1..21 (is_partial false, complete — the
current state of data/books/jdg.json).

Checks (exit non-zero on any failure):
  1. index.json JDG entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 21, is_partial) + jdg.json structure,
     chapters 1..N, contiguous verse numbers; GEN first, EXO second, LEV third,
     NUM fourth, DEU fifth, JOS sixth, JDG seventh (after JOS, before the New
     Testament) and the 27 NT entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses — Judges has no omission (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 Judges has no exception
     (618/618 verses in the whole book; 320/320 in chapters 1..10).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 618 Judges rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Judg.xml (openscriptures/morphhb, when --wlc is given) — chapters 1..21
     are aligned 1:1 with WLC verse numbers (no he_ref anywhere in the book).
     Every WLC verse 1..N is used once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Judges 1..10: 320 WLC verses / 320 KRV rows
     · 320 slots; whole book: 618 WLC verses / 618 KRV rows · 618 slots,
     21 chapters).
  8. The comma verses (chapters 1..10: 5:10, 5:11, 6:3, 7:18, 8:19, 9:11, 9:29;
     chapters 11..21: 15:16, 16:29, 18:19, 20:10, 21:19, 21:24) are kept
     verbatim; parentheses only at 20:27..28; Judges 1..21 has no square
     brackets, 낫표 or ellipsis.
  9. Ketiv/qere: chapters 1..10 have seven verses (seven pairs) — 1:27 (ישב /
     יֹשְׁבֵ֨י), 4:11 (בצענים / בְּצַעֲנַנִּ֖ים), 6:5 (יבאו / וּבָ֤אוּ),
     7:13 (צלול / צְלִ֜יל), 7:21 (ויניסו / וַיָּנֽוּסוּ), 9:8 (מלוכה / מָלְכָ֥ה),
     9:12 (מלוכי / מָלְכִ֥י). Chapters 11..21 add eleven verses (11:37, 13:17,
     16:18, 16:21, 16:25 — two pairs —, 16:26, 17:2, 19:3, 19:25, 21:20,
     21:22) = 18 verses / 19 pairs in the whole book; a ketiv phrase כי טוב at
     16:25 belongs to one qere כְּט֣וֹב, and the 20:13 qere with no ketiv is
     reading text only. `he` carries the qere reading and the verse keeps
     ketiv, qere and he_note fields.
 10. Versification: chapters 1..21 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the ketiv/qere verses).
 11. Special marks (WLC 4.20 Judges 1..21):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4) anywhere
       in Judges;
     - no large/small letters anywhere in Judges (a suspended nun at 18:30 is
       inline word text inside מְנַשֶּׁ֜ה);
     - paseq / maqqef presence by chapter as pinned from the source (1..21:
       paseq 1, 5, 2, 1, 0, 3, 1, 1, 2, 2, 4, 2, 1, 3, 1, 4, 0, 4, 3, 7, 3 ·
       maqqef 32, 21, 27, 23, 16, 38, 24, 32, 53, 15, 37, 13, 24, 13, 17, 29,
       12, 31, 27, 44, 23);
     - no-sof-pasuq exceptions: none in the whole book.

Usage:
  python3 scripts/verify_jdg_data.py \\
      --data data/books/jdg.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Judg.xml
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
EXPECTED_WLC_JDG_SHA256 = "59de5f6b196352145901d9894def7b9518a0417bbaa2a77f2ce7f91196a52807"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 618
EXPECTED_KRV_VERSES = 618
TOTAL_CHAPTERS = 21
BATCH_CHAPTERS = 21
BATCH_BOUNDARIES = (10, 21)
# WLC Judg.xml chapter verse counts for all 21 chapters (618 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    36, 23, 31, 24, 31, 40, 25, 35, 57, 18,
    40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25,
]
# KRV 1961 chapter verse counts (pinned sqlite has all 618 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    36, 23, 31, 24, 31, 40, 25, 35, 57, 18,
    40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    36, 23, 31, 24, 31, 40, 25, 35, 57, 18,
    40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    All chapters 1..21 are aligned 1:1 with WLC.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences in chapters 1..21: none (aligned 1:1).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere in Judges 1..21 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 18 verses / 19 pairs
# (1..10: 7 verses / 7 pairs · 11..21: 11 verses / 12 pairs).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 27): [("ישב", "יֹשְׁבֵ֨י")],
    (4, 11): [("בצענים", "בְּצַעֲנַנִּ֖ים")],
    (6, 5): [("יבאו", "וּבָ֤אוּ")],
    (7, 13): [("צלול", "צְלִ֜יל")],
    (7, 21): [("ויניסו", "וַיָּנֽוּסוּ")],
    (9, 8): [("מלוכה", "מָלְכָ֥ה")],
    (9, 12): [("מלוכי", "מָלְכִ֥י")],
    (11, 37): [("ורעיתי", "וְרֵעוֹתָֽי")],
    (13, 17): [("דבריך", "דְבָרְךָ֖")],
    (16, 18): [("לה", "לִ֖י")],
    (16, 21): [("האסירים", "הָאֲסוּרִֽים")],
    (16, 25): [("כי טוב", "כְּט֣וֹב"), ("האסירים", "הָאֲסוּרִ֗ים")],
    (16, 26): [("והימשני", "וַהֲמִשֵׁ֨נִי֙")],
    (17, 2): [("ואתי", "וְאַ֤תְּ")],
    (19, 3): [("להשיבו", "לַהֲשִׁיבָ֔הּ")],
    (19, 25): [("בעלות", "כַּעֲל֥וֹת")],
    (21, 20): [("ויצו", "וַיְצַוּ֕וּ")],
    (21, 22): [("לרוב", "לָרִ֣יב")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(20, 27), (20, 28)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (5, 10), (5, 11), (6, 3), (7, 18), (8, 19), (9, 11), (9, 29),
    (15, 16), (16, 29), (18, 19), (20, 10), (21, 19), (21, 24),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Judg.xml, 1..21).
EXPECTED_PASEQ_BY_CHAPTER = [1, 5, 2, 1, 0, 3, 1, 1, 2, 2, 4, 2, 1, 3, 1, 4, 0, 4, 3, 7, 3]
EXPECTED_MAQQEF_BY_CHAPTER = [32, 21, 27, 23, 16, 38, 24, 32, 53, 15, 37, 13, 24, 13, 17, 29, 12, 31, 27, 44, 23]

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
    """Reading text only (qere at the ketiv slot), same rules as build_jdg_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            wtxt = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
            )
            append_word(out, wtxt.strip().replace("/", ""), after_maqqef)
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
            if rdg is not None:
                append_word(out, "".join(rdg.itertext()).strip().replace("/", ""), after_maqqef)
                after_maqqef = False
    return "".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/jdg.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Judg.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Judges
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Judges
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    jdg_entries = [b for b in entries if b.get("code") == "JDG" or b.get("slug") == "jdg"]
    check("index has exactly one JDG entry", len(jdg_entries) == 1, str(len(jdg_entries)))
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
        check("JDG is the seventh entry (after JOS, before RUT/NT)", len(entries) > 6 and entries[6].get("slug") == "jdg",
              str(entries[6].get("slug") if len(entries) > 6 else None))
        check("RUT is the eighth entry (after JDG, before NT)", len(entries) > 7 and entries[7].get("slug") == "rut",
              str(entries[7].get("slug") if len(entries) > 7 else None))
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
    if jdg_entries:
        entry = jdg_entries[0]
        check("index JDG path", entry.get("path") == "data/books/jdg.json")
        check("index JDG slug", entry.get("slug") == "jdg")
        check("index JDG name", entry.get("name") == "사사기")
        check("index JDG name_en", entry.get("name_en") == "Judges")
        check("index JDG testament OT", entry.get("testament") == "OT")
        check("index JDG chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index JDG total_chapters == 21", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index JDG is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index JDG editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index JDG he_is_translation = false", entry.get("he_is_translation") is False)
        check("index JDG verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index JDG ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index JDG he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code JDG", data["book"]["code"] == "JDG")
    check("book slug jdg", data["book"]["slug"] == "jdg")
    check("book name 사사기", data["book"]["name"] == "사사기")
    check("book name_en Judges", data["book"].get("name_en") == "Judges")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 21", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (10 partial · 21 complete)", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (true for 10, false for 21)", loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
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

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='JDG'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Judg.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_JDG_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Judg"]', OSIS_NS)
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
            expected_q = EXPECTED_QERE.get(ref)
            if expected_q is not None:
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                for k_i, q_i in expected_q:
                    if q_i not in he or k_i in he.replace(q_i, ""):
                        notes.append(f"he does not carry qere reading at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            # verse-number difference note (KRV ref vs WLC ref)
            if expected_ref_str is not None:
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
            elif "he_note" in x and expected_q is None:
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
    check(f"verse-number difference verses (he_ref + he_note): none in 1..{loaded_n} (aligned 1:1 with WLC)",
          sorted(he_ref_found) == expected_refs,
          f"{sorted(he_ref_found)[:5]} vs {expected_refs[:5]} ({len(he_ref_found)} vs {len(expected_refs)})")
    check(f"chapters 1..{loaded_n} are aligned 1:1 with WLC (no he_ref)",
          not any("he_ref" in x for ch in data["chapters"][:loaded_n] for x in ch["verses"]),
          str(he_ref_found[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Judges: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 Judges has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Judges 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Judges)",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] if wlc_src is not None else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite JDG rows == 618", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Judg.xml (reading text, 1:1 versification)", he_mismatch == 0, str(he_mismatch))
        check("Judg.xml WLC verses == 618", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (chapters 1..{loaded_n} aligned 1:1)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Judg 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Judges 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Judges 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Judges 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_jdg = json.dumps(data, ensure_ascii=False)
    check("jdg.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_jdg and '\"badge\":\"번역본\"' not in raw_jdg)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_JDG_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("jdg.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 27), (1, 36),
        (2, 1), (2, 12), (2, 23),
        (3, 1), (3, 25), (4, 1), (4, 11), (4, 17), (4, 24),
        (5, 1), (5, 10), (5, 11), (5, 31),
        (6, 1), (6, 3), (6, 5), (6, 34), (6, 40),
        (7, 1), (7, 13), (7, 18), (7, 21), (7, 25),
        (8, 1), (8, 19), (8, 35),
        (9, 1), (9, 7), (9, 8), (9, 11), (9, 12), (9, 29), (9, 57),
        (10, 1), (10, 18),
    ]
    for ref in spot:
        if ref[0] > loaded_n:
            continue
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko'] if x['ko'] is not None else '(개역한글 미수록)'}")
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
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Judges chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Judges chapters match expected (20:27·20:28 only; none in 1..10)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1..10: 5:10·5:11·6:3·7:18·8:19·9:11·9:29 · 11..21: 15:16·16:29·18:19·20:10·21:19·21:24)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Judges chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Judges chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse — 여호수아가 죽은 후에 …)",
              vmap.get((1, 1), {}).get("ko") == "여호수아가 죽은 후에 이스라엘 자손이 여호와께 묻자와 가로되 우리 중 누가 먼저 올라가서 가나안 사람과 싸우리이까",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (וַיְהִ֗י אַחֲרֵי֙ מ֣וֹת יְהוֹשֻׁ֔עַ … בּֽוֹ׃)",
              vmap.get((1, 1), {}).get("he") == "וַיְהִ֗י אַחֲרֵי֙ מ֣וֹת יְהוֹשֻׁ֔עַ וַֽיִּשְׁאֲלוּ֙ בְּנֵ֣י יִשְׂרָאֵ֔ל בַּיהוָ֖ה לֵאמֹ֑ר מִ֣י יַעֲלֶה־לָּ֧נוּ אֶל־הַֽכְּנַעֲנִ֛י בַּתְּחִלָּ֖ה לְהִלָּ֥חֶם בּֽוֹ׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (여호와께서 가라사대 유다가 올라갈찌니라 …)",
              vmap.get((1, 2), {}).get("ko") == "여호와께서 가라사대 유다가 올라갈찌니라 보라 내가 이 땅을 그 손에 붙였노라 하시니라",
              str(vmap.get((1, 2), {}).get("ko")))
        x127 = vmap.get((1, 27), {})
        check("1:27 ketiv/qere: ketiv ישב, qere יֹשְׁבֵ֨י kept",
              x127.get("ketiv") == "ישב" and x127.get("qere") == "יֹשְׁבֵ֨י", str(x127)[:200])
        check("1:27 he carries qere reading (יֹשְׁבֵ֨י) and not the ketiv",
              "יֹשְׁבֵ֨י" in x127.get("he", "") and "ישב" not in x127.get("he", ""), x127.get("he", ""))
        check("1:36 Korean text (last verse of chapter 1)",
              vmap.get((1, 36), {}).get("ko") == "아모리 사람의 지계는 아그랍빔 비탈의 바위부터 그 위였더라",
              str(vmap.get((1, 36), {}).get("ko")))
        check(f"he_note only at ketiv/qere verses in loaded chapters ({sum(1 for r in EXPECTED_QERE if r[0] <= loaded_n)} verses)",
              sorted(ref for ref, x in vmap.items() if "he_note" in x)
              == sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n),
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x)[:20]))
    if loaded_n >= 2:
        check("2:1 Korean text (여호와의 사자가 길갈에서부터 보김에 이르러 …)",
              vmap.get((2, 1), {}).get("ko", "").startswith("여호와의 사자가 길갈에서부터 보김에 이르러 가로되"),
              str(vmap.get((2, 1), {}).get("ko"))[:50])
        check("2:1 WLC Hebrew text (וַיַּ֧עַל מַלְאַךְ־יְהוָ֛ה מִן־הַגִּלְגָּ֖ל …)",
              vmap.get((2, 1), {}).get("he", "").startswith("וַיַּ֧עַל מַלְאַךְ־יְהוָ֛ה מִן־הַגִּלְגָּ֖ל"),
              str(vmap.get((2, 1), {}).get("he"))[:60])
        check("2:23 Korean text (last verse of chapter 2)",
              vmap.get((2, 23), {}).get("ko") == "그 열국을 머물러두사 속히 쫓아내지 아니하시며 여호수아의 손에 붙이지 아니하셨음이 이를 인함이었더라",
              str(vmap.get((2, 23), {}).get("ko")))
        check("chapter 2 has 23 verses, aligned 1:1 (no he_ref), no omission",
              data["chapters"][1]["verse_count"] == 23 and data["chapters"][1]["ko_count"] == 23
              and data["chapters"][1]["omitted_ko_verses"] == [],
              str({k: data["chapters"][1][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    if loaded_n >= 3:
        check("3:1 Korean text (여호와께서 가나안 전쟁을 알지 못한 이스라엘을 시험하려 하시며)",
              vmap.get((3, 1), {}).get("ko") == "여호와께서 가나안 전쟁을 알지 못한 이스라엘을 시험하려 하시며",
              str(vmap.get((3, 1), {}).get("ko")))
        check("3:25 Korean text (last verse of chapter 3)",
              vmap.get((3, 25), {}).get("ko") == "그들이 오래 기다려도 왕이 다락문을 열지 아니하는지라 열쇠를 취하여 열고 본즉 자기 주가 이미 죽어 땅에 엎드러졌더라",
              str(vmap.get((3, 25), {}).get("ko")))
        check("chapter 3 has 31 verses, aligned 1:1 (no he_ref)", data["chapters"][2]["verse_count"] == 31)
    if loaded_n >= 4:
        x411 = vmap.get((4, 11), {})
        check("4:11 ketiv/qere: ketiv בצענים, qere בְּצַעֲנַנִּ֖ים kept",
              x411.get("ketiv") == "בצענים" and x411.get("qere") == "בְּצַעֲנַנִּ֖ים", str(x411)[:200])
        check("4:11 he carries qere reading (בְּצַעֲנַנִּ֖ים) and not the ketiv",
              "בְּצַעֲנַנִּ֖ים" in x411.get("he", "") and "בצענים" not in x411.get("he", ""), x411.get("he", ""))
        check("4:17 Korean text (시스라가 도보로 도망하여 …)",
              vmap.get((4, 17), {}).get("ko", "").startswith("시스라가 도보로 도망하여 겐 사람 헤벨의 아내 야엘의 장막에 이르렀으니"),
              str(vmap.get((4, 17), {}).get("ko"))[:50])
        check("4:24 Korean text (last verse of chapter 4)",
              vmap.get((4, 24), {}).get("ko") == "이스라엘 자손의 손이 가나안 왕 야빈을 점점 더 이기어서 마침내 가나안 왕 야빈을 진멸하였더라",
              str(vmap.get((4, 24), {}).get("ko")))
        check("chapter 4 has 24 verses, aligned 1:1 (no he_ref)", data["chapters"][3]["verse_count"] == 24)
    if loaded_n >= 5:
        check("5:10 Korean text keeps comma (흰 나귀를 탄 자들, 귀한 화문석에 앉은 자들, 길에 행하는 자들아 …)",
              vmap.get((5, 10), {}).get("ko") == "흰 나귀를 탄 자들, 귀한 화문석에 앉은 자들, 길에 행하는 자들아 선파할찌어다",
              str(vmap.get((5, 10), {}).get("ko")))
        check("5:11 Korean text keeps comma (활쏘는 자의 지꺼림에서, 멀리 떨어진 물 긷는 곳에서도 …)",
              vmap.get((5, 11), {}).get("ko", "").startswith("활쏘는 자의 지꺼림에서, 멀리 떨어진 물 긷는 곳에서도"),
              str(vmap.get((5, 11), {}).get("ko"))[:50])
        check("5:31 Korean text (last verse of chapter 5)",
              vmap.get((5, 31), {}).get("ko") == "여호와여 주의 대적은 다 이와 같이 망하게 하시고 주를 사랑하는 자는 해가 힘있게 돋음 같게 하시옵소서 하니라 그 땅이 사십년 동안 태평하였더라",
              str(vmap.get((5, 31), {}).get("ko"))[-50:])
        check("chapter 5 has 31 verses, aligned 1:1 (no he_ref)", data["chapters"][4]["verse_count"] == 31)
    if loaded_n >= 6:
        check("6:3 Korean text keeps comma (미디안 사람, 아말렉 사람, 동방 사람이 치러 올라와서)",
              vmap.get((6, 3), {}).get("ko") == "이스라엘이 파종한 때면 미디안 사람, 아말렉 사람, 동방 사람이 치러 올라와서",
              str(vmap.get((6, 3), {}).get("ko")))
        x65 = vmap.get((6, 5), {})
        check("6:5 ketiv/qere: ketiv יבאו, qere וּבָ֤אוּ kept",
              x65.get("ketiv") == "יבאו" and x65.get("qere") == "וּבָ֤אוּ", str(x65)[:200])
        check("6:5 he carries qere reading (וּבָ֤אוּ) and not the ketiv",
              "וּבָ֤אוּ" in x65.get("he", "") and "יבאו" not in x65.get("he", ""), x65.get("he", ""))
        check("6:34 Korean text (여호와의 신이 기드온에게 강림하시니 …)",
              vmap.get((6, 34), {}).get("ko") == "여호와의 신이 기드온에게 강림하시니 기드온이 나팔을 불매 아비에셀 족속이 다 모여서 그를 좇고",
              str(vmap.get((6, 34), {}).get("ko")))
        check("6:40 Korean text (last verse of chapter 6)",
              vmap.get((6, 40), {}).get("ko") == "이 밤에 하나님이 그대로 행하시니 곧 양털만 마르고 사면 땅에는 다 이슬이 있었더라",
              str(vmap.get((6, 40), {}).get("ko"))[-40:])
        check("chapter 6 has 40 verses, aligned 1:1 (no he_ref)", data["chapters"][5]["verse_count"] == 40)
    if loaded_n >= 7:
        x713 = vmap.get((7, 13), {})
        check("7:13 ketiv/qere: ketiv צלול, qere צְלִ֜יל kept",
              x713.get("ketiv") == "צלול" and x713.get("qere") == "צְלִ֜יל", str(x713)[:200])
        check("7:13 he carries qere reading (צְלִ֜יל) and not the ketiv",
              "צְלִ֜יל" in x713.get("he", "") and "צלול" not in x713.get("he", ""), x713.get("he", ""))
        check("7:18 Korean text keeps comma (여호와를 위하라, 기드온을 위하라)",
              vmap.get((7, 18), {}).get("ko") == "나와 나를 좇는 자가 다 나팔을 불거든 너희도 그 진 사면에서 또한 나팔을 불며 이르기를 여호와를 위하라, 기드온을 위하라 하라 하니라",
              str(vmap.get((7, 18), {}).get("ko")))
        x721 = vmap.get((7, 21), {})
        check("7:21 ketiv/qere: ketiv ויניסו, qere וַיָּנֽוּסוּ kept",
              x721.get("ketiv") == "ויניסו" and x721.get("qere") == "וַיָּנֽוּסוּ", str(x721)[:200])
        check("7:21 he carries qere reading (וַיָּנֽוּסוּ) and not the ketiv",
              "וַיָּנֽוּסוּ" in x721.get("he", "") and "ויניסו" not in x721.get("he", ""), x721.get("he", ""))
        check("7:25 Korean text (last verse of chapter 7)",
              vmap.get((7, 25), {}).get("ko") == "또 미디안 두 방백 오렙과 스엡을 사로잡아 오렙은 오렙 바위에서 죽이고 스엡은 스엡 포도주 틀에서 죽이고 미디안 사람을 추격하고 오렙과 스엡의 머리를 가지고 요단 저편에서 기드온에게로 나아오니라",
              str(vmap.get((7, 25), {}).get("ko"))[-50:])
        check("chapter 7 has 25 verses, aligned 1:1 (no he_ref)", data["chapters"][6]["verse_count"] == 25)
    if loaded_n >= 8:
        check("8:19 Korean text keeps comma (가로되 그들은 내 형제, 내 어머니의 아들이니라 …)",
              vmap.get((8, 19), {}).get("ko") == "가로되 그들은 내 형제, 내 어머니의 아들이니라 내가 여호와의 사심으로 맹세하노니 너희가 만일 그들을 살렸더면 나도 너희를 죽이지 아니하였으리라 하고",
              str(vmap.get((8, 19), {}).get("ko"))[:80])
        check("8:35 Korean text (last verse of chapter 8)",
              vmap.get((8, 35), {}).get("ko") == "또 여룹바알이라 하는 기드온의 이스라엘에게 베푼 모든 은혜를 따라서 그의 집을 후대치도 아니하였더라",
              str(vmap.get((8, 35), {}).get("ko"))[-50:])
        check("chapter 8 has 35 verses, aligned 1:1 (no he_ref)", data["chapters"][7]["verse_count"] == 35)
    if loaded_n >= 9:
        x97 = vmap.get((9, 7), {})
        check("9:7 Korean text (혹이 요담에게 그 일을 고하매 …)",
              vmap.get((9, 7), {}).get("ko", "").startswith("혹이 요담에게 그 일을 고하매 요담이 그리심산 꼭대기로 가서 서서"),
              str(vmap.get((9, 7), {}).get("ko"))[:50])
        x98 = vmap.get((9, 8), {})
        check("9:8 ketiv/qere: ketiv מלוכה, qere מָלְכָ֥ה kept",
              x98.get("ketiv") == "מלוכה" and x98.get("qere") == "מָלְכָ֥ה", str(x98)[:200])
        check("9:8 he carries qere reading (מָלְכָ֥ה) and not the ketiv",
              "מָלְכָ֥ה" in x98.get("he", "") and "מלוכה" not in x98.get("he", ""), x98.get("he", ""))
        check("9:11 Korean text keeps comma (나의 단것, 나의 아름다운 실과를 …)",
              vmap.get((9, 11), {}).get("ko", "").startswith("무화과나무가 그들에게 이르되 나의 단것, 나의 아름다운 실과를"),
              str(vmap.get((9, 11), {}).get("ko"))[:50])
        x912 = vmap.get((9, 12), {})
        check("9:12 ketiv/qere: ketiv מלוכי, qere מָלְכִ֥י kept",
              x912.get("ketiv") == "מלוכי" and x912.get("qere") == "מָלְכִ֥י", str(x912)[:200])
        check("9:12 he carries qere reading (מָלְכִ֥י) and not the ketiv",
              "מָלְכִ֥י" in x912.get("he", "") and "מלוכי" not in x912.get("he", ""), x912.get("he", ""))
        check("9:29 Korean text keeps comma (아하, 이 백성이 내 수하에 있었더면 …)",
              vmap.get((9, 29), {}).get("ko", "").startswith("아하, 이 백성이 내 수하에 있었더면"),
              str(vmap.get((9, 29), {}).get("ko"))[:40])
        check("9:57 Korean text (last verse of chapter 9)",
              vmap.get((9, 57), {}).get("ko") == "또 세겜 사람들의 모든 악을 하나님이 그들의 머리에 갚으셨으니 여룹바알의 아들 요담의 저주가 그들에게 응하니라",
              str(vmap.get((9, 57), {}).get("ko"))[-50:])
        check("chapter 9 has 57 verses, aligned 1:1 (no he_ref)", data["chapters"][8]["verse_count"] == 57)
    if loaded_n >= 10:
        check("10:1 Korean text (아비멜렉의 후에 잇사갈 사람 도도의 손자 부아의 아들 돌라가 …)",
              vmap.get((10, 1), {}).get("ko", "").startswith("아비멜렉의 후에 잇사갈 사람 도도의 손자 부아의 아들 돌라가 일어나서"),
              str(vmap.get((10, 1), {}).get("ko"))[:50])
        check("10:18 Korean text + WLC Hebrew text (last verse of chapter 10 / batch 1)",
              vmap.get((10, 18), {}).get("ko") == "길르앗 백성과 방백들이 서로 이르되 누가 먼저 나가서 암몬 자손과 싸움을 시작할꼬 그가 길르앗 모든 거민의 머리가 되리라 하니라"
              and vmap.get((10, 18), {}).get("he") == "וַיֹּאמְר֨וּ הָעָ֜ם שָׂרֵ֤י גִלְעָד֙ אִ֣ישׁ אֶל־רֵעֵ֔הוּ מִ֣י הָאִ֔ישׁ אֲשֶׁ֣ר יָחֵ֔ל לְהִלָּחֵ֖ם בִּבְנֵ֣י עַמּ֑וֹן יִֽהְיֶ֣ה לְרֹ֔אשׁ לְכֹ֖ל יֹשְׁבֵ֥י גִלְעָֽד׃",
              str(vmap.get((10, 18), {}).get("ko"))[:60])
        check("chapters 1..10 have 36, 23, 31, 24, 31, 40, 25, 35, 57, 18 verse slots (320; KRV 320)",
              [c["verse_count"] for c in data["chapters"][:10]] == [36, 23, 31, 24, 31, 40, 25, 35, 57, 18]
              and [c["ko_count"] for c in data["chapters"][:10]] == [36, 23, 31, 24, 31, 40, 25, 35, 57, 18]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 320
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 320,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
              not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] <= 10][:5]))
        check("batch 1 chapters 1..10 intact (320 slots, 320 KRV, no omission; first batch)",
              [c["verse_count"] for c in data["chapters"][:10]] == [36, 23, 31, 24, 31, 40, 25, 35, 57, 18]
              and sum(c["verse_count"] for c in data["chapters"][:10]) == 320
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10])
              and data["book"]["total_chapters"] == 21,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / loaded {loaded_n}")
        check("chapters 1..10: 7 ketiv/qere verses (1:27·4:11·6:5·7:13·7:21·9:8·9:12)",
              sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))
              == [(1, 27), (4, 11), (6, 5), (7, 13), (7, 21), (9, 8), (9, 12)],
              str(sorted(r for r, x in vmap.items() if 1 <= r[0] <= 10 and ("ketiv" in x or "qere" in x))))
        check("chapters 1..10: 320/320 verses end with sof pasuq · paseq 18 verses · maqqef 281 verses",
              sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 320
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if PASEQ in x["he"]) == 18
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if MAQQEF in x["he"]) == 281,
              f"sof {sum(1 for c in data['chapters'][:10] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][:10] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][:10] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 1..10 totals: 320 slots · 320 KRV rows · 320 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in data["chapters"][:10]) == 320
              and sum(c["ko_count"] for c in data["chapters"][:10]) == 320
              and sum(1 for c in data["chapters"][:10] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 320
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][:10]),
              f"{[c['verse_count'] for c in data['chapters'][:10]]}")
    if loaded_n >= 11:
        check("11:1 Korean text (길르앗 사람 큰 용사 입다는 …)",
              vmap.get((11, 1), {}).get("ko") == "길르앗 사람 큰 용사 입다는 기생이 길르앗에게 낳은 아들이었고",
              str(vmap.get((11, 1), {}).get("ko"))[:50])
        check("11:1 WLC Hebrew text (וְיִפְתָּ֣ח הַגִּלְעָדִ֗י …)",
              vmap.get((11, 1), {}).get("he", "").startswith("וְיִפְתָּ֣ח הַגִּלְעָדִ֗י הָיָה֙ גִּבּ֣וֹר חַ֔יִל"),
              str(vmap.get((11, 1), {}).get("he"))[:60])
        x1137 = vmap.get((11, 37), {})
        check("11:37 ketiv/qere: ketiv ורעיתי, qere וְרֵעוֹתָֽי kept",
              x1137.get("ketiv") == "ורעיתי" and x1137.get("qere") == "וְרֵעוֹתָֽי", str(x1137)[:200])
        check("11:37 he carries qere reading (וְרֵעוֹתָֽי) and not the ketiv",
              "וְרֵעוֹתָֽי" in x1137.get("he", "") and "ורעיתי" not in x1137.get("he", ""), x1137.get("he", ""))
    if loaded_n >= 13:
        check("13:25 Korean text (last verse of chapter 13)",
              vmap.get((13, 25), {}).get("ko") == "소라와 에스다올 사이 마하네단에서 여호와의 신이 비로소 그에게 감동하시니라",
              str(vmap.get((13, 25), {}).get("ko"))[-50:])
        x1317 = vmap.get((13, 17), {})
        check("13:17 ketiv/qere: ketiv דבריך, qere דְבָרְךָ֖ kept",
              x1317.get("ketiv") == "דבריך" and x1317.get("qere") == "דְבָרְךָ֖", str(x1317)[:200])
        check("13:17 he carries qere reading (דְבָרְךָ֖) and not the ketiv",
              "דְבָרְךָ֖" in x1317.get("he", "") and "דבריך" not in x1317.get("he", ""), x1317.get("he", ""))
        check("chapter 13 has 25 verses, aligned 1:1 (no he_ref)", data["chapters"][12]["verse_count"] == 25)
    if loaded_n >= 15:
        check("15:16 Korean text keeps comma (나귀의 턱뼈로 한더미, 두더미를 쌓았음이여 …)",
              vmap.get((15, 16), {}).get("ko") == "가로되 나귀의 턱뼈로 한더미, 두더미를 쌓았음이여 나귀의 턱뼈로 내가 일천명을 죽였도다",
              str(vmap.get((15, 16), {}).get("ko")))
        check("chapter 15 has 20 verses, aligned 1:1 (no he_ref)", data["chapters"][14]["verse_count"] == 20)
    if loaded_n >= 16:
        x1618 = vmap.get((16, 18), {})
        check("16:18 ketiv/qere: ketiv לה, qere לִ֖י kept",
              x1618.get("ketiv") == "לה" and x1618.get("qere") == "לִ֖י", str(x1618)[:200])
        check("16:18 he carries qere reading (לִ֖י) and not the ketiv",
              "לִ֖י" in x1618.get("he", "") and "לה" not in x1618.get("he", ""), x1618.get("he", ""))
        x1621 = vmap.get((16, 21), {})
        check("16:21 ketiv/qere: ketiv האסירים, qere הָאֲסוּרִֽים kept",
              x1621.get("ketiv") == "האסירים" and x1621.get("qere") == "הָאֲסוּרִֽים", str(x1621)[:200])
        check("16:21 he carries qere reading (הָאֲסוּרִֽים) and not the ketiv",
              "הָאֲסוּרִֽים" in x1621.get("he", "") and "האסירים" not in x1621.get("he", ""), x1621.get("he", ""))
        x1625 = vmap.get((16, 25), {})
        check("16:25 ketiv/qere two pairs: ketiv כי טוב · האסירים, qere כְּט֣וֹב · הָאֲסוּרִ֗ים",
              x1625.get("ketiv") == "כי טוב האסירים" and x1625.get("qere") == "כְּט֣וֹב הָאֲסוּרִ֗ים", str(x1625)[:300])
        check("16:25 he carries both qere readings (כְּט֣וֹב … הָאֲסוּרִ֗ים) and no ketiv",
              "כְּט֣וֹב" in x1625.get("he", "") and "הָאֲסוּרִ֗ים" in x1625.get("he", "")
              and "כי" not in x1625.get("he", "") and "האסירים" not in x1625.get("he", ""), x1625.get("he", ""))
        x1626 = vmap.get((16, 26), {})
        check("16:26 ketiv/qere: ketiv והימשני, qere וַהֲמִשֵׁ֨נִי֙ kept",
              x1626.get("ketiv") == "והימשני" and x1626.get("qere") == "וַהֲמִשֵׁ֨נִי֙", str(x1626)[:200])
        check("16:26 he carries qere reading (וַהֲמִשֵׁ֨נִי֙) and not the ketiv",
              "וַהֲמִשֵׁ֨נִי֙" in x1626.get("he", "") and "והימשני" not in x1626.get("he", ""), x1626.get("he", ""))
        check("16:29 Korean text keeps comma (하나는 왼손으로, 하나는 오른손으로 껴 의지하고)",
              vmap.get((16, 29), {}).get("ko") == "집을 버틴 두 가운데 기둥을 하나는 왼손으로, 하나는 오른손으로 껴 의지하고",
              str(vmap.get((16, 29), {}).get("ko")))
        check("16:31 Korean text (last verse of chapter 16)",
              vmap.get((16, 31), {}).get("ko", "").endswith("삼손이 이스라엘 사사로 이십년을 지내었더라"),
              str(vmap.get((16, 31), {}).get("ko"))[-40:])
        check("chapter 16 has 31 verses, aligned 1:1 (no he_ref)", data["chapters"][15]["verse_count"] == 31)
    if loaded_n >= 17:
        x172 = vmap.get((17, 2), {})
        check("17:2 ketiv/qere: ketiv ואתי, qere וְאַ֤תְּ kept",
              x172.get("ketiv") == "ואתי" and x172.get("qere") == "וְאַ֤תְּ", str(x172)[:200])
        check("17:2 he carries qere reading (וְאַ֤תְּ) and not the ketiv",
              "וְאַ֤תְּ" in x172.get("he", "") and "ואתי" not in x172.get("he", ""), x172.get("he", ""))
        check("chapter 17 has 13 verses, aligned 1:1 (no he_ref)", data["chapters"][16]["verse_count"] == 13)
    if loaded_n >= 18:
        check("18:19 Korean text keeps comma (이스라엘 한 지파, 한 가족의 제사장이 되는 것이 …)",
              vmap.get((18, 19), {}).get("ko", "").endswith("이스라엘 한 지파, 한 가족의 제사장이 되는 것이 어느 것이 낫겠느냐"),
              str(vmap.get((18, 19), {}).get("ko"))[-50:])
        x1830 = vmap.get((18, 30), {})
        check("18:30 suspended letter kept inline in the word (מְנַשֶּׁ֜ה) and no ketiv/qere fields",
              "מְנַשֶּׁ֜ה" in x1830.get("he", "") and "ketiv" not in x1830 and "qere" not in x1830
              and "x-suspended" not in x1830.get("he", ""), x1830.get("he", ""))
        check("18:31 Korean text (last verse of chapter 18)",
              vmap.get((18, 31), {}).get("ko") == "하나님의 집이 실로에 있을 동안에 미가의 지은바 새긴 신상이 단 자손에게 있었더라",
              str(vmap.get((18, 31), {}).get("ko"))[-50:])
        check("chapter 18 has 31 verses, aligned 1:1 (no he_ref)", data["chapters"][17]["verse_count"] == 31)
    if loaded_n >= 19:
        x193 = vmap.get((19, 3), {})
        check("19:3 ketiv/qere: ketiv להשיבו, qere לַהֲשִׁיבָ֔הּ kept",
              x193.get("ketiv") == "להשיבו" and x193.get("qere") == "לַהֲשִׁיבָ֔הּ", str(x193)[:200])
        check("19:3 he carries qere reading (לַהֲשִׁיבָ֔הּ) and not the ketiv",
              "לַהֲשִׁיבָ֔הּ" in x193.get("he", "") and "להשיבו" not in x193.get("he", ""), x193.get("he", ""))
        x1925 = vmap.get((19, 25), {})
        check("19:25 ketiv/qere: ketiv בעלות, qere כַּעֲל֥וֹת kept",
              x1925.get("ketiv") == "בעלות" and x1925.get("qere") == "כַּעֲל֥וֹת", str(x1925)[:200])
        check("19:25 he carries qere reading (כַּעֲל֥וֹת) and not the ketiv",
              "כַּעֲל֥וֹת" in x1925.get("he", "") and "בעלות" not in x1925.get("he", ""), x1925.get("he", ""))
        check("chapter 19 has 30 verses, aligned 1:1 (no he_ref)", data["chapters"][18]["verse_count"] == 30)
    if loaded_n >= 20:
        check("20:10 Korean text keeps comma (백에 열, 천에 백, 만에 천을 취하고 …)",
              vmap.get((20, 10), {}).get("ko", "").startswith("우리가 이스라엘 모든 지파 중에서 백에 열, 천에 백, 만에 천을 취하고"),
              str(vmap.get((20, 10), {}).get("ko"))[:60])
        x2013 = vmap.get((20, 13), {})
        check("20:13 qere reading without ketiv (בְּנֵ֣י) is reading text only — no ketiv/qere fields",
              "בְּנֵ֣י בִּנְיָמִ֔ן" in x2013.get("he", "") and "ketiv" not in x2013 and "qere" not in x2013
              and "he_note" not in x2013, x2013.get("he", "")[:80])
        check("20:27 Korean text keeps opening parenthesis ((그 때에는 하나님의 언약궤가 거기 있고)",
              vmap.get((20, 27), {}).get("ko") == "여호와께 물으니라 (그 때에는 하나님의 언약궤가 거기 있고",
              str(vmap.get((20, 27), {}).get("ko")))
        check("20:28 Korean text keeps closing parenthesis (… 비느하스가 그 앞에 모셨더라) …)",
              vmap.get((20, 28), {}).get("ko", "").startswith("아론의 손자 엘르아살의 아들 비느하스가 그 앞에 모셨더라) 이스라엘 자손이 묻자오되"),
              str(vmap.get((20, 28), {}).get("ko"))[:60])
        check("20:48 Korean text (last verse of chapter 20)",
              vmap.get((20, 48), {}).get("ko", "").endswith("닥치는 성읍마다 다 불살랐더라"),
              str(vmap.get((20, 48), {}).get("ko"))[-40:])
        check("chapter 20 has 48 verses, aligned 1:1 (no he_ref)", data["chapters"][19]["verse_count"] == 48)
    if loaded_n >= 21:
        check("21:19 Korean text keeps comma (벧엘 북편, 르보나 남편 벧엘에서 …)",
              vmap.get((21, 19), {}).get("ko", "").startswith("또 가로되 보라 벧엘 북편, 르보나 남편 벧엘에서"),
              str(vmap.get((21, 19), {}).get("ko"))[:50])
        check("21:24 Korean text keeps comma (각각 그 지파, 그 가족에게로 돌아가되 …)",
              vmap.get((21, 24), {}).get("ko", "").startswith("그 때에 이스라엘 자손이 그곳을 떠나 각각 그 지파, 그 가족에게로 돌아가되"),
              str(vmap.get((21, 24), {}).get("ko"))[:60])
        x2120 = vmap.get((21, 20), {})
        check("21:20 ketiv/qere: ketiv ויצו, qere וַיְצַוּ֕וּ kept",
              x2120.get("ketiv") == "ויצו" and x2120.get("qere") == "וַיְצַוּ֕וּ", str(x2120)[:200])
        check("21:20 he carries qere reading (וַיְצַוּ֕וּ) and not the ketiv",
              "וַיְצַוּ֕וּ" in x2120.get("he", "") and "ויצו" not in x2120.get("he", ""), x2120.get("he", ""))
        x2122 = vmap.get((21, 22), {})
        check("21:22 ketiv/qere: ketiv לרוב, qere לָרִ֣יב kept",
              x2122.get("ketiv") == "לרוב" and x2122.get("qere") == "לָרִ֣יב", str(x2122)[:200])
        check("21:22 he carries qere reading (לָרִ֣יב) and not the ketiv",
              "לָרִ֣יב" in x2122.get("he", "") and "לרוב" not in x2122.get("he", ""), x2122.get("he", ""))
        check("21:25 Korean text (last verse of Judges — 그 때에 이스라엘에 왕이 없으므로 …)",
              vmap.get((21, 25), {}).get("ko") == "그 때에 이스라엘에 왕이 없으므로 사람이 각각 그 소견에 옳은대로 행하였더라",
              str(vmap.get((21, 25), {}).get("ko"))[-50:])
        check("21:25 WLC Hebrew text (last verse of Judges — בַּיָּמִ֣ים הָהֵ֔ם … יַעֲשֶֽׂה׃)",
              vmap.get((21, 25), {}).get("he") == "בַּיָּמִ֣ים הָהֵ֔ם אֵ֥ין מֶ֖לֶךְ בְּיִשְׂרָאֵ֑ל אִ֛ישׁ הַיָּשָׁ֥ר בְּעֵינָ֖יו יַעֲשֶֽׂה׃",
              str(vmap.get((21, 25), {}).get("he"))[:60])
        check("complete state: 21/21 chapters, is_partial false, total_chapters 21, total_chapters in index",
              loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
              and data["book"]["chapters"] == 21 and data["book"]["total_chapters"] == 21
              and jdg_entries and jdg_entries[0].get("is_partial") is False
              and jdg_entries[0].get("chapters") == 21,
              f"{loaded_n} / {data['book']}")
        check("chapters 11..21: 40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25 verse slots (298; KRV 298)",
              [c["verse_count"] for c in data["chapters"][10:21]] == [40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25]
              and [c["ko_count"] for c in data["chapters"][10:21]] == [40, 15, 25, 20, 20, 31, 13, 31, 30, 48, 25]
              and sum(c["verse_count"] for c in data["chapters"][10:21]) == 298
              and sum(c["ko_count"] for c in data["chapters"][10:21]) == 298,
              f"{[c['verse_count'] for c in data['chapters'][10:21]]} / total {total_slots}, ko {total_ko}")
        check("chapters 11..21 aligned 1:1 with WLC (no he_ref in 11..21)",
              not any("he_ref" in x for ch in data["chapters"][10:21] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] >= 11][:5]))
        check("chapters 11..21: 11 ketiv/qere verses (11:37·13:17·16:18·16:21·16:25·16:26·17:2·19:3·19:25·21:20·21:22)",
              sorted(r for r, x in vmap.items() if 11 <= r[0] <= 21 and ("ketiv" in x or "qere" in x))
              == [(11, 37), (13, 17), (16, 18), (16, 21), (16, 25), (16, 26), (17, 2), (19, 3), (19, 25), (21, 20), (21, 22)],
              str(sorted(r for r, x in vmap.items() if 11 <= r[0] <= 21 and ("ketiv" in x or "qere" in x))))
        check("chapters 11..21: 298/298 verses end with sof pasuq · paseq 32 verses · maqqef 270 verses",
              sum(1 for c in data["chapters"][10:21] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 298
              and sum(1 for c in data["chapters"][10:21] for x in c["verses"] if PASEQ in x["he"]) == 32
              and sum(1 for c in data["chapters"][10:21] for x in c["verses"] if MAQQEF in x["he"]) == 270,
              f"sof {sum(1 for c in data['chapters'][10:21] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'][10:21] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'][10:21] for x in c['verses'] if MAQQEF in x['he'])}")
        check("chapters 11..21 totals: 298 slots · 298 KRV rows · 298 WLC verses · ko_omitted 0",
              sum(c["verse_count"] for c in data["chapters"][10:21]) == 298
              and sum(c["ko_count"] for c in data["chapters"][10:21]) == 298
              and all(c["omitted_ko_verses"] == [] for c in data["chapters"][10:21]),
              f"{[c['verse_count'] for c in data['chapters'][10:21]]}")
        check("whole book totals: 618 slots · 618 KRV · 618 WLC · sof pasuq 618/618 · paseq 50 verses · maqqef 551 verses · ko_omitted 0",
              total_slots == 618 and total_ko == 618 and total_he == 618 and omitted_found == []
              and sof_pasuq_missing == 0 and paseq_verses == 50 and maqqef_verses == 551,
              f"{total_slots} / {total_ko} / {total_he} / paseq {paseq_verses} / maqqef {maqqef_verses}")

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (1..21: 18 verses / 19 pairs)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded Judges chapters match expected (none)",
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
