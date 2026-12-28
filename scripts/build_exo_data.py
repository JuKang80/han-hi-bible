#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/exo.json (출애굽기) chapter by chapter.

Sources (second Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Exod.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Exodus is a 40-chapter Old Testament book and is added in 10-chapter batches.
    `--upto N` writes chapters 1..N into data/books/exo.json and sets
    book.chapters = N, book.total_chapters = 40 and book.is_partial = (N < 40).
    The default is `--upto 10` (first batch — chapters 1..10); `--upto 20` adds the
    second batch (chapters 11..20); `--upto 30` adds the third batch (chapters 21..30);
    `--upto 40` adds the fourth and final batch (chapters 31..40) — Exodus complete
    (is_partial = false).
  * Earlier chapters already in data/books/exo.json are rebuilt from the same
    pinned sources and must match byte-for-byte in JSON content; a mismatch
    aborts the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the EXO entry only; the GEN entry and the 27
    NT entries (MAT .. REV) are kept exactly as they are. EXO is placed after GEN
    and before the New Testament entries so the book list stays in canonical
    Bible order. data/books/mat.json .. rev.json and gen.json are never read
    or written here.

Verse alignment
  * Exodus 1..10: 개역한글(1961) and WLC 4.20 have 274 verse slots in total
    (KRV 22, 25, 22, 31, 23, 30, 25, 32, 35, 29 / WLC 22, 25, 22, 31, 23, 30,
    29, 28, 35, 29).
  * Exodus 11..20: both sources have 271 verse slots (KRV/WLC 10, 51, 22, 31,
    27, 36, 16, 27, 25, 26) and are aligned 1:1 by chapter:verse number.
  * Exodus 21..30: both sources have 343 verse slots (KRV 21..30 = 36, 31, 33,
    18, 40, 37, 21, 43, 46, 38; WLC 21..30 = 37, 30, 33, 18, 40, 37, 21, 43,
    46, 38). Cumulative through chapter 30: 888 verse slots (KRV 888 / WLC 888).
  * Exodus 31..40: both sources have 325 verse slots (KRV 31..40 = 18, 35, 23,
    35, 35, 38, 29, 31, 43, 38; WLC 31..40 identical) and are aligned 1:1 by
    chapter:verse number. Cumulative through chapter 40: 1,213 verse slots
    (KRV 1,213 / WLC 1,213) — Exodus complete.
  * Chapters 1..6, 9..21, 23..40 are aligned 1:1 by chapter:verse number.
  * Chapters 7..8 differ in verse boundaries between 개역한글(1961) and WLC:
      KRV 7:1..25  = WLC 7:1..25
      KRV 8:1..4   = WLC 7:26..29   (개역한글 8:1~4 = 히브리어 7:26~29)
      KRV 8:5..32  = WLC 8:1..28
    KRV chapter 7 has 25 verses (WLC 29) and KRV chapter 8 has 32 verses
    (WLC 28). The data follows the KRV 1961 chapter:verse numbering (본문 기준);
    every verse whose WLC reference differs gets `he_ref` (e.g. "7:26") and a
    Korean note in `he_note` (32 verses: 8:1..32). This is the well-known
    Exodus 7:26~29 / 8:1~4 numbering difference.
  * Chapters 21..22 differ in verse boundaries between 개역한글(1961) and WLC:
      KRV 21:1..36  = WLC 21:1..36
      KRV 22:1      = WLC 21:37       (개역한글 22:1 = 히브리어 21:37)
      KRV 22:2..31  = WLC 22:1..30
    KRV chapter 21 has 36 verses (WLC 37) and KRV chapter 22 has 31 verses
    (WLC 30). The data follows the KRV 1961 chapter:verse numbering (본문 기준);
    every verse whose WLC reference differs gets `he_ref` (e.g. "21:37") and a
    Korean note in `he_note` (31 verses: 22:1..31).
  * The pinned 개역한글(1961) sqlite source has a row for every one of the 888
    KRV verse numbers in chapters 1..30, so there is no omitted verse here
    (ko_omitted 0 through chapter 30).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 Exod 2:5 has no closing sof pasuq in the source (as in UXLC 2.6
    and the scrollmapper WLC mirror: "וַתִּקָּחֶֽהָ" without ׃). The text is
    kept verbatim without adding a sof pasuq.
  * WLC 4.20 Exod 14:25 and 14:29 also have no closing sof pasuq in the source
    (as in UXLC 2.6 and the scrollmapper WLC mirror). The texts are kept
    verbatim without adding a sof pasuq.
  * Ketiv/qere: chapters 1..20 have three ketiv/qere verses — 4:2 (ketiv מזה,
    qere מַה־זֶּ֣ה), 16:2 (ketiv וילינו, qere וַיִּלּ֜וֹנוּ) and 16:7 (ketiv תלונו,
    qere תַלִּ֖ינוּ). Chapters 21..30 add five WLC ketiv/qere verses — 21:8
    (ketiv לא, qere ל֥וֹ), WLC 22:4 = KRV 22:5 (ketiv בעירה, qere בְּעִיר֔וֹ),
    WLC 22:26 = KRV 22:27 (ketiv כסותה, qere כְסוּתוֹ֙), 27:11 (ketiv ועמדו,
    qere וְעַמּוּדָ֣יו) and 28:28 (ketiv מטבעתו, qere מִֽטַּבְּעֹתָ֞יו).
    The reading text (qere) goes into `he`; the verse keeps
    ketiv, qere and he_note so the written form is not lost.
  * Chapters 31..40 add four more WLC ketiv/qere verses — 32:19, 37:8, 39:4
    and 39:33 — handled the same way (qere in `he`, ketiv/qere/he_note kept).
  * WLC 4.20 Exod 21..30 all end with sof pasuq in the source; in 31..40 only
    34:6 has no sof pasuq in the source (the verse closes with a paseq after
    the last word; kept verbatim). Full-book exception list: 2:5, 14:25, 14:29,
    34:6.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 1:10, 3:6, 3:8, 3:15, 3:17,
    4:5, 7:4, 8:13 (chapters 1..10), 11:2, 13:22, 14:9, 14:23, 15:9, 17:12,
    20:2 (chapters 11..20) and 21:23, 21:24, 21:25, 23:31, 25:10, 25:17, 25:19,
    25:23, 26:2, 26:8, 26:13, 26:16, 26:21, 27:1, 28:10, 28:34, 30:2
    (chapters 21..30) and 32:27, 35:21, 36:9, 36:15, 36:21, 37:1, 37:6, 37:8,
    37:10, 38:15, 39:9 (chapters 31..40). The 낫표 「여호와께 성결」 in 28:36
    and 39:30 is kept verbatim. There are no parentheses, square brackets or
    ellipsis printed in Exodus 1..40 (1961).

Usage (batch 1 — chapters 1..10):
  python3 scripts/build_exo_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Exod.xml --upto 10

Usage (extend — rebuild chapters 1..N):
  python3 scripts/build_exo_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Exod.xml --upto N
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
EXPECTED_WLC_EXOD_SHA256 = "04868367cdacb6ccdc61488e923e20f918172042e6437842a0621f63ac5b847f"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "EXO"
BOOK_SLUG = "exo"
BOOK_NAME = "출애굽기"
BOOK_NAME_EN = "Exodus"
OSIS_BOOK_ID = "Exod"
TOTAL_CHAPTERS = 40
BATCH_STEP = 10
# Chapters 1..10 are covered by the first batch (build default = chapters 1..10).
# The next batches (11~20, 21~30, 31~40) are added later with --upto 20/30/40.
BATCH_CHAPTERS = 10
EXPECTED_WLC_VERSES = 1213
EXPECTED_KRV_VERSES = 1213
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Exodus 1..10: none (KRV and WLC both have 274 verse slots through chapter 10).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 40 chapters (WLC Exod.xml, 1,213 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    22, 25, 22, 31, 23, 30, 29, 28, 35, 29,
    10, 51, 22, 31, 27, 36, 16, 27, 25, 26,
    37, 30, 33, 18, 40, 37, 21, 43, 46, 38,
    18, 35, 23, 35, 35, 38, 29, 31, 43, 38,
]
# Chapter verse counts for all 40 chapters in 개역한글(1961) numbering
# (chapters 7/8 and 21/22 differ: KRV 7 has 25, KRV 8 has 32; KRV 21 has 36,
# KRV 22 has 31).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    22, 25, 22, 31, 23, 30, 25, 32, 35, 29,
    10, 51, 22, 31, 27, 36, 16, 27, 25, 26,
    36, 31, 33, 18, 40, 37, 21, 43, 46, 38,
    18, 35, 23, 35, 35, 38, 29, 31, 43, 38,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = [(2, 5), (14, 25), (14, 29), (34, 6)]


def wlc_ref_for(ch: int, v: int) -> tuple[int, int]:
    """Map a KRV 1961 chapter:verse slot to the WLC 4.20 verse carrying it."""
    if ch == 8:
        if v <= 4:
            return (7, v + 25)   # 개역한글 8:1..4 = WLC 7:26..29
        return (8, v - 4)        # 개역한글 8:5..32 = WLC 8:1..28
    if ch == 22:
        if v == 1:
            return (21, 37)      # 개역한글 22:1 = WLC 21:37
        return (22, v - 1)       # 개역한글 22:2..31 = WLC 22:1..30
    return (ch, v)


# Verses whose WLC reference differs from the KRV slot: (chapter, verse) -> "wlc_ch:wlc_v".
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, TOTAL_CHAPTERS + 1):  # all 40 chapters (31..40 aligned 1:1)
    for _v in range(1, EXPECTED_KRV_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _wc, _wv = wlc_ref_for(_ch, _v)
        if (_wc, _wv) != (_ch, _v):
            EXPECTED_HE_REF[(_ch, _v)] = f"{_wc}:{_wv}"

# Ketiv/qere pairs in Exodus 1..40: list of (ketiv written form, qere reading).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (4, 2): [("מזה", "מַה־זֶּ֣ה")],
    (16, 2): [("וילינו", "וַיִּלּ֜וֹנוּ")],
    (16, 7): [("תלונו", "תַלִּ֖ינוּ")],
    (21, 8): [("לא", "ל֥וֹ")],
    (22, 4): [("בעירה", "בְּעִיר֔וֹ")],
    (22, 26): [("כסותה", "כְסוּתוֹ֙")],
    (27, 11): [("ועמדו", "וְעַמּוּדָ֣יו")],
    (28, 28): [("מטבעתו", "מִֽטַּבְּעֹתָ֞יו")],
    (32, 19): [('מידו', 'מִיָּדָיו֙')],
    (37, 8): [('קצוותו', 'קְצוֹתָֽיו')],
    (39, 4): [('קצוותו', 'קְצוֹתָ֖יו')],
    (39, 33): [('בריחו', 'בְּרִיחָ֖יו')],
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"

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
            word = (el.text or "").strip().replace("/", "")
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
            # n="c"/"p"/"q"/"1" etc. are editorial notes — not verse text
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if len(ketivs) != len(qeres):
        fail(f"ketiv/qere count mismatch ({len(ketivs)} ketiv / {len(qeres)} qere) in {ref}")
    return text, list(zip(ketivs, qeres))


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Exod.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_EXOD_SHA256:
        fail(
            "WLC Exod.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_EXOD_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
                if text.endswith(SOF_PASUQ):
                    fail(f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)")
            elif not text.endswith(SOF_PASUQ):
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
    if len(krv_batch) != len(wlc_batch):
        fail(f"KRV/WLC batch verse totals differ: KRV {len(krv_batch)} vs WLC {len(wlc_batch)}")
    if not EXPECTED_KO_OMITTED:
        for key in sorted(krv_batch):
            if wlc_ref_for(*key) not in wlc:
                fail(f"KRV verse {key} has no mapped WLC verse {wlc_ref_for(*key)}")
        used = [wlc_ref_for(*key) for key in krv_batch]
        if len(used) != len(set(used)):
            fail("duplicate WLC verse used by KRV mapping")
        if upto >= 8 and set(used) != set(wlc_batch):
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
            wc, wv = wlc_ref_for(ch, v)
            if (wc, wv) not in wlc:
                fail(f"KRV {ch}:{v} maps to missing WLC verse {wc}:{wv}")
            if (wc, wv) in used_wlc:
                fail(f"WLC verse {wc}:{wv} is mapped twice")
            used_wlc.add((wc, wv))
            pairs = qere_seen.get((wc, wv), [])
            he_ref = f"{wc}:{wv}" if (wc, wv) != (ch, v) else None
            verses.append(build_verse(ch, v, krv.get((ch, v)), wlc[(wc, wv)], pairs, he_ref))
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
    if upto >= 8:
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
    ap = argparse.ArgumentParser(description="Build/extend Exodus KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Exod.xml")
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
        f"OK: {args.index} (EXO entry only; GEN + the 27 NT entries MAT .. REV untouched; EXO placed after GEN, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with --upto {min(args.upto + BATCH_STEP, TOTAL_CHAPTERS)}")
    else:
        print("DONE: all chapters of Exodus are included (40/40)")


if __name__ == "__main__":
    main()
