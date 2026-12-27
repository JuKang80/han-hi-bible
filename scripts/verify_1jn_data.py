#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 1 John sequential data (data/books/1jn.json).

Works for any number of chapters present (partial draft up to the full 5장).

Checks (exit non-zero on any failure):
  1. index.json 1JN entry + 1jn.json structure, chapters 1..N, contiguous verse numbers,
     and the MAT/MRK/LUK/JHN/ACT/ROM/1CO/2CO/GAL/EPH/PHP/COL/1TH/2TH/1TI/2TI/TIT/PHM/HEB/JAS/1PE/2PE entries are
     still present untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (1 John has none — the pinned 1961
     sqlite source has a row for all 105 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA); niqqud marks exist and
     stripping combining marks keeps letters and sentence punctuation (U+05C3).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to Delitzsch base.osis (when --hebd).
  6. Zero prohibited edition strings in data (checked by code points).
  7. Totals match the pinned source (1 John 105 Delitzsch / 105 KRV verses in full).
  8. The commas printed in 2:17 and 3:1 are kept verbatim, and there are
     no parenthesis, square-bracket verses or ellipsis in 1 John (1961).

Usage:
  python3 scripts/verify_1jn_data.py \\
      --data data/books/1jn.json --index data/index.json \\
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
EXPECTED_DELITZSCH_VERSES = 105
EXPECTED_KRV_VERSES = 105
TOTAL_CHAPTERS = 5
EXPECTED_CHAPTER_VERSE_COUNTS = [10, 29, 24, 21, 21]
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES = [(2, 17), (3, 1)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/1jn.json")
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
    check("index has at least 23 book entries (22 previous + 1JN)", len(entries) >= 23, str(len(entries)))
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
        entry = jn1_entries[0]
        check("index 1JN path", entry.get("path") == "data/books/1jn.json")
        check("index 1JN slug", entry.get("slug") == "1jn")
        check("index 1JN name", entry.get("name") == "요한일서")
        check("index 1JN name_en", entry.get("name_en") == "First Epistle of John")
        check("index 1JN chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 1JN editions", entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"})
        check("index 1JN he_is_translation = true", entry.get("he_is_translation") is True)
        check("index 1JN verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 1JN ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 1JN he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 1JN", data["book"]["code"] == "1JN")
    check("book slug 1jn", data["book"]["slug"] == "1jn")
    check("book name 요한일서", data["book"]["name"] == "요한일서")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("data chapters length >= 1 and <= 5", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))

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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='1JN'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    hebd_src = None
    if args.hebd:
        root = ET.parse(args.hebd).getroot()
        mark = root.find('.//o:div[@osisID="1John"]', OSIS_NS)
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
        check("sqlite 1JN rows == 105", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if hebd_src is not None:
        check("Delitzsch text verbatim vs base.osis", he_mismatch == 0, str(he_mismatch))
        check("base.osis 1 John verses == 105", len(hebd_src) == EXPECTED_DELITZSCH_VERSES, str(len(hebd_src)))
        all_book_omitted = sorted(set(hebd_src) - set(krv_src)) if krv_src is not None else None
        if all_book_omitted is not None:
            check("source 1 John omissions == none",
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
    spot = [(1, 1), (1, 5), (1, 7), (1, 9), (1, 10),
            (2, 1), (2, 2), (2, 6), (2, 15), (2, 17), (2, 22), (2, 29),
            (3, 1), (3, 8), (3, 11), (3, 17), (3, 24),
            (4, 2), (4, 7), (4, 16), (4, 20), (4, 21),
            (5, 1), (5, 7), (5, 9), (5, 13), (5, 21)]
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
    check("bracketed verses in 1 John (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in 1 John (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (2:17, 3:1)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in 1 John (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "태초부터 있는 생명의 말씀에 관하여는 우리가 들은 바요 눈으로 본 바요 주목하고 우리 손으로 만진 바라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:9 Korean text (죄를 자백하면)",
              vmap.get((1, 9), {}).get("ko") == "만일 우리가 우리 죄를 자백하면 저는 미쁘시고 의로우사 우리 죄를 사하시며 모든 불의에서 우리를 깨끗케 하실 것이요",
              str(vmap.get((1, 9), {}).get("ko")))
        check("1:10 Korean text (1장 마지막 절)",
              vmap.get((1, 10), {}).get("ko") == "만일 우리가 범죄하지 아니하였다 하면 하나님을 거짓말 하는 자로 만드는 것이니 또한 그의 말씀이 우리 속에 있지 아니하니라",
              str(vmap.get((1, 10), {}).get("ko")))
    if loaded_n >= 2:
        check("2:1 Korean text (대언자)",
              vmap.get((2, 1), {}).get("ko") == "나의 자녀들아 내가 이것을 너희에게 씀은 너희로 죄를 범치 않게 하려 함이라 만일 누가 죄를 범하면 아버지 앞에서 우리에게 대언자가 있으니 곧 의로우신 예수 그리스도시라",
              str(vmap.get((2, 1), {}).get("ko")))
        check("2:6 Korean text (근대 표기 행할찌니라 원문 그대로)",
              vmap.get((2, 6), {}).get("ko") == "저 안에 거한다 하는 자는 그의 행하시는대로 자기도 행할찌니라",
              str(vmap.get((2, 6), {}).get("ko")))
        check("2:17 Korean text keeps comma from source (이 세상도, 그 정욕도)",
              vmap.get((2, 17), {}).get("ko") == "이 세상도, 그 정욕도 지나가되 오직 하나님의 뜻을 행하는 이는 영원히 거하느니라",
              str(vmap.get((2, 17), {}).get("ko")))
        check("2:29 Korean text (2장 마지막 절)",
              vmap.get((2, 29), {}).get("ko") == "너희가 그의 의로우신 줄을 알면 의를 행하는 자마다 그에게서 난 줄을 알리라",
              str(vmap.get((2, 29), {}).get("ko")))
    if loaded_n >= 3:
        check("3:1 Korean text keeps comma from source (하셨는고, 우리가 그러하도다)",
              vmap.get((3, 1), {}).get("ko") == "보라 아버지께서 어떠한 사랑을 우리에게 주사 하나님의 자녀라 일컬음을 얻게 하셨는고, 우리가 그러하도다 그러므로 세상이 우리를 알지 못함은 그를 알지 못함이니라",
              str(vmap.get((3, 1), {}).get("ko")))
        check("3:11 Korean text (근대 표기 사랑할찌니 원문 그대로)",
              vmap.get((3, 11), {}).get("ko") == "우리가 서로 사랑할찌니 이는 너희가 처음부터 들은 소식이라",
              str(vmap.get((3, 11), {}).get("ko")))
        check("3:24 Korean text (3장 마지막 절)",
              vmap.get((3, 24), {}).get("ko") == "그의 계명들을 지키는 자는 주 안에 거하고 주는 저 안에 거하시나니 우리에게 주신 성령으로 말미암아 그가 우리 안에 거하시는 줄을 우리가 아느니라",
              str(vmap.get((3, 24), {}).get("ko")))
    if loaded_n >= 4:
        check("4:2 Korean text (근대 표기 알찌니 원문 그대로)",
              vmap.get((4, 2), {}).get("ko") == "하나님의 영은 이것으로 알찌니 곧 예수 그리스도께서 육체로 오신 것을 시인하는 영마다 하나님께 속한 것이요",
              str(vmap.get((4, 2), {}).get("ko")))
        check("4:8 Korean text (하나님은 사랑이심이라)",
              vmap.get((4, 8), {}).get("ko") == "사랑하지 아니하는 자는 하나님을 알지 못하나니 이는 하나님은 사랑이심이라",
              str(vmap.get((4, 8), {}).get("ko")))
        check("4:21 Korean text (근대 표기 사랑할찌니라 원문 그대로, 4장 마지막 절)",
              vmap.get((4, 21), {}).get("ko") == "우리가 이 계명을 주께 받았나니 하나님을 사랑하는 자는 또한 그 형제를 사랑할찌니라",
              str(vmap.get((4, 21), {}).get("ko")))
    if loaded_n >= 5:
        check("5:9 Korean text (근대 표기 받을찐대 원문 그대로)",
              vmap.get((5, 9), {}).get("ko") == "만일 우리가 사람들의 증거를 받을찐대 하나님의 증거는 더욱 크도다 하나님의 증거는 이것이니 그 아들에 관하여 증거하신 것이니라",
              str(vmap.get((5, 9), {}).get("ko")))
        check("5:13 Korean text (영생이 있음을 알게 하려 함이라)",
              vmap.get((5, 13), {}).get("ko") == "내가 하나님의 아들의 이름을 믿는 너희에게 이것을 쓴 것은 너희로 하여금 너희에게 영생이 있음을 알게 하려 함이라",
              str(vmap.get((5, 13), {}).get("ko")))
        check("5:21 Korean text (closing verse)",
              vmap.get((5, 21), {}).get("ko") == "자녀들아 너희 자신을 지켜 우상에서 멀리하라",
              str(vmap.get((5, 21), {}).get("ko")))
    for ref in EXPECTED_KO_OMITTED_ALL:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ko-omitted slot (ko null, ko_omitted true, ko_note)",
                  x.get("ko") is None and x.get("ko_omitted") is True
                  and x.get("ko_note") == KO_OMITTED_NOTE,
                  str(x.get("ko"))[:30] + f" / omitted={x.get('ko_omitted')}")

    check("no ko_omitted verses in 1 John (loaded chapters)",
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
