#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Ezra sequential data (data/books/ezr.json).

Ezra is a 10-chapter Old Testament book added in one complete batch
(chapters 1..10, 280 verse slots, is_partial false, total_chapters 10).

Checks (exit non-zero on any failure):
  1. index.json EZR entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 10, is_partial false) + ezr.json
     structure, chapters 1..10, contiguous verse numbers; GEN first, EXO second,
     LEV third, NUM fourth, DEU fifth, JOS sixth, JDG seventh, RUT eighth, ...
     2CH fourteenth and EZR fifteenth (after 2CH, before the New Testament);
     the 27 NT entries (MAT .. REV) present, in order and untouched; the
     previous 41 entries (GEN .. 2CH + NT) are exactly unchanged;
     index has 42 book entries.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses — Ezra has no omission (0 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) — WLC 4.20 Ezra has no exception
     (280/280 verses in the whole book).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 280 Ezra rows (no omission).
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Ezra.xml (openscriptures/morphhb, when --wlc is given) — chapters 1..10
     are aligned 1:1 with WLC verse numbers (no he_ref anywhere in the book).
     Every WLC verse 1..10 is used once. Ezra's Aramaic sections (4:8..6:18 and
     7:12..26) are kept verbatim from the WLC source (no conversion).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (280 WLC verses / 280 KRV rows · 280 slots,
     10 chapters).
  8. Punctuation printed in the 1961 text is kept verbatim: comma at 1:11,
     5:14, 6:3, 6:5, 6:18 and 7:22; Ezra 1..10 has no parentheses, square
     brackets, periods, 낫표 or ellipsis. Parentheses, brackets, period,
     ellipsis, 낫표: none.
  9. Ketiv/qere:
     - 29 verses carry ketiv/qere pairs (37 pairs): 2:1 (נבוכדנצור /
       נְבוּכַדְנֶצַּ֥ר), 2:46 (שמלי / שַׁלְמַ֖י), 2:50 two pairs (מעינים /
       מְעוּנִ֖ים · נפיסים / נְפוּסִֽים), 3:3 (ויעל / וַיַּעֲל֨וּ), 4:2
       (ולא / וְל֣וֹ), 4:4 (ומבלהים / וּֽמְבַהֲלִ֥ים), 4:7 two pairs (כנותו /
       כְּנָוֺתָ֔יו · ארתחששתא / אַרְתַּחְשַׁ֖שְׂתְּ), 4:9 two pairs (ארכוי /
       אַרְכְּוָיֵ֤א · דהוא / דֶּהָיֵ֖א), 4:12 three pairs (ובאישתא /
       וּבִֽישְׁתָּא֙ · ושורי / וְשׁוּרַיָּ֣א · אשכללו / שַׁכְלִ֔ילוּ), 4:23
       (ארתחששתא / אַרְתַּחְשַׁ֣שְׂתְּ), 5:1 two pairs (נביאה / נְבִיָּ֗א ·
       נביאיא / נְבִיַּיָּ֔א), 5:2 (נביאיא / נְבִיַּיָּ֥א), 5:12 (כסדיא /
       כַּסְדָּאָ֑ה), 5:15 (אלה / אֵ֚ל), 6:14 (נביאה / נְבִיָּ֔א), 6:17
       (לחטיא / לְחַטָּאָ֤ה), 7:18 two pairs (עליך / עֲלָ֨ךְ · אחיך /
       אֶחָ֜ךְ), 7:25 (דאנין / דָּאיְנִין֙), 7:26 (לשרשו / לִשְׁרֹשִׁ֔י),
       8:14 (וזבוד / וְזַכּ֑וּר), 8:17 two pairs (ואוצאה / וָאֲצַוֶּ֤ה ·
       הנתונים / הַנְּתִינִים֙), 8:25 (ואשקולה / וָאֶשְׁקֳלָ֣ה), 10:2 (עולם /
       עֵילָם֙), 10:12 (כדבריך / כִּדְבָרְךָ֥), 10:29 (ירמות / וְרָמֽוֹת),
       10:35 (כלהי / כְּלֽוּהוּ), 10:37 (ויעשו / וְיַעֲשָֽׂי), 10:43 (ידו /
       יַדַּ֥י), 10:44 (נשאי / נָשְׂא֖וּ).
       `he` carries the qere reading and the verse keeps ketiv, qere and
       he_note fields. Morpheme dividers ("/") are removed from ketiv/qere.
     - No qere-only verse (qere reading with no ketiv word) and no ketiv-only
       verse (empty qere reading) anywhere in Ezra.
 10. Versification: chapters 1..10 are aligned 1:1 — no he_ref and no verse-number
     difference notes (he_note appears only for the ketiv/qere verses).
 11. Special marks (WLC 4.20 Ezra 1..10):
     - no reversed nun (U+05C6 ׆) and no puncta extraordinaria (U+05C4/U+05C5)
       anywhere in Ezra;
     - no large/small/suspended letters anywhere in Ezra;
     - paseq / maqqef presence by chapter as pinned from the source (1..10:
       paseq 0, 1, 1, 1, 3, 4, 2, 2, 3, 2 = 19 verses · maqqef 10, 33, 12, 22,
       16, 21, 26, 25, 13, 20 = 198 verses);
     - no-sof-pasuq exceptions: none in the whole book.

Usage:
  python3 scripts/verify_ezr_data.py \\
      --data data/books/ezr.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Ezra.xml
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
EXPECTED_WLC_EZR_SHA256 = "07fb8b1df5765fcb49f5a1c629ccbbde65ce6c93ef0db3340f19d7e27ae15aa4"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 280
EXPECTED_KRV_VERSES = 280
TOTAL_CHAPTERS = 10
BATCH_CHAPTERS = 10
BATCH_BOUNDARIES = (10,)
# WLC Ezra.xml chapter verse counts for all 10 chapters (280 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [11, 70, 13, 24, 17, 22, 28, 36, 15, 44]
# KRV 1961 chapter verse counts (pinned sqlite has all 280 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [11, 70, 13, 24, 17, 22, 28, 36, 15, 44]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [11, 70, 13, 24, 17, 22, 28, 36, 15, 44]

EXPECTED_NO_SOF_PASUQ_ALL: list[tuple[int, int]] = []

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    All chapters 1..10 are aligned 1:1 with WLC.
    """
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences in chapters 1..10: none (aligned 1:1).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere in Ezra 1..10 (slot = 개역한글 chapter:verse):
# (chapter, verse) -> [(ketiv, qere), ...]. 29 verses / 37 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 1): [("נבוכדנצור", "נְבוּכַדְנֶצַּ֥ר")],
    (2, 46): [("שמלי", "שַׁלְמַ֖י")],
    (2, 50): [("מעינים", "מְעוּנִ֖ים"), ("נפיסים", "נְפוּסִֽים")],
    (3, 3): [("ויעל", "וַיַּעֲל֨וּ")],
    (4, 2): [("ולא", "וְל֣וֹ")],
    (4, 4): [("ומבלהים", "וּֽמְבַהֲלִ֥ים")],
    (4, 7): [("כנותו", "כְּנָוֺתָ֔יו"), ("ארתחששתא", "אַרְתַּחְשַׁ֖שְׂתְּ")],
    (4, 9): [("ארכוי", "אַרְכְּוָיֵ֤א"), ("דהוא", "דֶּהָיֵ֖א")],
    (4, 12): [("ובאישתא", "וּבִֽישְׁתָּא֙"), ("ושורי", "וְשׁוּרַיָּ֣א"), ("אשכללו", "שַׁכְלִ֔ילוּ")],
    (4, 23): [("ארתחששתא", "אַרְתַּחְשַׁ֣שְׂתְּ")],
    (5, 1): [("נביאה", "נְבִיָּ֗א"), ("נביאיא", "נְבִיַּיָּ֔א")],
    (5, 2): [("נביאיא", "נְבִיַּיָּ֥א")],
    (5, 12): [("כסדיא", "כַּסְדָּאָ֑ה")],
    (5, 15): [("אלה", "אֵ֚ל")],
    (6, 14): [("נביאה", "נְבִיָּ֔א")],
    (6, 17): [("לחטיא", "לְחַטָּאָ֤ה")],
    (7, 18): [("עליך", "עֲלָ֨ךְ"), ("אחיך", "אֶחָ֜ךְ")],
    (7, 25): [("דאנין", "דָּאיְנִין֙")],
    (7, 26): [("לשרשו", "לִשְׁרֹשִׁ֔י")],
    (8, 14): [("וזבוד", "וְזַכּ֑וּר")],
    (8, 17): [("ואוצאה", "וָאֲצַוֶּ֤ה"), ("הנתונים", "הַנְּתִינִים֙")],
    (8, 25): [("ואשקולה", "וָאֶשְׁקֳלָ֣ה")],
    (10, 2): [("עולם", "עֵילָם֙")],
    (10, 12): [("כדבריך", "כִּדְבָרְךָ֥")],
    (10, 29): [("ירמות", "וְרָמֽוֹת")],
    (10, 35): [("כלהי", "כְּלֽוּהוּ")],
    (10, 37): [("ויעשו", "וְיַעֲשָֽׂי")],
    (10, 43): [("ידו", "יַדַּ֥י")],
    (10, 44): [("נשאי", "נָשְׂא֖וּ")],
}
# Verses with a qere reading and no ketiv word: none in Ezra.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Verses with a ketiv word and an empty qere reading: none in Ezra.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [(1, 11), (5, 14), (6, 3), (6, 5), (6, 18), (7, 22)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

# Per-chapter verse counts carrying paseq / maqqef (WLC Ezra.xml, 1..10).
EXPECTED_PASEQ_BY_CHAPTER = [0, 1, 1, 1, 3, 4, 2, 2, 3, 2]
EXPECTED_MAQQEF_BY_CHAPTER = [10, 33, 12, 22, 16, 21, 26, 25, 13, 20]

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
    """Reading text only (qere at the ketiv slot), same rules as build_ezr_data.py.

    Ezra has no qere-only and no ketiv-only verse.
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
    ap.add_argument("--data", default="data/books/ezr.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Ezra.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_ALL if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = []  # none anywhere in Ezra
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Ezra
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)", len(entries) == 66, str(len(entries)))
    ch2_entries = [b for b in entries if b.get("code") == "2CH" or b.get("slug") == "2ch"]
    check("index has exactly one 2CH entry", len(ch2_entries) == 1, str(len(ch2_entries)))
    ezr_entries = [b for b in entries if b.get("code") == "EZR" or b.get("slug") == "ezr"]
    check("index has exactly one EZR entry", len(ezr_entries) == 1, str(len(ezr_entries)))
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
        check("2CH is the fourteenth entry (after 1CH, before EZR/NT) and unchanged", len(entries) > 13 and entries[13] == EXPECTED_2CH_ENTRY,
              str(entries[13] if len(entries) > 13 else None))
        check("EZR is the fifteenth entry (after 2CH, before NT)", len(entries) > 14 and entries[14].get("slug") == "ezr",
              str(entries[14].get("slug") if len(entries) > 14 else None))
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
        entry = ezr_entries[0]
        check("index EZR path", entry.get("path") == "data/books/ezr.json")
        check("index EZR slug", entry.get("slug") == "ezr")
        check("index EZR name", entry.get("name") == "에스라")
        check("index EZR name_en", entry.get("name_en") == "Ezra")
        check("index EZR testament OT", entry.get("testament") == "OT")
        check("index EZR chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index EZR total_chapters == 10", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index EZR is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index EZR editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index EZR he_is_translation = false", entry.get("he_is_translation") is False)
        check("index EZR verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index EZR ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index EZR he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index EZR entry equals expected (complete 10 chapters, 280 slots)", entry == EXPECTED_EZR_ENTRY, str(entry))

    check("book code EZR", data["book"]["code"] == "EZR")
    check("book slug ezr", data["book"]["slug"] == "ezr")
    check("book name 에스라", data["book"]["name"] == "에스라")
    check("book name_en Ezra", data["book"].get("name_en") == "Ezra")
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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='EZR'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    large_letters: list[tuple[int, int, str]] = []
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Ezra.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_EZR_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Ezra"]', OSIS_NS)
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
            expected_ko = EXPECTED_KETIV_ONLY.get(ref)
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
            elif expected_ko is not None:
                if x.get("ketiv") != expected_ko or "qere" in x:
                    notes.append(f"ketiv-only fields mismatch at {ref}")
                if expected_ko not in he:
                    notes.append(f"he does not carry ketiv at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif ref in EXPECTED_QERE_ONLY:
                q_word = EXPECTED_QERE_ONLY[ref]
                if "ketiv" in x or "qere" in x or "he_note" in x:
                    notes.append(f"unexpected ketiv/qere/he_note fields at qere-only {ref}")
                if q_word not in he:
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
    check("omitted verses match expected subset for loaded chapters (Ezra: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq (WLC 4.20 Ezra has no exception)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("WLC 4.20 no-sof-pasuq exceptions present: none in the whole book",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Ezra 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check("puncta extraordinaria match expected (none in Ezra)",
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
        check("sqlite EZR rows == 280", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Ezra.xml (reading text, 1:1 versification)", he_mismatch == 0, str(he_mismatch))
        check("Ezra.xml WLC verses == 280", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_wlc_used = [
            r
            for c in range(1, loaded_n + 1)
            for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            for r in wlc_refs_for(c, v)
        ]
        check(f"every slot maps to distinct WLC verse(s) (chapters 1..{loaded_n} aligned 1:1)",
              len(wlc_used) == len(set(wlc_used)) and set(wlc_used) == set(exp_wlc_used),
              f"used {len(wlc_used)} distinct {len(set(wlc_used))} expected {len(exp_wlc_used)} (set {len(set(exp_wlc_used))})")
        check(f"mapped WLC refs cover WLC Ezra 1..{loaded_n} source exactly once",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Ezra 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            slot_batch = {
                (c, v)
                for c in range(1, loaded_n + 1)
                for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[c - 1] + 1)
            }
            check(f"source Ezra 1..{loaded_n}: KRV rows == slots minus omissions",
                  krv_batch == slot_batch - set(expected_omitted),
                  f"missing {sorted((slot_batch - set(expected_omitted)) - krv_batch)[:5]} extra {sorted(krv_batch - (slot_batch - set(expected_omitted)))[:5]}")
            mapped_wlc = {r for sl in slot_batch for r in wlc_refs_for(*sl)}
            check(f"source Ezra 1..{loaded_n}: mapped slots cover WLC source exactly",
                  mapped_wlc == wlc_batch,
                  f"mapped {len(mapped_wlc)} vs WLC {len(wlc_batch)}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_ezr = json.dumps(data, ensure_ascii=False)
    check("ezr.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_ezr and '\"badge\":\"번역본\"' not in raw_ezr)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_EZR_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("ezr.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 11), (2, 1), (2, 50), (3, 3), (4, 7), (4, 12),
        (5, 14), (6, 3), (6, 5), (6, 18), (7, 12), (7, 22), (7, 26),
        (8, 17), (9, 1), (10, 44),
    ]
    for ref in spot:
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
    period_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and "." in x["ko"]
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Ezra chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Ezra chapters match expected (none)", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (1:11·5:14·6:3·6:5·6:18·7:22)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in loaded Ezra chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Ezra chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Ezra chapters (1961): none, matches expected", period_found == [],
          str(period_found))

    check("1:1 Korean text (opening verse — 바사 왕 고레스 원년에 …)",
          vmap.get((1, 1), {}).get("ko") == "바사 왕 고레스 원년에 여호와께서 예레미야의 입으로 하신 말씀을 응하게 하시려고 바사 왕 고레스의 마음을 감동시키시매 저가 온 나라에 공포도 하고 조서도 내려 가로되",
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (וּבִשְׁנַ֣ת אַחַ֗ת לְכ֨וֹרֶשׁ֙ … לֵאמֹֽר׃)",
          vmap.get((1, 1), {}).get("he") == "וּבִשְׁנַ֣ת אַחַ֗ת לְכ֨וֹרֶשׁ֙ מֶ֣לֶךְ פָּרַ֔ס לִכְל֥וֹת דְּבַר־יְהוָ֖ה מִפִּ֣י יִרְמְיָ֑ה הֵעִ֣יר יְהוָ֗ה אֶת־ר֨וּחַ֙ כֹּ֣רֶשׁ מֶֽלֶךְ־פָּרַ֔ס וַיַּֽעֲבֶר־קוֹל֙ בְּכָל־מַלְכוּת֔וֹ וְגַם־בְּמִכְתָּ֖ב לֵאמֹֽר׃",
          str(vmap.get((1, 1), {}).get("he")))
    check("1:11 Korean text keeps comma (금, 은기명의 도합이 …)",
          vmap.get((1, 11), {}).get("ko") == "금, 은기명의 도합이 오천 사백이라 사로잡힌 자를 바벨론에서 예루살렘으로 데리고 올 때에 세스바살이 그 기명들을 다 가지고 왔더라",
          str(vmap.get((1, 11), {}).get("ko")))
    check("chapter 1 has 11 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 11 and data["chapters"][0]["ko_count"] == 11
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    x21 = vmap.get((2, 1), {})
    check("2:1 ketiv/qere: ketiv נבוכדנצור, qere נְבוּכַדְנֶצַּ֥ר kept",
          x21.get("ketiv") == "נבוכדנצור" and x21.get("qere") == "נְבוּכַדְנֶצַּ֥ר", str(x21)[:200])
    check("2:1 he carries qere reading (נְבוּכַדְנֶצַּ֥ר) and not the ketiv",
          "נְבוּכַדְנֶצַּ֥ר" in x21.get("he", "") and "נבוכדנצור" not in x21.get("he", ""), x21.get("he", ""))
    x250 = vmap.get((2, 50), {})
    check("2:50 ketiv/qere two pairs: ketiv מעינים · נפיסים, qere מְעוּנִ֖ים · נְפוּסִֽים",
          x250.get("ketiv") == "מעינים נפיסים" and x250.get("qere") == "מְעוּנִ֖ים נְפוּסִֽים", str(x250)[:250])
    check("2:50 he carries both qere readings and no ketiv",
          "מְעוּנִ֖ים" in x250.get("he", "") and "נְפוּסִֽים" in x250.get("he", "")
          and "מעינים" not in x250.get("he", "") and "נפיסים" not in x250.get("he", ""), x250.get("he", ""))
    check("chapter 2 has 70 verses (longest chapter), aligned 1:1 (no he_ref), no omission",
          data["chapters"][1]["verse_count"] == 70 and data["chapters"][1]["ko_count"] == 70
          and data["chapters"][1]["omitted_ko_verses"] == [],
          str({k: data["chapters"][1][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    x33 = vmap.get((3, 3), {})
    check("3:3 ketiv/qere: ketiv ויעל, qere וַיַּעֲל֨וּ kept",
          x33.get("ketiv") == "ויעל" and x33.get("qere") == "וַיַּעֲל֨וּ", str(x33)[:200])
    x47 = vmap.get((4, 7), {})
    check("4:7 ketiv/qere two pairs: ketiv כנותו · ארתחששתא, qere כְּנָוֺתָ֔יו · אַרְתַּחְשַׁ֖שְׂתְּ (slashes removed)",
          x47.get("ketiv") == "כנותו ארתחששתא" and x47.get("qere") == "כְּנָוֺתָ֔יו אַרְתַּחְשַׁ֖שְׂתְּ"
          and "/" not in x47.get("ketiv", "") and "/" not in x47.get("qere", ""), str(x47)[:250])
    check("4:7 he carries both qere readings and no ketiv",
          "כְּנָוֺתָ֔יו" in x47.get("he", "") and "אַרְתַּחְשַׁ֖שְׂתְּ" in x47.get("he", "")
          and "כנותו" not in x47.get("he", "") and "ארתחששתא" not in x47.get("he", ""), x47.get("he", ""))
    x412 = vmap.get((4, 12), {})
    check("4:12 ketiv/qere three pairs: ketiv ובאישתא · ושורי · אשכללו, qere וּבִֽישְׁתָּא֙ · וְשׁוּרַיָּ֣א · שַׁכְלִ֔ילוּ",
          x412.get("ketiv") == "ובאישתא ושורי אשכללו" and x412.get("qere") == "וּבִֽישְׁתָּא֙ וְשׁוּרַיָּ֣א שַׁכְלִ֔ילוּ", str(x412)[:250])
    check("4:12 he carries all three qere readings and no ketiv",
          "וּבִֽישְׁתָּא֙" in x412.get("he", "") and "וְשׁוּרַיָּ֣א" in x412.get("he", "") and "שַׁכְלִ֔ילוּ" in x412.get("he", "")
          and "ובאישתא" not in x412.get("he", "") and "אשכללו" not in x412.get("he", ""), x412.get("he", ""))
    check("4:8..6:18 Aramaic section present verbatim in both text columns (4:8 starts the Aramaic letter, 6:18 closes it)",
          vmap.get((4, 8), {}).get("he", "").startswith("רְח֣וּם בְּעֵל־טְעֵ֗ם")
          and "כְּנֵֽמָא׃" in vmap.get((4, 8), {}).get("he", "")
          and "כִּכְתָ֖ב סְפַ֥ר מֹשֶֽׁה׃" in vmap.get((6, 18), {}).get("he", ""),
          str(vmap.get((4, 8), {}).get("he", ""))[:120])
    check("5:14 Korean text keeps comma (금, 은 기명을 …)",
          vmap.get((5, 14), {}).get("ko") == "또 느부갓네살의 예루살렘 하나님의 전 속에서 금, 은 기명을 옮겨다가 바벨론 신당에 두었던 것을 고레스왕이 그 신당에서 취하여 그 세운 총독 세스바살이라 이름한 자에게 내어주고",
          str(vmap.get((5, 14), {}).get("ko")))
    check("6:3 Korean text keeps comma (… 육십 규빗으로, 광도 육십 규빗으로 하고)",
          ", 광도 육십 규빗으로 하고" in vmap.get((6, 3), {}).get("ko", ""),
          str(vmap.get((6, 3), {}).get("ko")))
    check("6:5 Korean text keeps comma (하나님의 전 금, 은 기명을 …)",
          "하나님의 전 금, 은 기명을" in vmap.get((6, 5), {}).get("ko", ""),
          str(vmap.get((6, 5), {}).get("ko")))
    check("6:18 Korean text keeps comma (제사장을 그 분반대로, 레위 사람을 …)",
          vmap.get((6, 18), {}).get("ko") == "제사장을 그 분반대로, 레위 사람을 그 반차대로 세워 예루살렘에서 하나님을 섬기게 하되 모세의 책에 기록된대로 하게 하니라",
          str(vmap.get((6, 18), {}).get("ko")))
    check("7:12 starts the second Aramaic section (모든 왕의 왕 아닥사스다는 … / אַ֨רְתַּחְשַׁ֔סְתְּא מֶ֖לֶךְ מַלְכַיָּ֑א …)",
          vmap.get((7, 12), {}).get("ko") == "모든 왕의 왕 아닥사스다는 하늘의 하나님의 율법에 완전한 학사겸 제사장 에스라에게"
          and vmap.get((7, 12), {}).get("he", "").startswith("אַ֨רְתַּחְשַׁ֔סְתְּא מֶ֖לֶךְ מַלְכַיָּ֑א"),
          str(vmap.get((7, 12), {}).get("he", ""))[:80])
    check("7:22 Korean text keeps comma (은은 일백 달란트까지, 밀은 …)",
          vmap.get((7, 22), {}).get("ko") == "은은 일백 달란트까지, 밀은 일백 고르까지, 포도주는 일백 밧까지, 기름도 일백 밧까지 하고 소금은 정수 없이 하라",
          str(vmap.get((7, 22), {}).get("ko")))
    x726 = vmap.get((7, 26), {})
    check("7:26 ketiv/qere: ketiv לשרשו, qere לִשְׁרֹשִׁ֔י kept (end of Aramaic section)",
          x726.get("ketiv") == "לשרשו" and x726.get("qere") == "לִשְׁרֹשִׁ֔י"
          and "לִשְׁרֹשִׁ֔י" in x726.get("he", "") and "לשרשו" not in x726.get("he", ""), str(x726)[:250])
    x817 = vmap.get((8, 17), {})
    check("8:17 ketiv/qere two pairs: ketiv ואוצאה · הנתונים, qere וָאֲצַוֶּ֤ה · הַנְּתִינִים֙",
          x817.get("ketiv") == "ואוצאה הנתונים" and x817.get("qere") == "וָאֲצַוֶּ֤ה הַנְּתִינִים֙", str(x817)[:250])
    check("chapter 8 has 36 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][7]["verse_count"] == 36 and data["chapters"][7]["ko_count"] == 36
          and data["chapters"][7]["omitted_ko_verses"] == [],
          str({k: data["chapters"][7][k] for k in ("verse_count", "ko_count", "omitted_ko_verses")}))
    check("9:1 Korean text (이 일 후에 방백들이 내게 나아와 가로되 …)",
          vmap.get((9, 1), {}).get("ko", "").startswith("이 일 후에 방백들이 내게 나아와 가로되 이스라엘 백성과 제사장들과 레위 사람들이"),
          str(vmap.get((9, 1), {}).get("ko"))[:80])
    x1044 = vmap.get((10, 44), {})
    check("10:44 ketiv/qere: ketiv נשאי, qere נָשְׂא֖וּ kept",
          x1044.get("ketiv") == "נשאי" and x1044.get("qere") == "נָשְׂא֖וּ", str(x1044)[:200])
    check("10:44 Korean text (last verse of Ezra — 이상은 모두 이방 여인을 취한 자라 …)",
          x1044.get("ko") == "이상은 모두 이방 여인을 취한 자라 그 중에 자녀를 낳은 여인도 있었더라",
          str(x1044.get("ko")))
    check("10:44 WLC Hebrew text (last verse of Ezra — כָּל־אֵ֕לֶּה נָשְׂא֖וּ … בָּנִֽים׃)",
          x1044.get("he") == "כָּל־אֵ֕לֶּה נָשְׂא֖וּ נָשִׁ֣ים נָכְרִיּ֑וֹת וְיֵ֣שׁ מֵהֶ֣ם נָשִׁ֔ים וַיָּשִׂ֖ימוּ בָּנִֽים׃",
          str(x1044.get("he")))
    check("complete state: 10/10 chapters, is_partial false, total_chapters 10 in data and index",
          loaded_n == TOTAL_CHAPTERS and data["book"]["is_partial"] is False
          and data["book"]["chapters"] == 10 and data["book"]["total_chapters"] == 10
          and ezr_entries and ezr_entries[0].get("is_partial") is False
          and ezr_entries[0].get("chapters") == 10,
          f"{loaded_n} / {data['book']}")
    check("chapters 1..10: 11, 70, 13, 24, 17, 22, 28, 36, 15, 44 verse slots (280; KRV 280)",
          [c["verse_count"] for c in data["chapters"]] == [11, 70, 13, 24, 17, 22, 28, 36, 15, 44]
          and [c["ko_count"] for c in data["chapters"]] == [11, 70, 13, 24, 17, 22, 28, 36, 15, 44]
          and sum(c["verse_count"] for c in data["chapters"]) == 280
          and sum(c["ko_count"] for c in data["chapters"]) == 280,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check("chapters 1..10 aligned 1:1 with WLC (no he_ref anywhere)",
          not any("he_ref" in x for ch in data["chapters"] for x in ch["verses"]),
          str(he_ref_found[:5]))
    check("whole book: 280/280 verses end with sof pasuq · paseq 19 verses · maqqef 198 verses",
          sum(1 for c in data["chapters"] for x in c["verses"] if ends_with_sof_pasuq(x["he"])) == 280
          and sum(1 for c in data["chapters"] for x in c["verses"] if PASEQ in x["he"]) == 19
          and sum(1 for c in data["chapters"] for x in c["verses"] if MAQQEF in x["he"]) == 198,
          f"sof {sum(1 for c in data['chapters'] for x in c['verses'] if ends_with_sof_pasuq(x['he']))} · paseq {sum(1 for c in data['chapters'] for x in c['verses'] if PASEQ in x['he'])} · maqqef {sum(1 for c in data['chapters'] for x in c['verses'] if MAQQEF in x['he'])}")
    check("paseq by chapter 1..10 = 0, 1, 1, 1, 3, 4, 2, 2, 3, 2 · maqqef by chapter 1..10 = 10, 33, 12, 22, 16, 21, 26, 25, 13, 20",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == [0, 1, 1, 1, 3, 4, 2, 2, 3, 2]
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == [10, 33, 12, 22, 16, 21, 26, 25, 13, 20],
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    check("whole book totals: 280 slots · 280 KRV · 280 WLC · ko_omitted 0",
          total_slots == 280 and total_ko == 280 and total_he == 280 and omitted_found == []
          and sof_pasuq_missing == 0,
          f"{total_slots} / {total_ko} / {total_he}")
    check("ketiv/qere verses in Ezra 1..10 = 29 verses / 37 pairs (2:1·2:46·2:50·3:3·4:2·4:4·4:7·4:9·4:12·4:23·5:1·5:2·5:12·5:15·6:14·6:17·7:18·7:25·7:26·8:14·8:17·8:25·10:2·10:12·10:29·10:35·10:37·10:43·10:44)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(EXPECTED_QERE.keys())
          and sum(len(EXPECTED_QERE[r]) for r in EXPECTED_QERE) == 37,
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check("qere-only verses in Ezra 1..10: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    check("ketiv-only verses in Ezra 1..10: none",
          EXPECTED_KETIV_ONLY == {} and not any("ketiv" in x and "qere" not in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    check("he_note present only at ketiv/qere verses (29), none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x) == sorted(EXPECTED_QERE.keys()),
          str(sorted(ref for ref, x in vmap.items() if "he_note" in x)))

    qere_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x or "qere" in x)
    expected_qere_refs = sorted(EXPECTED_QERE.keys())
    check("ketiv/qere verses in Ezra 1..10 match expected (29 verses)", qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    for ref in EXPECTED_QERE:
        x = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv + qere + he_note)",
              "ketiv" in x and "qere" in x and "he_note" in x, str(x.get("ketiv")))

    check("ko_omitted verses in loaded Ezra chapters match expected (none)",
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
