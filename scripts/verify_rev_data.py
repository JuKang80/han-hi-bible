#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Revelation sequential data (data/books/rev.json).

Works for any number of chapters present (partial draft up to the full 22장).

Checks (exit non-zero on any failure):
  1. index.json REV entry + rev.json structure, chapters 1..N, contiguous verse numbers,
     and the MAT/MRK/LUK/JHN/ACT/ROM/1CO/2CO/GAL/EPH/PHP/COL/1TH/2TH/1TI/2TI/TIT/PHM/HEB/JAS/1PE/2PE/1JN/2JN/3JN/JUD entries are
     still present untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Revelation has none — the pinned 1961
     sqlite source has a row for all 404 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA); niqqud marks exist and
     stripping combining marks keeps letters and sentence punctuation (U+05C3).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to Delitzsch base.osis (when --hebd).
  6. Zero prohibited edition strings in data (checked by code points).
  7. Totals match the pinned source (Revelation 404 Delitzsch / 404 KRV verses in full).
  8. The parenthesis printed in 20:5 and the commas printed in 1:11, 8:13, 9:20,
     15:3, 17:5, 18:4, 18:10 and 21:13 are kept verbatim, and there are
     no square-bracket verses or ellipsis in Revelation (1961).

Usage:
  python3 scripts/verify_rev_data.py \\
      --data data/books/rev.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --hebd /path/to/base.osis
"""
from __future__ import annotations

import argparse
import json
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

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_DELITZSCH_VERSES = 404
EXPECTED_KRV_VERSES = 404
TOTAL_CHAPTERS = 22
EXPECTED_CHAPTER_VERSE_COUNTS = [20, 29, 22, 11, 14, 17, 17, 13, 21, 11, 19, 17, 18, 20, 8, 21, 18, 24, 21, 15, 27, 21]
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES = [(20, 5)]
EXPECTED_COMMA_VERSES = [(1, 11), (8, 13), (9, 20), (15, 3), (17, 5), (18, 4), (18, 10), (21, 13)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/rev.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--hebd", default=None, help="optional path to Delitzsch base.osis")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has at least 27 book entries (26 previous + REV)", len(entries) >= 27, str(len(entries)))
    mrk_entries = [b for b in entries if b.get("code") == "MRK" or b.get("slug") == "mrk"]
    mat_entries = [b for b in entries if b.get("code") == "MAT" or b.get("slug") == "mat"]
    luk_entries = [b for b in entries if b.get("code") == "LUK" or b.get("slug") == "luk"]
    jhn_entries = [b for b in entries if b.get("code") == "JHN" or b.get("slug") == "jhn"]
    act_entries = [b for b in entries if b.get("code") == "ACT" or b.get("slug") == "act"]
    rom_entries = [b for b in entries if b.get("code") == "ROM" or b.get("slug") == "rom"]
    cor1_entries = [b for b in entries if b.get("code") == "1CO" or b.get("slug") == "1co"]
    cor2_entries = [b for b in entries if b.get("code") == "2CO" or b.get("slug") == "2co"]
    gal_entries = [b for b in entries if b.get("code") == "GAL" or b.get("slug") == "gal"]
    eph_entries = [b for b in entries if b.get("code") == "EPH" or b.get("slug") == "eph"]
    check("index has exactly one MAT entry", len(mat_entries) == 1, str(len(mat_entries)))
    check("index has exactly one MRK entry", len(mrk_entries) == 1, str(len(mrk_entries)))
    check("index has exactly one LUK entry", len(luk_entries) == 1, str(len(luk_entries)))
    check("index has exactly one JHN entry", len(jhn_entries) == 1, str(len(jhn_entries)))
    check("index has exactly one ACT entry", len(act_entries) == 1, str(len(act_entries)))
    check("index has exactly one ROM entry", len(rom_entries) == 1, str(len(rom_entries)))
    check("index has exactly one 1CO entry", len(cor1_entries) == 1, str(len(cor1_entries)))
    check("index has exactly one 2CO entry", len(cor2_entries) == 1, str(len(cor2_entries)))
    check("index has exactly one GAL entry", len(gal_entries) == 1, str(len(gal_entries)))
    check("index has exactly one EPH entry", len(eph_entries) == 1, str(len(eph_entries)))
    if mat_entries:
        mat = mat_entries[0]
        check("MAT entry path untouched", mat.get("path") == "data/books/mat.json", str(mat.get("path")))
        check("MAT entry chapters == 28", mat.get("chapters") == 28, str(mat.get("chapters")))
        check("MAT entry verse_slots == 1071", mat.get("verse_slots") == 1071, str(mat.get("verse_slots")))
        check("MAT entry ko/he verses == 1068/1071",
              mat.get("ko_verses") == 1068 and mat.get("he_verses") == 1071,
              f"{mat.get('ko_verses')}/{mat.get('he_verses')}")
    if mrk_entries:
        mrk = mrk_entries[0]
        check("MRK entry path untouched", mrk.get("path") == "data/books/mrk.json", str(mrk.get("path")))
        check("MRK entry chapters == 16", mrk.get("chapters") == 16, str(mrk.get("chapters")))
        check("MRK entry verse_slots == 678", mrk.get("verse_slots") == 678, str(mrk.get("verse_slots")))
        check("MRK entry ko/he verses == 674/678",
              mrk.get("ko_verses") == 674 and mrk.get("he_verses") == 678,
              f"{mrk.get('ko_verses')}/{mrk.get('he_verses')}")
    if luk_entries:
        luk = luk_entries[0]
        check("LUK entry path untouched", luk.get("path") == "data/books/luk.json", str(luk.get("path")))
        check("LUK entry chapters == 24", luk.get("chapters") == 24, str(luk.get("chapters")))
        check("LUK entry verse_slots == 1151", luk.get("verse_slots") == 1151, str(luk.get("verse_slots")))
        check("LUK entry ko/he verses == 1149/1151",
              luk.get("ko_verses") == 1149 and luk.get("he_verses") == 1151,
              f"{luk.get('ko_verses')}/{luk.get('he_verses')}")
    if jhn_entries:
        jentry = jhn_entries[0]
        check("index JHN entry untouched (chapters 21, verse_slots 879)",
              jentry.get("path") == "data/books/jhn.json" and jentry.get("slug") == "jhn"
              and jentry.get("name") == "요한복음" and jentry.get("chapters") == 21
              and jentry.get("verse_slots") == 879
              and jentry.get("ko_verses") == 879 and jentry.get("he_verses") == 879
              and jentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jentry.get("he_is_translation") is True,
              str(jentry))
    if act_entries:
        aentry = act_entries[0]
        check("index ACT entry untouched (chapters 28, verse_slots 1007)",
              aentry.get("path") == "data/books/act.json" and aentry.get("slug") == "act"
              and aentry.get("name") == "사도행전" and aentry.get("chapters") == 28
              and aentry.get("verse_slots") == 1007
              and aentry.get("ko_verses") == 1003 and aentry.get("he_verses") == 1007
              and aentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and aentry.get("he_is_translation") is True,
              str(aentry))
    if rom_entries:
        rentry = rom_entries[0]
        check("index ROM entry untouched (chapters 16, verse_slots 433)",
              rentry.get("path") == "data/books/rom.json" and rentry.get("slug") == "rom"
              and rentry.get("name") == "로마서" and rentry.get("chapters") == 16
              and rentry.get("verse_slots") == 433
              and rentry.get("ko_verses") == 431 and rentry.get("he_verses") == 433
              and rentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and rentry.get("he_is_translation") is True,
              str(rentry))
    if cor1_entries:
        c1entry = cor1_entries[0]
        check("index 1CO entry untouched (chapters 16, verse_slots 437)",
              c1entry.get("path") == "data/books/1co.json" and c1entry.get("slug") == "1co"
              and c1entry.get("name") == "고린도전서" and c1entry.get("chapters") == 16
              and c1entry.get("verse_slots") == 437
              and c1entry.get("ko_verses") == 437 and c1entry.get("he_verses") == 437
              and c1entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and c1entry.get("he_is_translation") is True,
              str(c1entry))
    if cor2_entries:
        c2entry = cor2_entries[0]
        check("index 2CO entry untouched (chapters 13, verse_slots 256)",
              c2entry.get("path") == "data/books/2co.json" and c2entry.get("slug") == "2co"
              and c2entry.get("name") == "고린도후서" and c2entry.get("chapters") == 13
              and c2entry.get("verse_slots") == 256
              and c2entry.get("ko_verses") == 256 and c2entry.get("he_verses") == 256
              and c2entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and c2entry.get("he_is_translation") is True,
              str(c2entry))
    if gal_entries:
        gentry = gal_entries[0]
        check("index GAL entry untouched (chapters 6, verse_slots 149)",
              gentry.get("path") == "data/books/gal.json" and gentry.get("slug") == "gal"
              and gentry.get("name") == "갈라디아서" and gentry.get("chapters") == 6
              and gentry.get("verse_slots") == 149
              and gentry.get("ko_verses") == 149 and gentry.get("he_verses") == 149
              and gentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and gentry.get("he_is_translation") is True,
              str(gentry))
    if eph_entries:
        eentry = eph_entries[0]
        check("index EPH entry untouched (chapters 6, verse_slots 155)",
              eentry.get("path") == "data/books/eph.json" and eentry.get("slug") == "eph"
              and eentry.get("name") == "에베소서" and eentry.get("chapters") == 6
              and eentry.get("verse_slots") == 155
              and eentry.get("ko_verses") == 155 and eentry.get("he_verses") == 155
              and eentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and eentry.get("he_is_translation") is True,
              str(eentry))
    php_entries = [b for b in entries if b.get("code") == "PHP" or b.get("slug") == "php"]
    check("index has exactly one PHP entry", len(php_entries) == 1, str(len(php_entries)))
    if php_entries:
        pentry = php_entries[0]
        check("index PHP entry untouched (chapters 4, verse_slots 104)",
              pentry.get("path") == "data/books/php.json" and pentry.get("slug") == "php"
              and pentry.get("name") == "빌립보서" and pentry.get("chapters") == 4
              and pentry.get("verse_slots") == 104
              and pentry.get("ko_verses") == 104 and pentry.get("he_verses") == 104
              and pentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and pentry.get("he_is_translation") is True,
              str(pentry))
    col_entries = [b for b in entries if b.get("code") == "COL" or b.get("slug") == "col"]
    check("index has exactly one COL entry", len(col_entries) == 1, str(len(col_entries)))
    if col_entries:
        centry = col_entries[0]
        check("index COL entry untouched (chapters 4, verse_slots 95)",
              centry.get("path") == "data/books/col.json" and centry.get("slug") == "col"
              and centry.get("name") == "골로새서" and centry.get("chapters") == 4
              and centry.get("verse_slots") == 95
              and centry.get("ko_verses") == 95 and centry.get("he_verses") == 95
              and centry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and centry.get("he_is_translation") is True,
              str(centry))
    thess1_entries = [b for b in entries if b.get("code") == "1TH" or b.get("slug") == "1th"]
    check("index has exactly one 1TH entry", len(thess1_entries) == 1, str(len(thess1_entries)))
    if thess1_entries:
        thess1 = thess1_entries[0]
        check("index 1TH entry untouched (chapters 5, verse_slots 89)",
              thess1.get("path") == "data/books/1th.json" and thess1.get("slug") == "1th"
              and thess1.get("name") == "데살로니가전서"
              and thess1.get("name_en") == "First Epistle to the Thessalonians"
              and thess1.get("chapters") == 5
              and thess1.get("verse_slots") == 89
              and thess1.get("ko_verses") == 89 and thess1.get("he_verses") == 89
              and thess1.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and thess1.get("he_is_translation") is True,
              str(thess1))
    thess2_entries = [b for b in entries if b.get("code") == "2TH" or b.get("slug") == "2th"]
    check("index has exactly one 2TH entry", len(thess2_entries) == 1, str(len(thess2_entries)))
    if thess2_entries:
        thess2 = thess2_entries[0]
        check("index 2TH entry untouched (chapters 3, verse_slots 47)",
              thess2.get("path") == "data/books/2th.json" and thess2.get("slug") == "2th"
              and thess2.get("name") == "데살로니가후서"
              and thess2.get("name_en") == "Second Epistle to the Thessalonians"
              and thess2.get("chapters") == 3
              and thess2.get("verse_slots") == 47
              and thess2.get("ko_verses") == 47 and thess2.get("he_verses") == 47
              and thess2.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and thess2.get("he_is_translation") is True,
              str(thess2))
    tim1_entries = [b for b in entries if b.get("code") == "1TI" or b.get("slug") == "1ti"]
    check("index has exactly one 1TI entry", len(tim1_entries) == 1, str(len(tim1_entries)))
    if tim1_entries:
        tim1 = tim1_entries[0]
        check("index 1TI entry untouched (chapters 6, verse_slots 113)",
              tim1.get("path") == "data/books/1ti.json" and tim1.get("slug") == "1ti"
              and tim1.get("name") == "디모데전서"
              and tim1.get("name_en") == "First Epistle to Timothy"
              and tim1.get("chapters") == 6
              and tim1.get("verse_slots") == 113
              and tim1.get("ko_verses") == 113 and tim1.get("he_verses") == 113
              and tim1.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and tim1.get("he_is_translation") is True,
              str(tim1))
    tim2_entries = [b for b in entries if b.get("code") == "2TI" or b.get("slug") == "2ti"]
    check("index has exactly one 2TI entry", len(tim2_entries) == 1, str(len(tim2_entries)))
    if tim2_entries:
        tim2 = tim2_entries[0]
        check("index 2TI entry untouched (chapters 4, verse_slots 83)",
              tim2.get("path") == "data/books/2ti.json" and tim2.get("slug") == "2ti"
              and tim2.get("name") == "디모데후서"
              and tim2.get("name_en") == "Second Epistle to Timothy"
              and tim2.get("chapters") == 4
              and tim2.get("verse_slots") == 83
              and tim2.get("ko_verses") == 83 and tim2.get("he_verses") == 83
              and tim2.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and tim2.get("he_is_translation") is True,
              str(tim2))
    tit_entries = [b for b in entries if b.get("code") == "TIT" or b.get("slug") == "tit"]
    check("index has exactly one TIT entry", len(tit_entries) == 1, str(len(tit_entries)))
    if tit_entries:
        tit = tit_entries[0]
        check("index TIT entry untouched (chapters 3, verse_slots 46)",
              tit.get("path") == "data/books/tit.json" and tit.get("slug") == "tit"
              and tit.get("name") == "디도서"
              and tit.get("name_en") == "Epistle to Titus"
              and tit.get("chapters") == 3
              and tit.get("verse_slots") == 46
              and tit.get("ko_verses") == 46 and tit.get("he_verses") == 46
              and tit.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and tit.get("he_is_translation") is True,
              str(tit))
    phm_entries = [b for b in entries if b.get("code") == "PHM" or b.get("slug") == "phm"]
    check("index has exactly one PHM entry", len(phm_entries) == 1, str(len(phm_entries)))
    if phm_entries:
        phm = phm_entries[0]
        check("index PHM entry untouched (chapters 1, verse_slots 25)",
              phm.get("path") == "data/books/phm.json" and phm.get("slug") == "phm"
              and phm.get("name") == "빌레몬서"
              and phm.get("name_en") == "Epistle to Philemon"
              and phm.get("chapters") == 1
              and phm.get("verse_slots") == 25
              and phm.get("ko_verses") == 25 and phm.get("he_verses") == 25
              and phm.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and phm.get("he_is_translation") is True,
              str(phm))
    heb_entries = [b for b in entries if b.get("code") == "HEB" or b.get("slug") == "heb"]
    check("index has exactly one HEB entry", len(heb_entries) == 1, str(len(heb_entries)))
    if heb_entries:
        heb = heb_entries[0]
        check("index HEB entry untouched (chapters 13, verse_slots 303)",
              heb.get("path") == "data/books/heb.json" and heb.get("slug") == "heb"
              and heb.get("name") == "히브리서"
              and heb.get("name_en") == "Epistle to the Hebrews"
              and heb.get("chapters") == 13
              and heb.get("verse_slots") == 303
              and heb.get("ko_verses") == 303 and heb.get("he_verses") == 303
              and heb.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and heb.get("he_is_translation") is True,
              str(heb))
    jas_entries = [b for b in entries if b.get("code") == "JAS" or b.get("slug") == "jas"]
    check("index has exactly one JAS entry", len(jas_entries) == 1, str(len(jas_entries)))
    if jas_entries:
        jas = jas_entries[0]
        check("index JAS entry untouched (chapters 5, verse_slots 108)",
              jas.get("path") == "data/books/jas.json" and jas.get("slug") == "jas"
              and jas.get("name") == "야고보서"
              and jas.get("name_en") == "Epistle of James"
              and jas.get("chapters") == 5
              and jas.get("verse_slots") == 108
              and jas.get("ko_verses") == 108 and jas.get("he_verses") == 108
              and jas.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jas.get("he_is_translation") is True,
              str(jas))
    pe1_entries = [b for b in entries if b.get("code") == "1PE" or b.get("slug") == "1pe"]
    check("index has exactly one 1PE entry", len(pe1_entries) == 1, str(len(pe1_entries)))
    if pe1_entries:
        pe1 = pe1_entries[0]
        check("index 1PE entry untouched (chapters 5, verse_slots 105)",
              pe1.get("path") == "data/books/1pe.json" and pe1.get("slug") == "1pe"
              and pe1.get("name") == "베드로전서"
              and pe1.get("name_en") == "First Epistle of Peter"
              and pe1.get("chapters") == 5
              and pe1.get("verse_slots") == 105
              and pe1.get("ko_verses") == 105 and pe1.get("he_verses") == 105
              and pe1.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and pe1.get("he_is_translation") is True,
              str(pe1))
    pe2_entries = [b for b in entries if b.get("code") == "2PE" or b.get("slug") == "2pe"]
    check("index has exactly one 2PE entry", len(pe2_entries) == 1, str(len(pe2_entries)))
    if pe2_entries:
        pe2 = pe2_entries[0]
        check("index 2PE entry untouched (chapters 3, verse_slots 61)",
              pe2.get("path") == "data/books/2pe.json" and pe2.get("slug") == "2pe"
              and pe2.get("name") == "베드로후서"
              and pe2.get("name_en") == "Second Epistle of Peter"
              and pe2.get("chapters") == 3
              and pe2.get("verse_slots") == 61
              and pe2.get("ko_verses") == 61 and pe2.get("he_verses") == 61
              and pe2.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and pe2.get("he_is_translation") is True,
              str(pe2))
    jn1_entries = [b for b in entries if b.get("code") == "1JN" or b.get("slug") == "1jn"]
    check("index has exactly one 1JN entry", len(jn1_entries) == 1, str(len(jn1_entries)))
    if jn1_entries:
        jn1 = jn1_entries[0]
        check("index 1JN entry untouched (chapters 5, verse_slots 105)",
              jn1.get("path") == "data/books/1jn.json" and jn1.get("slug") == "1jn"
              and jn1.get("name") == "요한일서"
              and jn1.get("name_en") == "First Epistle of John"
              and jn1.get("chapters") == 5
              and jn1.get("verse_slots") == 105
              and jn1.get("ko_verses") == 105 and jn1.get("he_verses") == 105
              and jn1.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jn1.get("he_is_translation") is True,
              str(jn1))
    jn2_entries = [b for b in entries if b.get("code") == "2JN" or b.get("slug") == "2jn"]
    check("index has exactly one 2JN entry", len(jn2_entries) == 1, str(len(jn2_entries)))
    if jn2_entries:
        jn2 = jn2_entries[0]
        check("index 2JN entry untouched (chapters 1, verse_slots 13)",
              jn2.get("path") == "data/books/2jn.json" and jn2.get("slug") == "2jn"
              and jn2.get("name") == "요한이서"
              and jn2.get("name_en") == "Second Epistle of John"
              and jn2.get("chapters") == 1
              and jn2.get("verse_slots") == 13
              and jn2.get("ko_verses") == 13 and jn2.get("he_verses") == 13
              and jn2.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jn2.get("he_is_translation") is True,
              str(jn2))
    jn3_entries = [b for b in entries if b.get("code") == "3JN" or b.get("slug") == "3jn"]
    check("index has exactly one 3JN entry", len(jn3_entries) == 1, str(len(jn3_entries)))
    if jn3_entries:
        jn3 = jn3_entries[0]
        check("index 3JN entry untouched (chapters 1, verse_slots 15)",
              jn3.get("path") == "data/books/3jn.json" and jn3.get("slug") == "3jn"
              and jn3.get("name") == "요한삼서"
              and jn3.get("name_en") == "Third Epistle of John"
              and jn3.get("chapters") == 1
              and jn3.get("verse_slots") == 15
              and jn3.get("ko_verses") == 15 and jn3.get("he_verses") == 15
              and jn3.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jn3.get("he_is_translation") is True,
              str(jn3))
    jud_entries = [b for b in entries if b.get("code") == "JUD" or b.get("slug") == "jud"]
    check("index has exactly one JUD entry", len(jud_entries) == 1, str(len(jud_entries)))
    if jud_entries:
        jud = jud_entries[0]
        check("index JUD entry untouched (chapters 1, verse_slots 25)",
              jud.get("path") == "data/books/jud.json" and jud.get("slug") == "jud"
              and jud.get("name") == "유다서"
              and jud.get("name_en") == "Epistle of Jude"
              and jud.get("chapters") == 1
              and jud.get("verse_slots") == 25
              and jud.get("ko_verses") == 25 and jud.get("he_verses") == 25
              and jud.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jud.get("he_is_translation") is True,
              str(jud))
    rev_entries = [b for b in entries if b.get("code") == "REV" or b.get("slug") == "rev"]
    check("index has exactly one REV entry", len(rev_entries) == 1, str(len(rev_entries)))
    if rev_entries:
        entry = rev_entries[0]
        check("index REV path", entry.get("path") == "data/books/rev.json")
        check("index REV slug", entry.get("slug") == "rev")
        check("index REV name", entry.get("name") == "요한계시록")
        check("index REV name_en", entry.get("name_en") == "Book of Revelation")
        check("index REV chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index REV editions", entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"})
        check("index REV he_is_translation = true", entry.get("he_is_translation") is True)
        check("index REV verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index REV ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index REV he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code REV", data["book"]["code"] == "REV")
    check("book slug rev", data["book"]["slug"] == "rev")
    check("book name 요한계시록", data["book"]["name"] == "요한계시록")
    check("book name_en Book of Revelation", data["book"].get("name_en") == "Book of Revelation")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("data chapters length >= 1 and <= 22", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))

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
    print(f"{'장':>3} | {'KRV':>4} | {'Delitzsch':>9} | {'상태':<8} | 비고")
    print("----+------+-----------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    missing_hebrew = 0
    niqqud_missing = 0
    ko_mismatch = 0
    he_mismatch = 0

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='REV'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    hebd_src = None
    if args.hebd:
        root = ET.parse(args.hebd).getroot()
        mark = root.find('.//o:div[@osisID="Rev"]', OSIS_NS)
        hebd_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                hebd_src[(cn, vn)] = "".join(v_el.itertext())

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
        if i <= TOTAL_CHAPTERS and len(verses) != EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]} verses")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            if not isinstance(he, str) or not HEBREW_LETTER_RE.search(he):
                missing_hebrew += 1
                notes.append(f"no Hebrew letters at {ref}")
            if isinstance(he, str) and not NIQQUD_RE.search(he):
                niqqud_missing += 1
            stripped = NIQQUD_RE.sub("", he) if isinstance(he, str) else ""
            if stripped and (not HEBREW_LETTER_RE.search(stripped) or "\u05C3" not in stripped):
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
            if hebd_src is not None and hebd_src.get(ref) != he:
                he_mismatch += 1
                notes.append(f"Delitzsch mismatch at {ref}")

        status = "OK" if not notes else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>9} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-----------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>9} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절")
    print()

    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_slots = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned chapter counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("Delitzsch verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud marks", niqqud_missing == 0, str(niqqud_missing))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite REV rows == 404", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if hebd_src is not None:
        check("Delitzsch text verbatim vs base.osis", he_mismatch == 0, str(he_mismatch))
        check("base.osis Revelation verses == 404", len(hebd_src) == EXPECTED_DELITZSCH_VERSES, str(len(hebd_src)))
        all_book_omitted = sorted(set(hebd_src) - set(krv_src)) if krv_src is not None else None
        if all_book_omitted is not None:
            check("source Revelation omissions == none",
                  all_book_omitted == EXPECTED_KO_OMITTED_ALL, str(all_book_omitted))

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    check("he edition marked translation with 번역본 badge",
          data["editions"]["he"].get("is_translation") is True and data["editions"]["he"].get("badge") == "번역본")
    check("he edition id delitzsch", data["editions"]["he"]["id"] == "delitzsch")
    check("same edition sources as Matthew (krv sha / hebd sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"
          and data["editions"]["he"]["source_sha256"] == "2d74d404194e2cf248f2fa61fb93bfa8fc674ec1bf9df26da118d30ce6cf0816")

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 11), (3, 20), (12, 1), (13, 18), (20, 5), (21, 13), (22, 6), (22, 20), (22, 21)]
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
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    check("bracketed verses in Revelation (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in Revelation (1961): matches expected (20:5)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:11, 8:13, 9:20, 15:3, 17:5, 18:4, 18:10, 21:13)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in Revelation (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "예수 그리스도의 계시라 이는 하나님이 그에게 주사 반드시 속히 될 일을 그 종들에게 보이시려고 그 천사를 그 종 요한에게 보내어 지시하신 것이라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:11 Korean text keeps commas from source (에베소, 서머나, 버가모, ...)",
              vmap.get((1, 11), {}).get("ko") == "가로되 너 보는 것을 책에 써서 에베소, 서머나, 버가모, 두아디라, 사데, 빌라델비아, 라오디게아 일곱 교회에 보내라 하시기로",
              str(vmap.get((1, 11), {}).get("ko")))
        check("1:1 Hebrew text (חֲזוֹן יֵשׁוּעַ ...)",
              vmap.get((1, 1), {}).get("he") == "חֲזוֹן יֵשׁוּעַ הַמָּשִׁיחַ אֲשֶׁר נָתַן־לוֹ הָאֱלֹהִים לְהַרְאוֹת אֶת־עֲבָדָיו אֵת אֲשֶׁר־הָיֹה יִהְיֶה בִּמְהֵרָה וְהוּא הוֹדִיעַ בְּשָׁלְחוֹ בְּיַד־מַלְאָכוֹ לְעַבְדּוֹ יוֹחָנָן׃",
              str(vmap.get((1, 1), {}).get("he")))
    if loaded_n >= 3:
        check("3:20 Korean text (source keeps 문밖에, KLCCL has 문 밖에)",
              vmap.get((3, 20), {}).get("ko") == "볼찌어다 내가 문밖에 서서 두드리노니 누구든지 내 음성을 듣고 문을 열면 내가 그에게로 들어가 그로 더불어 먹고 그는 나로 더불어 먹으리라",
              str(vmap.get((3, 20), {}).get("ko")))
    if loaded_n >= 12:
        check("12:1 Korean text (하늘에 큰 이적이 보이니 ...)",
              vmap.get((12, 1), {}).get("ko") == "하늘에 큰 이적이 보이니 해를 입은 한 여자가 있는데 그 발 아래는 달이 있고 그 머리에는 열 두 별의 면류관을 썼더라",
              str(vmap.get((12, 1), {}).get("ko")))
        check("12:1 Hebrew text (וְאוֹת גְּדוֹלָה ...)",
              vmap.get((12, 1), {}).get("he") == "וְאוֹת גְּדוֹלָה נִרְאֲתָה בַּשָּׁמָיִם אִשָּׁה אֲשֶׁר־הַשֶּׁמֶשׁ לְבוּשָׁהּ וְהַיָּרֵחַ תַּחַת רַגְלֶיהָ וְעַל־רֹאשָׁהּ עֲטֶרֶת שְׁנֵים עָשָׂר כּוֹכָבִים׃",
              str(vmap.get((12, 1), {}).get("he")))
    if loaded_n >= 13:
        check("13:18 Korean text (source keeps 육백 육십 륙이니라, KLCCL has 육백육십육이니라)",
              vmap.get((13, 18), {}).get("ko") == "지혜가 여기 있으니 총명 있는 자는 그 짐승의 수를 세어 보라 그 수는 사람의 수니 육백 육십 륙이니라",
              str(vmap.get((13, 18), {}).get("ko")))
    if loaded_n >= 20:
        check("20:5 Korean text keeps parenthesis from source ((그 나머지 죽은 자들은 ...))",
              vmap.get((20, 5), {}).get("ko") == "(그 나머지 죽은 자들은 그 천년이 차기까지 살지 못하더라) 이는 첫째 부활이라",
              str(vmap.get((20, 5), {}).get("ko")))
        check("20:5 Hebrew text (וּשְׁאָר הַמֵּתִים ...)",
              vmap.get((20, 5), {}).get("he") == "וּשְׁאָר הַמֵּתִים לֹא־קָמוּ לַחַיִּים עַד־כְּלוֹת אֶלֶף הַשָּׁנִים זֹאת הִיא הַתְּחִיָּה הָרִאשׁוֹנָה׃",
              str(vmap.get((20, 5), {}).get("he")))
    if loaded_n >= 21:
        check("21:13 Korean text keeps commas from source (동편에 세 문, 북편에 세 문, ...)",
              vmap.get((21, 13), {}).get("ko") == "동편에 세 문, 북편에 세 문, 남편에 세 문, 서편에 세 문이니",
              str(vmap.get((21, 13), {}).get("ko")))
    if loaded_n >= 22:
        check("22:20 Korean text (아멘 주 예수여 오시옵소서)",
              vmap.get((22, 20), {}).get("ko") == "이것들을 증거하신 이가 가라사대 내가 진실로 속히 오리라 하시거늘 아멘 주 예수여 오시옵소서",
              str(vmap.get((22, 20), {}).get("ko")))
        check("22:21 Korean text (source keeps 있을찌어다, KLCCL has 있을지어다)",
              vmap.get((22, 21), {}).get("ko") == "주 예수의 은혜가 모든 자들에게 있을찌어다 아멘",
              str(vmap.get((22, 21), {}).get("ko")))
        check("22:21 Hebrew text (ends אָמֵן׃)",
              vmap.get((22, 21), {}).get("he") == "חֶסֶד אֲדֹנֵינוּ יֵשׁוּעַ הַמָּשִׁיחַ עִם־כֻּלְּכֶם וְכָל־הַקְּדוֹשִׁים אָמֵן׃",
              str(vmap.get((22, 21), {}).get("he")))
    for ref in EXPECTED_KO_OMITTED_ALL:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ko-omitted slot (ko null, ko_omitted true, ko_note)",
                  x.get("ko") is None and x.get("ko_omitted") is True
                  and x.get("ko_note") == KO_OMITTED_NOTE,
                  str(x.get("ko"))[:30] + f" / omitted={x.get('ko_omitted')}")

    check("no ko_omitted verses in Revelation (loaded chapters)",
          omitted_found == [], str(omitted_found))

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
