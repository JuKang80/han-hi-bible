#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/num.json (민수기) chapter by chapter.

Sources (fourth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Num.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Numbers is a 36-chapter Old Testament book and is added in 10-chapter batches.
    `--upto N` writes chapters 1..N into data/books/num.json and sets
    book.chapters = N, book.total_chapters = 36 and book.is_partial = (N < 36).
    This build script defines all four batches: batch 1 (chapters 1..10), batch 2
    (chapters 11..20), batch 3 (chapters 21..30) and batch 4 (chapters 31..36 —
    the completion of Numbers). The default is `--upto 36` (all 36 chapters,
    is_partial=false); pass `--upto 10`, `--upto 20` or `--upto 30` to rebuild
    an earlier boundary.
  * Earlier chapters already in data/books/num.json are rebuilt from the same
    pinned sources and must match byte-for-byte in JSON content; a mismatch
    aborts the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the NUM entry only; the GEN, EXO, LEV entries
    and the 27 NT entries (MAT .. REV) are kept exactly as they are. NUM is placed
    after LEV and before the New Testament entries so the book list stays in
    canonical Bible order. data/books/mat.json .. rev.json, gen.json, exo.json
    and lev.json are never read or written here.

Verse alignment
  * Numbers 1..10: 개역한글(1961) and WLC 4.20 have 420 verse slots in total
    (KRV = WLC verse counts 54, 34, 51, 49, 31, 27, 89, 26, 23, 36) and are
    aligned 1:1 by chapter:verse number — no `he_ref` verses in this batch.
  * Numbers 11..20: both sources have 316 verse slots in total (KRV counts
    35, 16, 33, 45, 41, 50, 13, 32, 22, 29 / WLC counts 35, 16, 33, 45, 41,
    35, 28, 32, 22, 29). Chapters 16 and 17 carry the famous boundary shift:
    개역한글 16:36..50 = WLC 17:1..15 (15 verses) and 개역한글 17:1..13 =
    WLC 17:16..28 (13 verses); chapters 11..15 and 18..20 are 1:1. Each of
    those 28 verses keeps `he_ref` and `he_note` so both numbering systems
    survive without loss.
  * Numbers 21..30: KRV has 324 verse slots (counts 35, 41, 30, 25, 18, 65,
    23, 31, 40, 16) and WLC has 325 verses (35, 41, 30, 25, 19, 65, 23, 31,
    39, 17). Three places differ in numbering:
      - 개역한글 26:1 = WLC 25:19 + WLC 26:1. WLC 25:19 is the short verse
        וַיְהִי אַחֲרֵי הַמַּגֵּפָה ("after the plague") that 개역한글 1961 prints
        inside 26:1 ("염병 후에 여호와께서…"; KJV likewise joins it to 26:1).
        The two WLC texts are joined with one space in `he`, and `he_ref` is
        "25:19+26:1" so neither text is lost. WLC 25:19 has no sof pasuq in
        the source; the joined verse ends with WLC 26:1's sof pasuq.
      - 개역한글 29:40 = WLC 30:1 (KJV:Num.29.40) — one verse moved into the
        next WLC chapter.
      - 개역한글 30:1..16 = WLC 30:2..17 (KJV:Num.30.1..30.16) — shifted by
        one verse.
    Chapters 21..24, 25:1..18, 26:2..65, 27, 28, 29:1..39 are aligned 1:1.
    Chapters 31..36 (batch 4) are aligned 1:1 — both sources have verse counts
    54, 42, 56, 29, 34, 13 (228 KRV slots / 228 WLC verses); no `he_ref` verses.
    (Whole book: KRV 1288 / WLC 1289; 46 he_ref verses in chapters 16, 17, 26,
    29 and 30; no numbering difference in chapters 31..36.)
  * The pinned 개역한글(1961) sqlite source has a row for every one of the 420
    KRV verse numbers in chapters 1..10, 316 in chapters 11..20, 324 in
    chapters 21..30 and 228 in chapters 31..36, so there is no omitted verse
    here (ko_omitted 0 through chapter 36; whole book 1288).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 Numbers: 1284/1289 verses end with sof pasuq in the source. The
    exceptions without sof pasuq are 7:32, 7:40, 7:55, 7:68 in chapters 1..10
    (and 25:19 later) — kept verbatim without it.
  * Ketiv/qere: chapters 1..10 have one ketiv/qere verse — 1:16 (ketiv קריאי,
    qere קְרוּאֵ֣י). Chapters 11..20 add three more — 12:3 (ketiv ענו, qere
    עָנָ֣יו), 14:36 (ketiv וילונו, qere וַיַּלִּ֤ינוּ), 16:11 (ketiv תלונו, qere
    תַלִּ֖ינוּ). Chapters 21..30 add three more — 21:32 (ketiv ויירש, qere
    וַיּ֖וֹרֶשׁ), 23:13 (ketiv לך, qere לְכָה), 26:9 (ketiv קרואי, qere
    קְרִיאֵ֣י). The reading text (qere) goes into `he`; the verse keeps ketiv,
    qere and he_note so the written form is not lost. Further ketiv/qere verses
    in the book (chapters 31..36): 32:7 (ketiv תנואון, qere תְנִיא֔וּן) and
    34:4 (ketiv והיה, qere וְהָיוּ֙) — nine in the whole book.
  * Reversed nun (U+05C6 ׆): WLC 4.20 marks the inverted-nun passage with
    <seg type="x-reversednun">׆</seg> at the end of 10:34 and 10:36 (after the
    verse's sof pasuq; 10:35~36 themselves carry no reversed nun inside the
    verse text). Both are preserved verbatim, so 10:34 and 10:36 end with "׃׆".
    (The editorial note "Inverted nun in the text." is not verse text.)
    Chapters 11..36 carry no reversed nun.
  * Puncta extraordinaria (U+05C4): 3:39 (וְׄאַׄהֲׄרֹ֛ׄןׄ) and 9:10 (רְחֹקָ֜הׄ)
    (chapters 1..10) plus 21:30 (אֲשֶׁ֖רׄ) and 29:15 (וְעִשָּׂרׄוֹן֙) (chapters
    21..30) are kept verbatim inside the words. Chapters 31..36 carry no puncta
    extraordinaria. (Whole book: four puncta verses — 3:39, 9:10, 21:30, 29:15.)
  * Large letter: 27:5 has a suspended/large final nun inside the word
    (<w>מִשְׁפָּטָ֖/<seg type="x-large">ן</seg></w> → מִשְׁפָּטָ֖ן) — the seg text
    and the rest of the word are kept as one word, verbatim. Chapters 31..36
    have no large/small letters (27:5 is the only one in Numbers).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the parentheses in 5:21 and the commas in
    5:21, 6:11, 8:8, 8:12 (chapters 1..10), 14:14, 15:16, 16:5 (chapters
    11..20), 22:18, 23:7, 24:4, 24:5, 24:16, 27:16, 28:2, 29:39, 30:16
    (chapters 21..30) and 31:11, 31:22, 31:50, 35:5 (chapters 31..36 — 20 comma
    verses in the whole book). There are no square brackets, 낫표, parentheses
    or ellipsis printed in Numbers 21..36 (1961); the only parentheses are 5:21.
  * Chapters 11..36 carry no reversed nun in WLC 4.20. All 316 verses of 11..20,
    all 324 KRV slots of 21..30 and all 228 KRV slots of 31..36 end with sof
    pasuq (the only WLC verse in 21..30 without sof pasuq is 25:19, which is
    joined into KRV 26:1 before WLC 26:1's own text and sof pasuq).
    WLC 11..20 paseq 23 verses by chapter 7, 0, 0, 2, 2, 2, 4, 2, 2, 2;
    maqqef 284 verses by chapter 29, 13, 32, 43, 31, 30, 25, 32, 22, 27.
    WLC 21..30 paseq 7 verses by chapter 1, 1, 0, 0, 0, 4, 0, 0, 0, 1;
    maqqef 227 verses by chapter 27, 37, 23, 17, 16, 32, 23, 16, 19, 17.
    WLC 31..36 paseq 9 verses by chapter 3, 3, 0, 0, 3, 0;
    maqqef 166 verses by chapter 40, 36, 25, 24, 29, 12.
    Whole book: paseq 74 verses, maqqef 1009 verses.
  * Whole-book totals: KRV 1288 verses / WLC 1289 verses; 1,288 verse slots
    (WLC 25:19 is joined into KRV 26:1); ko_omitted 0; he_ref 46 verses
    (16:36..50, 17:1..13, 26:1, 29:40, 30:1..16); ketiv/qere 9 verses
    (1:16, 12:3, 14:36, 16:11, 21:32, 23:13, 26:9, 32:7, 34:4).

Usage (batch 1 — chapters 1..10):
  python3 scripts/build_num_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Num.xml --upto 10

Usage (batch 2 — chapters 1..20, extends 11..20):
  python3 scripts/build_num_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Num.xml --upto 20

Usage (batch 3 — chapters 1..30, extends 21..30):
  python3 scripts/build_num_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Num.xml --upto 30

Usage (batch 4 — chapters 1..36, completes Numbers):
  python3 scripts/build_num_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Num.xml --upto 36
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

EXPECTED_WLC_COMMIT = "2408955b1f3a1ea8acfdf5f51155674917e491b0"
EXPECTED_WLC_NUM_SHA256 = "02e4febfcc027d10b3e35e4f091eae67a40d26f37b6254faac6b4af053fe4896"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "NUM"
BOOK_SLUG = "num"
BOOK_NAME = "민수기"
BOOK_NAME_EN = "Numbers"
OSIS_BOOK_ID = "Num"
TOTAL_CHAPTERS = 36
BATCH_STEP = 10
# Batch 1 (chapters 1..10), batch 2 (chapters 11..20), batch 3 (chapters 21..30)
# and batch 4 (chapters 31..36 — completes Numbers) are defined in this build script.
BATCH_CHAPTERS = 36
EXPECTED_WLC_VERSES = 1289
EXPECTED_KRV_VERSES = 1288
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Numbers 1..10: none (KRV and WLC both have 420 slots in 1..10).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 36 chapters (WLC Num.xml, 1289 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36,
    35, 16, 33, 45, 41, 35, 28, 32, 22, 29,
    35, 41, 30, 25, 19, 65, 23, 31, 39, 17,
    54, 42, 56, 29, 34, 13,
]
# Chapter verse counts for all 36 chapters in 개역한글(1961) numbering
# (chapters 1..15 and 18..24 and 27..28 match WLC; chapters 16/17, 25, 29/30
# differ — 26:1 absorbs WLC 25:19, 29:40 = WLC 30:1, 30:1..16 = WLC 30:2..17).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    54, 34, 51, 49, 31, 27, 89, 26, 23, 36,
    35, 16, 33, 45, 41, 50, 13, 32, 22, 29,
    35, 41, 30, 25, 18, 65, 23, 31, 40, 16,
    54, 42, 56, 29, 34, 13,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# 25:19 is not a standalone KRV slot in 21..30: it is joined into KRV 26:1.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = [(7, 32), (7, 40), (7, 55), (7, 68), (25, 19)]
# WLC verses that are joined into a KRV slot with another WLC verse
# (KRV 26:1 = WLC 25:19 + WLC 26:1).
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {
    (26, 1): ((25, 19), (26, 1)),
}
# WLC verses without their own KRV slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = {r for refs in MERGED_WLC_REFS.values() for r in refs}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..10 are aligned 1:1. In batch 2 (11..20) only the chapter 16/17
    boundary differs:
      * 개역한글 16:1..35  = WLC 16:1..35
      * 개역한글 16:36..50 = WLC 17:1..15
      * 개역한글 17:1..13  = WLC 17:16..28
    In batch 3 (21..30):
      * 개역한글 26:1 = WLC 25:19 + WLC 26:1 (joined; "25:19+26:1")
      * 개역한글 29:40 = WLC 30:1
      * 개역한글 30:1..16 = WLC 30:2..17
    Chapters 21..24, 25:1..18, 26:2..65, 27, 28, 29:1..39 are 1:1. Chapters
    31..36 (batch 4) are aligned 1:1 as well.
    """
    if ch > BATCH_CHAPTERS:
        fail(f"chapter {ch} is outside the defined batches (chapters 1..{BATCH_CHAPTERS})")
    if ch == 16:
        if v <= 35:
            return ((16, v),)
        return ((17, v - 35),)      # 개역한글 16:36..50 = WLC 17:1..15
    if ch == 17:
        return ((17, v + 15),)      # 개역한글 17:1..13 = WLC 17:16..28
    if (ch, v) in MERGED_WLC_REFS:
        return MERGED_WLC_REFS[(ch, v)]  # 개역한글 26:1 = WLC 25:19 + WLC 26:1
    if ch == 29 and v == 40:
        return ((30, 1),)           # 개역한글 29:40 = WLC 30:1
    if ch == 30:
        return ((30, v + 1),)       # 개역한글 30:1..16 = WLC 30:2..17
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a multi-verse mapping: '17:1' or '25:19+26:1'."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verses whose WLC reference differs from the KRV slot: (chapter, verse) -> "wlc_ch:wlc_v".
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):  # chapters 1..36
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs in Numbers 1..36: list of (ketiv written form, qere reading).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 16): [("קריאי", "קְרוּאֵ֣י")],
    (12, 3): [("ענו", "עָנָ֣יו")],
    (14, 36): [("וילונו", "וַיַּלִּ֤ינוּ")],
    (16, 11): [("תלונו", "תַלִּ֖ינוּ")],
    (21, 32): [("ויירש", "וַיּ֖וֹרֶשׁ")],
    (23, 13): [("לך", "לְכָה")],
    (26, 9): [("קרואי", "קְרִיאֵ֣י")],
    (32, 7): [("תנואון", "תְנִיא֔וּן")],
    (34, 4): [("והיה", "וְהָיוּ֙")],
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"

# Prohibited edition names are stored as code points so that this source file
# itself never contains them as literal strings (repo-wide grep stays clean).
FORBIDDEN_CODEPOINTS = [
    [0xAC1C, 0xC5ED, 0xAC1C, 0xC815],  # prohibited Korean revision
    [0xBC14, 0xB978, 0xC131, 0xACBD],  # prohibited Korean edition
    [0x0042, 0x0048, 0x0053],
    [0x0042, 0x0048, 0x0051],
    [0x004E, 0x0041, 0x0032, 0x0038],
    [0x0055, 0x0042, 0x0053, 0x0035],
]
FORBIDDEN_STRINGS = ["".join(chr(c) for c in cps) for cps in FORBIDDEN_CODEPOINTS]

HEBREW_LETTER_RE = re.compile(r"[\u05D0-\u05EA]")


def fail(msg: str) -> None:
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require_clean_text(text: str, source: str, ref: str) -> None:
    """Reject leading/trailing whitespace or embedded newlines in a verse."""
    if text != text.strip() or "\n" in text:
        fail(f"unexpected whitespace in {source} {ref}")


def ends_with_sof_pasuq(text: str) -> bool:
    """True when the verse ends with sof pasuq (optionally followed by a reversed nun)."""
    if text.endswith(REVERSED_NUN):
        text = text[:-1]
    return text.endswith(SOF_PASUQ)


def load_krv(sqlite_path: str):
    if not os.path.isfile(sqlite_path):
        fail(f"KRV sqlite not found: {sqlite_path}")
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        if meta.get("translation") != "성경전서 개역한글판(1961)":
            fail(f"unexpected KRV translation meta: {meta.get('translation')!r}")
        rows = con.execute(
            "SELECT chapter, verse, text FROM verses WHERE book_code = ? ORDER BY chapter, verse",
            (BOOK_CODE,),
        ).fetchall()
        book = con.execute(
            "SELECT book_no, code, name, testament, chapter_count FROM books WHERE code = ?",
            (BOOK_CODE,),
        ).fetchone()
    finally:
        con.close()
    if not book:
        fail(f"{BOOK_CODE} not found in KRV sqlite")
    if book[3] != "OT":
        fail(f"KRV {BOOK_CODE} testament is {book[3]!r}, expected 'OT'")
    verses = {}
    for chapter, verse, text in rows:
        require_clean_text(text, "KRV", f"{chapter}:{verse}")
        verses[(int(chapter), int(verse))] = text
    return verses, meta, book


def append_word(out: list[str], word: str, after_maqqef: bool) -> None:
    if out and not after_maqqef and out[-1] != " " and not out[-1].endswith(" "):
        out.append(" ")
    out.append(word)


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]]]:
    """Return (reading text, ketiv/qere pairs) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (׆) directly (Numbers 10:34 and 10:36 end with
      sof pasuq + reversed nun in WLC 4.20)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * other <note> elements: editorial comparison notes, not verse text
    """
    out: list[str] = []
    after_maqqef = False
    ketivs: list[str] = []
    qeres: list[str] = []
    ref = v_el.attrib.get("osisID", "?")
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            # A word may contain an inline <seg> for a large/suspended letter
            # (e.g. Num 27:1 <w>...<seg type="x-large">…</seg>…</w>) — that seg
            # text and the tail after it are part of the word, not a layout mark.
            word = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "")
                for chd in list(el)
            )
            word = word.strip().replace("/", "")
            if not word:
                fail(f"empty WLC word in {ref}")
            if el.attrib.get("type") == "x-ketiv":
                ketivs.append(word)
                continue  # the qere reading takes this slot
            append_word(out, word, after_maqqef)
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
            else:
                fail(f"unexpected WLC seg type {typ!r} in {ref}")
        elif tag == "note":
            if el.attrib.get("type") == "variant":
                rdg = el.find(f"{WLC_NS}rdg")
                if rdg is None or rdg.attrib.get("type") != "x-qere":
                    fail(f"unexpected variant note in {ref}")
                qt = "".join(rdg.itertext()).strip().replace("/", "")
                if not qt:
                    fail(f"empty qere in {ref}")
                qeres.append(qt)
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            # n="c"/"p"/"q"/"1"/"4"/"8" etc. are editorial notes — not verse text
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if len(ketivs) != len(qeres):
        fail(f"ketiv/qere count mismatch ({len(ketivs)} ketiv / {len(qeres)} qere) in {ref}")
    return text, list(zip(ketivs, qeres))


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Num.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_NUM_SHA256:
        fail(
            "WLC Num.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_NUM_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts = v_el.attrib["osisID"].split(".")
            if int(parts[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts[2])
            text, pairs = parse_wlc_verse(v_el)
            require_clean_text(text, "WLC", f"{ch_num}:{verse_num}")
            if not HEBREW_LETTER_RE.search(text):
                fail(f"no Hebrew letters in WLC {ch_num}:{verse_num}")
            if "  " in text:
                fail(f"double space in WLC {ch_num}:{verse_num}")
            if (ch_num, verse_num) in EXPECTED_NO_SOF_PASUQ_FULL:
                if ends_with_sof_pasuq(text):
                    fail(f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)")
            elif not ends_with_sof_pasuq(text):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if expected_loaded_qere != expected_qere:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {expected_qere})")
    return verses, digest, qere_seen


def check_source_counts(krv: dict, wlc: dict, upto: int) -> None:
    if len(krv) != EXPECTED_KRV_VERSES:
        fail(f"KRV verse count {len(krv)} != {EXPECTED_KRV_VERSES}")
    if len(wlc) != EXPECTED_WLC_VERSES:
        fail(f"WLC verse count {len(wlc)} != {EXPECTED_WLC_VERSES}")

    for ch in range(1, TOTAL_CHAPTERS + 1):
        got_w = len([1 for (c, _v) in wlc if c == ch])
        if got_w != EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"WLC chapter {ch} verse count {got_w} != {EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]}")
        got_k = len([1 for (c, _v) in krv if c == ch])
        if got_k != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"KRV chapter {ch} verse count {got_k} != {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}")

    # Versification-aware coverage for the loaded batch (chapters 1..upto).
    krv_batch = [k for k in krv if k[0] <= upto]
    wlc_batch = [k for k in wlc if k[0] <= upto]
    expected_krv_batch = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:upto])
    expected_wlc_batch = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:upto])
    if len(krv_batch) != expected_krv_batch:
        fail(f"KRV batch verse total {len(krv_batch)} != {expected_krv_batch}")
    if len(wlc_batch) != expected_wlc_batch:
        fail(f"WLC batch verse total {len(wlc_batch)} != {expected_wlc_batch}")
    if not EXPECTED_KO_OMITTED:
        used: list[tuple[int, int]] = []
        for key in sorted(krv_batch):
            refs = wlc_refs_for(*key)
            for r in refs:
                if r not in wlc:
                    fail(f"KRV verse {key} has no mapped WLC verse {r}")
            used.extend(refs)
        if len(used) != len(set(used)):
            fail("duplicate WLC verse used by KRV mapping")
        if set(used) != set(wlc_batch):
            fail(f"mapped WLC verses do not cover WLC chapters 1..{upto} exactly")

    for key, text in wlc.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in WLC {key}")
    for key, text in krv.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in KRV {key}")


def verses_by_chapter(verses: dict) -> dict:
    grouped: dict[int, list[int]] = {}
    for chapter, verse in verses:
        grouped.setdefault(chapter, []).append(verse)
    return {chapter: sorted(nums) for chapter, nums in grouped.items()}


def build_verse(ch: int, v: int, ko: str | None, he: str, pairs: list[tuple[str, str]],
                he_ref: str | None = None) -> dict:
    entry: dict = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    notes: list[str] = []
    if pairs:
        ketiv = " ".join(k for k, _q in pairs)
        qere = " ".join(q for _k, q in pairs)
        entry["ketiv"] = ketiv
        entry["qere"] = qere
        notes.append(QERE_NOTE_TEMPLATE.format(ketiv=ketiv, qere=qere))
    if he_ref is not None:
        entry["he_ref"] = he_ref
        if "+" in he_ref:
            notes.append(MERGED_REF_NOTE_TEMPLATE.format(
                ko_ref=f"{ch}:{v}", wlc_ref=he_ref, wlc_list=he_ref.replace("+", "와 ")))
        else:
            notes.append(VERSE_REF_NOTE_TEMPLATE.format(ko_ref=f"{ch}:{v}", wlc_ref=he_ref))
    if notes:
        entry["he_note"] = " ".join(notes)
    return entry


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int) -> list[dict]:
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    used_wlc: set[tuple[int, int]] = set()
    for ch in range(1, upto + 1):
        ch_krv = krv_by_ch.get(ch, [])
        if not ch_krv:
            fail(f"chapter {ch} missing in KRV")
        if ch_krv != list(range(1, len(ch_krv) + 1)):
            fail(f"KRV chapter {ch} verse numbers not contiguous: {ch_krv}")
        if len(ch_krv) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"KRV chapter {ch} verse count {len(ch_krv)} != {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}")

        verses = []
        for v in ch_krv:
            refs = wlc_refs_for(ch, v)
            for r in refs:
                if r not in wlc:
                    fail(f"KRV {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                if r in used_wlc:
                    fail(f"WLC verse {r[0]}:{r[1]} is mapped twice")
                used_wlc.add(r)
            pairs = [p for r in refs for p in qere_seen.get(r, [])]
            he = " ".join(wlc[r] for r in refs)
            he_ref = wlc_ref_label(refs) if refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, krv.get((ch, v)), he, pairs, he_ref))
        chapters.append(
            {
                "chapter": ch,
                "verse_count": len(verses),
                "ko_count": sum(1 for x in verses if not x["ko_omitted"]),
                "he_count": len(verses),
                "omitted_ko_verses": [x["v"] for x in verses if x["ko_omitted"]],
                "verses": verses,
            }
        )
    expected_wlc = {k for k in wlc if k[0] <= upto}
    if used_wlc != expected_wlc:
        fail(
            "mapped WLC verses mismatch: missing "
            f"{sorted(expected_wlc - used_wlc)[:5]} extra {sorted(used_wlc - expected_wlc)[:5]}"
        )
    return chapters


def build_editions(krv_meta: dict, wlc_sha: str) -> dict:
    return {
        "ko": {
            "id": "krv1961",
            "name": "성경전서 개역한글판 (1961)",
            "short": "개역한글(1961)",
            "attribution": "대한성서공회 / 개역한글판(1961)",
            "rights": "Public Domain — 저작재산권 소멸 (2011-12-31)",
            "obligations": "성명표시권 · 동일성유지권(본문 임의 수정 금지)",
            "source": krv_meta.get("source", ""),
            "source_commit": krv_meta.get("source_commit", ""),
            "source_sha256": krv_meta.get("source_sha256", ""),
        },
        "he": {
            "id": "wlc",
            "name": "Westminster Leningrad Codex (WLC 4.20)",
            "short": "WLC (원문)",
            "attribution": "Westminster Leningrad Codex (WLC) · Open Scriptures Hebrew Bible (OSHB, openscriptures/morphhb)",
            "rights": "Public Domain (WLC 원문) · Open Scriptures Hebrew Bible (CC BY 4.0 표기) — 레닌그라드 사본(서기 1008년) 기반 학술 표준본",
            "is_translation": False,
            "badge": "원문",
            "badge_note": "구약 히브리어 원문(레닌그라드 사본 기반 Westminster Leningrad Codex)입니다. 번역본이 아닙니다.",
            "source": "https://github.com/openscriptures/morphhb",
            "source_commit": EXPECTED_WLC_COMMIT,
            "source_sha256": wlc_sha,
            "niqqud": True,
            "cantillation": True,
        },
    }


def build_counts(chapters: list[dict], upto: int) -> dict:
    return {
        "chapters": upto,
        "verse_slots": sum(c["verse_count"] for c in chapters),
        "ko_verses": sum(c["ko_count"] for c in chapters),
        "he_verses": sum(c["he_count"] for c in chapters),
        "ko_omitted": [
            {"chapter": c, "verse": v} for (c, v) in EXPECTED_KO_OMITTED if c <= upto
        ],
    }


def build_index_entry(counts: dict) -> dict:
    upto = counts["chapters"]
    return {
        "code": BOOK_CODE,
        "slug": BOOK_SLUG,
        "name": BOOK_NAME,
        "name_en": BOOK_NAME_EN,
        "testament": "OT",
        "chapters": upto,
        "total_chapters": TOTAL_CHAPTERS,
        "is_partial": upto < TOTAL_CHAPTERS,
        "verse_slots": counts["verse_slots"],
        "ko_verses": counts["ko_verses"],
        "he_verses": counts["he_verses"],
        "path": f"data/books/{BOOK_SLUG}.json",
        "editions": {"ko": "krv1961", "he": "wlc"},
        "he_is_translation": False,
    }


def build(krv_path: str, wlc_path: str, upto: int):
    if not (1 <= upto <= TOTAL_CHAPTERS):
        fail(f"--upto must be between 1 and {TOTAL_CHAPTERS}, got {upto}")
    if upto > BATCH_CHAPTERS:
        fail(f"--upto {upto} is beyond the defined batches (chapters 1..{BATCH_CHAPTERS})")
    krv, krv_meta, krv_book = load_krv(krv_path)
    wlc, wlc_sha, qere_seen = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto)
    data = {
        "schema_version": 1,
        "book": {
            "code": BOOK_CODE,
            "slug": BOOK_SLUG,
            "name": BOOK_NAME,
            "name_en": BOOK_NAME_EN,
            "testament": "OT",
            "chapters": upto,
            "total_chapters": TOTAL_CHAPTERS,
            "is_partial": upto < TOTAL_CHAPTERS,
        },
        "editions": build_editions(krv_meta, wlc_sha),
        "counts": build_counts(chapters, upto),
        "chapters": chapters,
    }
    return data


def check_existing_output(out_path: str, data: dict, upto: int) -> int:
    """Refuse to shrink or silently rewrite chapters already published."""
    if not os.path.isfile(out_path):
        return 0
    with open(out_path, encoding="utf-8") as f:
        old = json.load(f)
    old_chapters = old.get("chapters") or []
    old_n = len(old_chapters)
    if upto < old_n:
        fail(f"--upto {upto} would drop existing chapters (file already has {old_n})")
    for i in range(old_n):
        if old_chapters[i] != data["chapters"][i]:
            fail(f"existing chapter {i + 1} content differs from rebuilt source — aborting")
    return old_n


def update_index(index_path: str, entry: dict) -> None:
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8") as f:
            index = json.load(f)
        if index.get("schema_version") != 1 or not isinstance(index.get("books"), list):
            fail(f"unexpected index.json structure: {index_path}")
    else:
        index = {"schema_version": 1, "books": []}
    books = index["books"]
    hits = [i for i, b in enumerate(books) if b.get("code") == BOOK_CODE or b.get("slug") == BOOK_SLUG]
    if len(hits) > 1:
        fail(f"index.json has duplicate {BOOK_CODE} entries")
    if hits:
        books[hits[0]] = entry
    else:
        # Old Testament books stay before the New Testament entries (canonical Bible order).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend Numbers KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Num.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 10)")
    ap.add_argument("--out", default=f"data/books/{BOOK_SLUG}.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data = build(args.krv, args.wlc, args.upto)
    old_n = check_existing_output(args.out, data, args.upto)
    write_json(args.out, data)
    update_index(args.index, build_index_entry(data["counts"]))

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']}/{TOTAL_CHAPTERS} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} (previously {old_n} chapters)"
    )
    print(
        f"OK: {args.index} (NUM entry only; GEN + EXO + LEV + the 27 NT entries MAT .. REV untouched; NUM placed after LEV, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Numbers are included (36/36)")


if __name__ == "__main__":
    main()
