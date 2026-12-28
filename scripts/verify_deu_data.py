#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Deuteronomy sequential data (data/books/deu.json).

Works for the first batch (chapters 1..10; batch 1 of 34 chapters).

Checks (exit non-zero on any failure):
  1. index.json DEU entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 34, is_partial) + deu.json structure,
     chapters 1..N, contiguous verse numbers; GEN first, EXO second, LEV third,
     NUM fourth, DEU fifth (after NUM, before the New Testament) and the 27 NT
     entries (MAT .. REV) present, in order and untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (Deuteronomy 1..10 has exactly one — 6:19).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — except WLC 4.20 Deut 9:20
     (no sof pasuq in the source, kept verbatim; the other source exception
     25:9 is in a later batch).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     개역한글(1961) prints 6:19 as "(18절에 포함되어 있음)" and the pinned
     sqlite has no text row for it: slot 6:19 has ko null, ko_omitted true and
     he = WLC 6:19.
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Deut.xml (openscriptures/morphhb, when --wlc is given) — chapters 1..10
     are aligned 1:1 by chapter:verse (no he_ref; 316 slots = 316 WLC verses;
     KRV 315 rows + 6:19 omitted). Every WLC verse 1..N is used exactly once.
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Deuteronomy 1..10: 316 WLC verses / 315 KRV
     rows; whole book: WLC 959 / KRV 956).
  8. The parentheses in 2:10, 2:12, 2:20, 2:23, 3:9, 3:11, 3:13, 3:14, 10:6,
     10:9 (paired across verses: 2:10~12, 2:20~23, 3:13~14, 10:6~9; single
     verse 3:9, 3:11) and the commas printed in 1:33, 3:25, 4:16, 4:17, 4:18,
     5:22, 7:8 are kept verbatim; Deuteronomy 1..10 has no square brackets,
     낫표 or ellipsis.
  9. Ketiv/qere: 2:33 (ketiv בנו, qere בָּנָ֖יו), 5:10 (ketiv מצותו, qere
     מִצְוֺתָֽי), 7:9 (ketiv מצותו, qere מִצְוֺתָ֖יו), 8:2 (ketiv מצותו, qere
     מִצְוֺתָ֖יו) — four in chapters 1..10; `he` carries the qere reading and the
     verse keeps ketiv, qere and he_note fields.
 10. Versification: chapters 1..10 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the four ketiv/qere verses).
 11. Special marks (WLC 4.20 Deuteronomy 1..10):
     - no reversed nun (U+05C6 ׆) anywhere in Deuteronomy;
     - no puncta extraordinaria (U+05C4/U+05C5) in chapters 1..10 (the book's
       only one is 29:28, later);
     - large letters: 6:4 has two inline large letters (ע in שְׁמַ֖ע and ד in
       אֶחָֽד) — kept verbatim inside the words;
     - paseq / maqqef presence by chapter as pinned from the source;
     - no-sof-pasuq exception: 9:20 (kept verbatim without sof pasuq).

Usage:
  python3 scripts/verify_deu_data.py \\
      --data data/books/deu.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml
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
EXPECTED_WLC_DEU_SHA256 = "04f8087442a1e67a631cd70f2ac4e42fe0a780ae132edb165a3a29f3f290358f"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = [(6, 19)]
EXPECTED_WLC_VERSES = 959
EXPECTED_KRV_VERSES = 956
TOTAL_CHAPTERS = 34
BATCH_CHAPTERS = 10
# WLC Deut.xml chapter verse counts for all 34 chapters (959 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22,
    32, 31, 19, 29, 23, 22, 20, 22, 21, 20,
    23, 29, 26, 22, 19, 19, 26, 69, 28, 20,
    30, 52, 29, 12,
]
# KRV 1961 chapter verse counts (pinned sqlite has 956 rows; chapters 1..10
# differ only at 6:19). Later chapters carry their own differences.
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 24, 26, 20, 29, 22,
    32, 32, 18, 29, 22, 22, 20, 22, 21, 20,
    23, 30, 25, 22, 19, 19, 26, 68, 29, 19,
    30, 52, 29, 12,
]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = [(9, 20), (25, 9)]

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Ketiv/qere in Deuteronomy 1..10: (chapter, verse) -> [(ketiv, qere), ...].
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 33): [("בנו", "בָּנָ֖יו")],
    (5, 10): [("מצותו", "מִצְוֺתָֽי")],
    (7, 9): [("מצותו", "מִצְוֺתָ֖יו")],
    (8, 2): [("מצותו", "מִצְוֺתָ֖יו")],
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [
    (2, 10), (2, 12), (2, 20), (2, 23), (3, 9), (3, 11), (3, 13), (3, 14), (10, 6), (10, 9),
]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (1, 33), (3, 25), (4, 16), (4, 17), (4, 18), (5, 22), (7, 8),
]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Deut.xml, 1..10).
EXPECTED_PASEQ_BY_CHAPTER = [4, 2, 3, 4, 5, 3, 4, 1, 4, 0]
EXPECTED_MAQQEF_BY_CHAPTER = [37, 31, 26, 39, 23, 19, 24, 18, 26, 19]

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
    """Reading text only (qere at the ketiv slot), same rules as build_deu_data.py."""
    out: list[str] = []
    after_maqqef = False
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            if el.attrib.get("type") == "x-ketiv":
                continue
            # include inline <seg> text/tail inside a word (e.g. Deut 6:4 large letters)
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
    ap.add_argument("--data", default="data/books/deu.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Deut.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none in 1..10 (29:28 is later)
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Deuteronomy
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 32 book entries (GEN + EXO + LEV + NUM + DEU + 27 NT)", len(entries) == 32, str(len(entries)))
    deu_entries = [b for b in entries if b.get("code") == "DEU" or b.get("slug") == "deu"]
    check("index has exactly one DEU entry", len(deu_entries) == 1, str(len(deu_entries)))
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
        check("DEU is the fifth entry (after NUM, before NT)", len(entries) > 4 and entries[4].get("slug") == "deu",
              str(entries[4].get("slug") if len(entries) > 4 else None))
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
    if deu_entries:
        entry = deu_entries[0]
        check("index DEU path", entry.get("path") == "data/books/deu.json")
        check("index DEU slug", entry.get("slug") == "deu")
        check("index DEU name", entry.get("name") == "신명기")
        check("index DEU name_en", entry.get("name_en") == "Deuteronomy")
        check("index DEU testament OT", entry.get("testament") == "OT")
        check("index DEU chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index DEU total_chapters == 34", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index DEU is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index DEU editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index DEU he_is_translation = false", entry.get("he_is_translation") is False)
        check("index DEU verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index DEU ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index DEU he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code DEU", data["book"]["code"] == "DEU")
    check("book slug deu", data["book"]["slug"] == "deu")
    check("book name 신명기", data["book"]["name"] == "신명기")
    check("book name_en Deuteronomy", data["book"].get("name_en") == "Deuteronomy")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 34", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check("data chapters length >= 1 and <= 10 (batch 1 defined)", 1 <= loaded_n <= BATCH_CHAPTERS, str(loaded_n))
    check("batch 1 is partial: 10 chapters loaded, is_partial true", loaded_n == 10 and data["book"]["is_partial"] is True,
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='DEU'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Deut.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_DEU_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Deut"]', OSIS_NS)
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
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (WLC)")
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
            # versification: chapters 1..10 are aligned 1:1 — no he_ref allowed
            wlc_used.append(ref)
            if "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
                he_ref_found.append(ref)
            if wlc_src is not None:
                expected_he = wlc_src.get(ref, "")
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref}")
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

    expected_slots = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned WLC chapter counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("total KRV rows matches pinned KRV chapter counts", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    check("verse-number difference verses (he_ref) none in 1..10 (aligned 1:1)", he_ref_found == [],
          str(he_ref_found[:5]))
    check("WLC verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (6:19)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq except WLC 4.20 Deut 9:20 (source has none)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exception present (9:20 only in 1..10)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check("no reversed nun (U+05C6) anywhere in Deuteronomy 1..10", reversed_found == [],
          str(reversed_found))
    check("no puncta extraordinaria (U+05C4/U+05C5) in Deuteronomy 1..10", puncta_found == [],
          str(puncta_found))
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} verses", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} verses", paseq_verses == exp_paseq, str(paseq_verses))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite DEU rows == 956", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Deut.xml (reading text, 1:1)", he_mismatch == 0, str(he_mismatch))
        check("Deut.xml WLC verses == 959", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [(c, v) for c in range(1, loaded_n + 1)
                        for v in range(1, EXPECTED_CHAPTER_VERSE_COUNTS[c - 1] + 1)]
        check("every slot maps to a distinct WLC verse (1..loaded, aligned 1:1)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Deut 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Deuteronomy 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_slots} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_slots,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_slots}")
            check("source Deuteronomy 1..10: KRV rows == WLC verses minus 6:19",
                  krv_batch == wlc_batch - set(expected_omitted),
                  f"missing {sorted((wlc_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (wlc_batch - set(expected_omitted)))[:5]}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_deu = json.dumps(data, ensure_ascii=False)
    check("deu.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_deu and '\"badge\":\"번역본\"' not in raw_deu)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_DEU_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("deu.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 2), (1, 46), (2, 1), (2, 10), (2, 12), (2, 20), (2, 23), (2, 33), (2, 37),
        (3, 9), (3, 11), (3, 13), (3, 14), (3, 29), (4, 1), (4, 2), (4, 16), (4, 17), (4, 18), (4, 49),
        (5, 6), (5, 10), (5, 22), (5, 33), (6, 4), (6, 18), (6, 19), (6, 20), (6, 25),
        (7, 8), (7, 9), (7, 26), (8, 2), (8, 20), (9, 1), (9, 20), (9, 29), (10, 6), (10, 9), (10, 22),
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
    check("bracketed verses in loaded Deuteronomy chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses match expected (2:10·2:12·2:20·2:23·3:9·3:11·3:13·3:14·10:6·10:9)",
          paren_found == expected_parens, f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:33·3:25·4:16·4:17·4:18·5:22·7:8)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Deuteronomy chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Deuteronomy chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")

    if loaded_n >= 1:
        check("1:1 Korean text (opening verse)",
              vmap.get((1, 1), {}).get("ko") == "이는 모세가 요단 저편 숩 맞은편의 아라바 광야 곧 바란과 도벨과 라반과 하세롯과 디사합 사이에서 이스라엘 무리에게 선포한 말씀이니라",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:1 WLC Hebrew text (אֵ֣לֶּה הַדְּבָרִ֗ים ... וְדִ֥י זָהָֽב׃)",
              vmap.get((1, 1), {}).get("he") == "אֵ֣לֶּה הַדְּבָרִ֗ים אֲשֶׁ֨ר דִּבֶּ֤ר מֹשֶׁה֙ אֶל־כָּל־יִשְׂרָאֵ֔ל בְּעֵ֖בֶר הַיַּרְדֵּ֑ן בַּמִּדְבָּ֡ר בָּֽעֲרָבָה֩ מ֨וֹל ס֜וּף בֵּֽין־פָּארָ֧ן וּבֵֽין־תֹּ֛פֶל וְלָבָ֥ן וַחֲצֵרֹ֖ת וְדִ֥י זָהָֽב׃",
              str(vmap.get((1, 1), {}).get("he")))
        check("1:2 Korean text (호렙산에서 세일산을 지나 ...)",
              vmap.get((1, 2), {}).get("ko") == "호렙산에서 세일산을 지나 가데스 바네아에까지 열 하룻길이었더라",
              str(vmap.get((1, 2), {}).get("ko")))
        check("1:2 WLC Hebrew text (אַחַ֨ד עָשָׂ֥ר יוֹם֙ ... קָדֵ֥שׁ בַּרְנֵֽעַ׃)",
              vmap.get((1, 2), {}).get("he") == "אַחַ֨ד עָשָׂ֥ר יוֹם֙ מֵֽחֹרֵ֔ב דֶּ֖רֶךְ הַר־שֵׂעִ֑יר עַ֖ד קָדֵ֥שׁ בַּרְנֵֽעַ׃",
              str(vmap.get((1, 2), {}).get("he")))
        check("1:46 Korean text (last verse of chapter 1)",
              vmap.get((1, 46), {}).get("ko") == "너희가 가데스에 여러날 동안 거하였었나니 곧 너희가 그곳에 거하던 날 수대로니라",
              str(vmap.get((1, 46), {}).get("ko")))
        check("1:46 WLC Hebrew text (וַתֵּשְׁב֥וּ בְקָדֵ֖שׁ ... יְשַׁבְתֶּֽם׃)",
              vmap.get((1, 46), {}).get("he") == "וַתֵּשְׁב֥וּ בְקָדֵ֖שׁ יָמִ֣ים רַבִּ֑ים כַּיָּמִ֖ים אֲשֶׁ֥ר יְשַׁבְתֶּֽם׃",
              str(vmap.get((1, 46), {}).get("he")))
        check("chapters 1..10: he_note only at ketiv/qere verses (2:33, 5:10, 7:9, 8:2)",
              sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)
              == [(2, 33), (5, 10), (7, 9), (8, 2)],
              str(sorted(ref for ref, x in vmap.items() if "he_note" in x and ref[0] <= 10)))
    if loaded_n >= 2:
        check("2:1 Korean text (우리가 회정하여 여호와께서 내게 명하신대로 홍해 길로 ...)",
              vmap.get((2, 1), {}).get("ko") == "우리가 회정하여 여호와께서 내게 명하신대로 홍해 길로 광야에 들어가서 여러날 동안 세일산을 두루 행하더니",
              str(vmap.get((2, 1), {}).get("ko")))
        x233 = vmap.get((2, 33), {})
        check("2:33 ketiv/qere: ketiv בנו, qere בָּנָ֖יו kept",
              x233.get("ketiv") == "בנו" and x233.get("qere") == "בָּנָ֖יו", str(x233)[:200])
        check("2:33 he carries qere reading (בָּנָ֖יו) and not the ketiv",
              "בָּנָ֖יו" in x233.get("he", "") and "בנו" not in x233.get("he", ""), x233.get("he", ""))
        check("2:33 he_note lists ketiv and qere",
              "בנו" in x233.get("he_note", "") and "בָּנָ֖יו" in x233.get("he_note", ""),
              str(x233.get("he_note")))
        check("2:33 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x233 and "절 번호 차이" not in x233.get("he_note", ""), str(x233.get("he_ref")))
        check("2:10 Korean text opens the parenthesis pair (옛적에 엠 사람이 ...)",
              vmap.get((2, 10), {}).get("ko", "").startswith("(옛적에 엠 사람이 거기 거하여")
              and vmap.get((2, 10), {}).get("ko", "").endswith("키가 크므로"),
              str(vmap.get((2, 10), {}).get("ko"))[:60])
        check("2:12 Korean text closes the parenthesis pair (…일반이었느니라)",
              vmap.get((2, 12), {}).get("ko", "").endswith("일반이었느니라)"),
              str(vmap.get((2, 12), {}).get("ko"))[-30:])
        check("2:37 Korean text (last verse of chapter 2)",
              vmap.get((2, 37), {}).get("ko") == "오직 암몬 족속의 땅 얍복강 가와 산지에 있는 성읍들과 무릇 우리 하나님 여호와께서 우리의 가기를 금하신 곳은 네가 가까이 하지 못하였느니라",
              str(vmap.get((2, 37), {}).get("ko")))
    if loaded_n >= 3:
        check("3:9 Korean text keeps parentheses ((헤르몬산을 시돈 사람은 시룐이라 …))",
              vmap.get((3, 9), {}).get("ko") == "(헤르몬산을 시돈 사람은 시룐이라 칭하고 아모리 족속은 스닐이라 칭하였느니라)",
              str(vmap.get((3, 9), {}).get("ko")))
        check("3:9 aligned 1:1 (no he_ref)", "he_ref" not in vmap.get((3, 9), {}) and "he_note" not in vmap.get((3, 9), {}),
              str(vmap.get((3, 9), {}).get("he_ref")))
        check("3:11 Korean text keeps parentheses ((르바임 족속의 남은 자는 …))",
              vmap.get((3, 11), {}).get("ko", "").startswith("(르바임 족속의 남은 자는 바산 왕 옥뿐이었으며")
              and vmap.get((3, 11), {}).get("ko", "").endswith("광이 네 규빗이니라)"),
              str(vmap.get((3, 11), {}).get("ko"))[:60])
        check("3:13 Korean text opens the parenthesis pair (… (바산을 옛적에는 …)",
              "(바산을 옛적에는 르바임의 땅이라 칭하더니" in vmap.get((3, 13), {}).get("ko", ""),
              str(vmap.get((3, 13), {}).get("ko"))[-40:])
        check("3:14 Korean text closes the parenthesis pair (… 오늘까지 이르느니라)",
              vmap.get((3, 14), {}).get("ko", "").endswith("오늘까지 이르느니라)"),
              str(vmap.get((3, 14), {}).get("ko"))[-30:])
        check("3:29 Korean text (last verse of chapter 3)",
              vmap.get((3, 29), {}).get("ko") == "그때에 우리가 벧브올 맞은편 골짜기에 거하였었느니라",
              str(vmap.get((3, 29), {}).get("ko")))
    if loaded_n >= 4:
        check("4:1 Korean text (이스라엘아 이제 내가 너희에게 가르치는 규례와 법도를 듣고 준행하라 …)",
              vmap.get((4, 1), {}).get("ko", "").startswith("이스라엘아 이제 내가 너희에게 가르치는 규례와 법도를 듣고 준행하라"),
              str(vmap.get((4, 1), {}).get("ko"))[:60])
        check("4:2 Korean text (no parenthesis, verbatim)",
              vmap.get((4, 2), {}).get("ko") == "내가 너희에게 명하는 말을 너희는 가감하지 말고 내가 너희에게 명하는 너희 하나님 여호와의 명령을 지키라",
              str(vmap.get((4, 2), {}).get("ko")))
        check("4:2 WLC Hebrew text (לֹ֣א תֹסִ֗פוּ ... מְצַוֶּ֥ה אֶתְכֶֽם׃)",
              vmap.get((4, 2), {}).get("he") == "לֹ֣א תֹסִ֗פוּ עַל־הַדָּבָר֙ אֲשֶׁ֤ר אָנֹכִי֙ מְצַוֶּ֣ה אֶתְכֶ֔ם וְלֹ֥א תִגְרְע֖וּ מִמֶּ֑נּוּ לִשְׁמֹ֗ר אֶת־מִצְוֺת֙ יְהוָ֣ה אֱלֹֽהֵיכֶ֔ם אֲשֶׁ֥ר אָנֹכִ֖י מְצַוֶּ֥ה אֶתְכֶֽם׃",
              str(vmap.get((4, 2), {}).get("he")))
        check("4:16·4:17·4:18 Korean text keeps commas",
              "," in vmap.get((4, 16), {}).get("ko", "")
              and "," in vmap.get((4, 17), {}).get("ko", "")
              and "," in vmap.get((4, 18), {}).get("ko", ""),
              str(vmap.get((4, 18), {}).get("ko"))[-30:])
        check("4:49 Korean text (last verse of chapter 4)",
              vmap.get((4, 49), {}).get("ko") == "요단 이편 곧 그 동편 온 아라바니 비스가 산록 아래 아라바의 바다까지니라",
              str(vmap.get((4, 49), {}).get("ko")))
    if loaded_n >= 5:
        check("5:6 Korean text (나는 너를 애굽 땅에서 종 되었던 집에서 인도하여 낸 너희 하나님 여호와로라)",
              vmap.get((5, 6), {}).get("ko") == "나는 너를 애굽 땅에서 종 되었던 집에서 인도하여 낸 너희 하나님 여호와로라",
              str(vmap.get((5, 6), {}).get("ko")))
        check("5:6 WLC Hebrew text ignores the alternative Decalogue readings (אָֽנֹכִי֙ יְהוָ֣ה ... עֲבָדִֽים׃)",
              vmap.get((5, 6), {}).get("he") == "אָֽנֹכִי֙ יְהוָ֣ה אֱלֹהֶ֔יךָ אֲשֶׁ֧ר הוֹצֵאתִ֛יךָ מֵאֶ֥רֶץ מִצְרַ֖יִם מִבֵּ֥ית עֲבָדִֽים׃",
              str(vmap.get((5, 6), {}).get("he")))
        x510 = vmap.get((5, 10), {})
        check("5:10 ketiv/qere: ketiv מצותו, qere מִצְוֺתָֽי kept",
              x510.get("ketiv") == "מצותו" and x510.get("qere") == "מִצְוֺתָֽי", str(x510)[:200])
        check("5:10 he carries qere reading (מִצְוֺתָֽי) and not the ketiv",
              "מִצְוֺתָֽי" in x510.get("he", "") and "מצותו" not in x510.get("he", ""), x510.get("he", ""))
        check("5:10 he equals WLC reading text with no alternative-reading duplication",
              x510.get("he") == "וְעֹ֥שֶׂה חֶ֖סֶד לַֽאֲלָפִ֑ים לְאֹהֲבַ֖י וּלְשֹׁמְרֵ֥י מִצְוֺתָֽי׃",
              x510.get("he", ""))
        check("5:10 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x510 and "절 번호 차이" not in x510.get("he_note", ""), str(x510.get("he_ref")))
        check("5:22 Korean text keeps commas (불 가운데, 구름 가운데, 흑암 가운데서)",
              vmap.get((5, 22), {}).get("ko") == "여호와께서 이 모든 말씀을 산 위 불 가운데, 구름 가운데, 흑암 가운데서 큰 음성으로 너희 총회에 이르신 후에 더 말씀하지 아니하시고 그것을 두 돌판에 써서 내게 주셨느니라",
              str(vmap.get((5, 22), {}).get("ko")))
        check("5:33 Korean text (last verse of chapter 5)",
              vmap.get((5, 33), {}).get("ko") == "너희 하나님 여호와께서 너희에게 명하신 모든 도를 행하라 그리하면 너희가 삶을 얻고 복을 얻어서 너희의 얻은 땅에서 너희의 날이 장구하리라",
              str(vmap.get((5, 33), {}).get("ko")))
    if loaded_n >= 6:
        check("6:4 Korean text (이스라엘아 들으라 우리 하나님 여호와는 오직 하나인 여호와시니)",
              vmap.get((6, 4), {}).get("ko") == "이스라엘아 들으라 우리 하나님 여호와는 오직 하나인 여호와시니",
              str(vmap.get((6, 4), {}).get("ko")))
        check("6:4 WLC Hebrew text keeps both large letters inline (שְׁמַ֖ע ... אֶחָֽד׃)",
              vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃",
              str(vmap.get((6, 4), {}).get("he")))
        x619 = vmap.get((6, 19), {})
        check("6:19 is a ko_omitted slot (ko null, ko_omitted true, standard ko_note)",
              x619.get("ko") is None and x619.get("ko_omitted") is True and x619.get("ko_note") == KO_OMITTED_NOTE,
              str(x619)[:200])
        check("6:19 WLC Hebrew text (לַהֲדֹ֥ף ... יְהוָֽה׃) kept with sof pasuq",
              x619.get("he") == "לַהֲדֹ֥ף אֶת־כָּל־אֹיְבֶ֖יךָ מִפָּנֶ֑יךָ כַּאֲשֶׁ֖ר דִּבֶּ֥ר יְהוָֽה׃",
              str(x619.get("he")))
        check("6:19 aligned 1:1 (no he_ref, no he_note)",
              "he_ref" not in x619 and "he_note" not in x619, str(x619.get("he_ref")))
        check("chapter 6 has 25 WLC slots / 24 KRV verses (omitted_ko_verses [19])",
              data["chapters"][5]["verse_count"] == 25 and data["chapters"][5]["ko_count"] == 24
              and data["chapters"][5]["omitted_ko_verses"] == [19],
              str({k: data["chapters"][5][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
        check("6:20 Korean text follows the omitted slot (후일에 네 아들이 네게 묻기를 …)",
              vmap.get((6, 20), {}).get("ko", "").startswith("후일에 네 아들이 네게 묻기를"),
              str(vmap.get((6, 20), {}).get("ko"))[:40])
        check("6:25 Korean text (last verse of chapter 6)",
              vmap.get((6, 25), {}).get("ko") == "우리가 그 명하신대로 이 모든 명령을 우리 하나님 여호와 앞에서 삼가 지키면 그것이 곧 우리의 의로움이니라 할찌니라",
              str(vmap.get((6, 25), {}).get("ko")))
        check("6:25 WLC Hebrew text (וּצְדָקָ֖ה ... צִוָּֽנוּ׃)",
              vmap.get((6, 25), {}).get("he") == "וּצְדָקָ֖ה תִּֽהְיֶה־לָּ֑נוּ כִּֽי־נִשְׁמֹ֨ר לַעֲשׂ֜וֹת אֶת־כָּל־הַמִּצְוָ֣ה הַזֹּ֗את לִפְנֵ֛י יְהוָ֥ה אֱלֹהֵ֖ינוּ כַּאֲשֶׁ֥ר צִוָּֽנוּ׃",
              str(vmap.get((6, 25), {}).get("he")))
    if loaded_n >= 7:
        check("7:8 Korean text keeps comma (사랑하심을 인하여, 또는 …)",
              vmap.get((7, 8), {}).get("ko") == "여호와께서 다만 너희를 사랑하심을 인하여, 또는 너희 열조에게 하신 맹세를 지키려 하심을 인하여 자기의 권능의 손으로 너희를 인도하여 내시되 너희를 그 종 되었던 집에서 애굽 왕 바로의 손에서 속량하셨나니",
              str(vmap.get((7, 8), {}).get("ko"))[:80])
        x79 = vmap.get((7, 9), {})
        check("7:9 ketiv/qere: ketiv מצותו, qere מִצְוֺתָ֖יו kept",
              x79.get("ketiv") == "מצותו" and x79.get("qere") == "מִצְוֺתָ֖יו", str(x79)[:200])
        check("7:9 he carries qere reading (מִצְוֺתָ֖יו) and not the ketiv",
              "מִצְוֺתָ֖יו" in x79.get("he", "") and "מצותו" not in x79.get("he", ""), x79.get("he", ""))
        check("7:9 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x79 and "절 번호 차이" not in x79.get("he_note", ""), str(x79.get("he_ref")))
        check("7:26 Korean text (last verse of chapter 7)",
              vmap.get((7, 26), {}).get("ko") == "너는 가증한 것을 네 집에 들이지 말라 너도 그와 같이 진멸 당할 것이 될까 하노라 너는 그것을 극히 꺼리며 심히 미워하라 그것은 진멸 당할 것임이니라",
              str(vmap.get((7, 26), {}).get("ko")))
    if loaded_n >= 8:
        x82 = vmap.get((8, 2), {})
        check("8:2 ketiv/qere: ketiv מצותו, qere מִצְוֺתָ֖יו kept",
              x82.get("ketiv") == "מצותו" and x82.get("qere") == "מִצְוֺתָ֖יו", str(x82)[:200])
        check("8:2 he carries qere reading (מִצְוֺתָ֖יו) and not the ketiv",
              "מִצְוֺתָ֖יו" in x82.get("he", "") and "מצותו" not in x82.get("he", ""), x82.get("he", ""))
        check("8:2 aligned 1:1 (no he_ref; he_note only ketiv/qere)",
              "he_ref" not in x82 and "절 번호 차이" not in x82.get("he_note", ""), str(x82.get("he_ref")))
        check("8:20 Korean text (last verse of chapter 8)",
              vmap.get((8, 20), {}).get("ko") == "여호와께서 너희의 앞에서 멸망시키신 민족들 같이 너희도 멸망하리니 이는 너희가 너희 하나님 여호와의 소리를 청종치 아니함이니라",
              str(vmap.get((8, 20), {}).get("ko")))
    if loaded_n >= 9:
        check("9:1 Korean text (이스라엘아 들으라 네가 오늘 요단을 건너 …)",
              vmap.get((9, 1), {}).get("ko", "").startswith("이스라엘아 들으라 네가 오늘 요단을 건너"),
              str(vmap.get((9, 1), {}).get("ko"))[:50])
        x920 = vmap.get((9, 20), {})
        check("9:20 Korean text exact (여호와께서 또 아론에게 진노하사 …)",
              x920.get("ko") == "여호와께서 또 아론에게 진노하사 그를 멸하려 하셨으므로 내가 그 때에도 아론을 위하여 기도하고",
              str(x920.get("ko")))
        check("9:20 WLC has no sof pasuq (kept verbatim: … בָּעֵ֥ת הַהִֽוא)",
              x920.get("he") == "וּֽבְאַהֲרֹ֗ן הִתְאַנַּ֧ף יְהוָ֛ה מְאֹ֖ד לְהַשְׁמִיד֑וֹ וָֽאֶתְפַּלֵּ֛ל גַּם־בְּעַ֥ד אַהֲרֹ֖ן בָּעֵ֥ת הַהִֽוא"
              and not x920.get("he", "").endswith("׃"),
              x920.get("he", ""))
        check("9:29 Korean text (last verse of chapter 9)",
              vmap.get((9, 29), {}).get("ko") == "그들은 주의 큰 능력과 펴신 팔로 인도하여 내신 주의 백성 곧 주의 기업이로소이다 하였었노라",
              str(vmap.get((9, 29), {}).get("ko"))[:50])
    if loaded_n >= 10:
        check("10:6 Korean text opens parenthesis pair ((이스라엘 자손이 브에롯 브네야아간에서 발행하여 …)",
              vmap.get((10, 6), {}).get("ko", "").startswith("(이스라엘 자손이 브에롯 브네야아간에서 발행하여"),
              str(vmap.get((10, 6), {}).get("ko"))[:50])
        check("10:9 Korean text closes parenthesis pair (… 여호와가 그의 기업이시니라)",
              vmap.get((10, 9), {}).get("ko", "").endswith("여호와가 그의 기업이시니라)"),
              str(vmap.get((10, 9), {}).get("ko"))[-30:])
        check("10:22 Korean text (last verse of chapter 10)",
              vmap.get((10, 22), {}).get("ko") == "애굽에 내려간 네 열조가 겨우 칠십인이었으나 이제는 네 하나님 여호와께서 너를 하늘의 별 같이 많게 하셨느니라",
              str(vmap.get((10, 22), {}).get("ko")))
        check("10:22 WLC Hebrew text (בְּשִׁבְעִ֣ים נֶ֔פֶשׁ ... לָרֹֽב׃)",
              vmap.get((10, 22), {}).get("he") == "בְּשִׁבְעִ֣ים נֶ֔פֶשׁ יָרְד֥וּ אֲבֹתֶ֖יךָ מִצְרָ֑יְמָהּ וְעַתָּ֗ה שָֽׂמְךָ֙ יְהוָ֣ה אֱלֹהֶ֔יךָ כְּכוֹכְבֵ֥י הַשָּׁמַ֖יִם לָרֹֽב׃",
              str(vmap.get((10, 22), {}).get("he")))
        check("chapters 1..10 have 46, 37, 29, 49, 33, 25, 26, 20, 29, 22 verse slots (316; KRV 315)",
              [c["verse_count"] for c in data["chapters"][:10]] == [46, 37, 29, 49, 33, 25, 26, 20, 29, 22]
              and [c["ko_count"] for c in data["chapters"][:10]] == [46, 37, 29, 49, 33, 24, 26, 20, 29, 22]
              and total_slots == 316 and total_ko == 315,
              f"{[c['verse_count'] for c in data['chapters'][:10]]} / total {total_slots}, ko {total_ko}")
        check("chapters 1..10 aligned 1:1 with WLC (no he_ref in 1..10)",
              not any("he_ref" in x for ch in data["chapters"][:min(loaded_n, 10)] for x in ch["verses"]),
              str([r for r in he_ref_found if r[0] <= 10][:5]))
        check("batch 1 partial state: 10 chapters, 316 slots / 315 ko, is_partial true, total_chapters 34",
              loaded_n == 10 and total_slots == 316 and total_ko == 315
              and data["book"]["is_partial"] is True and data["book"]["total_chapters"] == 34,
              f"{loaded_n} chapters, {total_slots} slots, is_partial={data['book']['is_partial']}, total={data['book']['total_chapters']}")
        if wlc_src is not None:
            check("large letters: 6:4 only (2 inline x-large seg letters ע, ד) — parsed he keeps them",
                  vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃"
                  and large_letters == [(6, 4, "ע"), (6, 4, "ד")],
                  f"{vmap.get((6, 4), {}).get('he')} / {large_letters}")
        else:
            check("large letters: 6:4 he carries both large letters inline (שְׁמַ֖ע ... אֶחָֽד׃)",
                  vmap.get((6, 4), {}).get("he") == "שְׁמַ֖ע יִשְׂרָאֵ֑ל יְהוָ֥ה אֱלֹהֵ֖ינוּ יְהוָ֥ה ׀ אֶחָֽד׃",
                  str(vmap.get((6, 4), {}).get("he")))

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check("ketiv/qere verses in loaded chapters match expected (2:33, 5:10, 7:9, 8:2)", qere_in_data == expected_qere_refs,
          f"{qere_in_data} vs {expected_qere_refs}")
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
                  "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded Deuteronomy chapters == 6:19 only",
          omitted_found == [(6, 19)], str(omitted_found))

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
