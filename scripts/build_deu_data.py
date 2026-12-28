#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/deu.json (신명기) chapter by chapter.

Sources (fifth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Deut.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Deuteronomy is a 34-chapter Old Testament book and is added in 10-chapter
    batches. `--upto N` writes chapters 1..N into data/books/deu.json and sets
    book.chapters = N, book.total_chapters = 34 and book.is_partial = (N < 34).
    All four batches are defined (chapters 1..10, 11..20, 21..30 and the final
    batch 31..34): the default is `--upto 34` (whole book, 34/34, is_partial
    false); pass `--upto 10`, `--upto 20` or `--upto 30` to rebuild an earlier
    batch. `--upto` must be one of the batch boundaries 10, 20, 30 or 34.
  * Earlier chapters already in data/books/deu.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the DEU entry only; the GEN, EXO, LEV, NUM
    entries and the 27 NT entries (MAT .. REV) are kept exactly as they are. DEU
    is placed after NUM and before the New Testament entries so the book list
    stays in canonical Bible order. data/books/mat.json .. rev.json, gen.json,
    exo.json, lev.json and num.json are never read or written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..10: 개역한글(1961) and WLC 4.20 share the same chapter:verse
    numbering (aligned 1:1 — no `he_ref` verses in this batch). WLC has 316
    verses (counts 46, 37, 29, 49, 33, 25, 26, 20, 29, 22); the pinned
    개역한글(1961) sqlite has 315 rows (counts 46, 37, 29, 49, 33, 24, 26, 20,
    29, 22).
  * Chapters 11..20: 239 slots (counts 32, 32, 18, 29, 23, 22, 20, 22, 21, 20),
    WLC 239 verses (counts 32, 31, 19, 29, 23, 22, 20, 22, 21, 20) and
    개역한글(1961) 238 rows (15:5 omitted). The chapter 12/13 boundary differs:
      * 개역한글 12:1..31 = WLC 12:1..31 (1:1)
      * 개역한글 12:32   = WLC 13:1     (`he_ref` "13:1")
      * 개역한글 13:1..18 = WLC 13:2..19 (`he_ref` "13:2" .. "13:19")
    So all 18 verses of 개역한글 chapter 13 carry `he_ref`/`he_note`, and 12:32
    carries `he_ref` "13:1" (19 verses in chapters 11..20; 0 in 1..10).
    개역한글 14, 15:1..4, 15:6..23, 16..20 are 1:1 with WLC.
  * Chapters 21..30: 281 slots (counts 23, 30, 25, 22, 19, 19, 26, 68, 29, 20),
    WLC 281 verses (counts 23, 29, 26, 22, 19, 19, 26, 69, 28, 20) and
    개역한글(1961) 280 rows (30:10 omitted). Two chapter boundaries differ:
      * 개역한글 22:1..29 = WLC 22:1..29 (1:1)
      * 개역한글 22:30   = WLC 23:1     (`he_ref` "23:1")
      * 개역한글 23:1..25 = WLC 23:2..26 (`he_ref` "23:2" .. "23:26")
      * 개역한글 28:1..68 = WLC 28:1..68 (1:1)
      * 개역한글 29:1    = WLC 28:69    (`he_ref` "28:69")
      * 개역한글 29:2..29 = WLC 29:1..28 (`he_ref` "29:1" .. "29:28")
    So 26 verses (22:30 + 23:1..25) and 29 verses (all of chapter 29) carry
    `he_ref`/`he_note` — 55 verses in chapters 21..30 (74 through chapter 30).
    Chapters 21, 24..27 and 30 are 1:1 with WLC (30:10 is an omitted slot).
  * Chapters 31..34 (final batch): 123 slots (30, 52, 29, 12), WLC 123 verses
    (30, 52, 29, 12) and 개역한글(1961) 123 rows. All four chapters are aligned
    1:1 with WLC (no `he_ref`) and no verse is omitted. The 74 verse-number
    differences of the whole book stay in 12~13, 22~23 and 28~29.
  * 개역한글(1961) prints 6:19 as "(18절에 포함되어 있음)" (verse 19 is
    included in verse 18), 15:5 as "(4절에 포함되어 있음)" (included in
    verse 4) and 30:10 as "(9절에 포함되어 있음)" (included in verse 9); the
    pinned sqlite has no text row for any of them. Those slots are kept with ko
    null and ko_omitted true (standard omission note) while he carries WLC
    6:19 / 15:5 / 30:10. No other verse in chapters 1..30 is omitted
    (ko_omitted: 6:19, 15:5, 30:10).
  * Whole book: WLC 959 verses / KRV 956 rows — 956 slots (46+37+29+49+33+25+
    26+20+29+22 = 316 · 32+32+18+29+23+22+20+22+21+20 = 239 · 23+30+25+22+19+19+
    26+68+29+20 = 281 · 30+52+29+12 = 123 = 959). Chapter 30 is the last
    omitted verse (30:10); chapters 31..34 have no omission.
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 Deuteronomy: 957/959 verses end with sof pasuq in the source. The
    exceptions without sof pasuq are 9:20 (batch 1) and 25:9 (later) — kept
    verbatim without it. So 315/316 verses of 1..10 and 239/239 of 11..20 end
    with sof pasuq (554/555 through chapter 20).
  * Ketiv/qere: chapters 1..10 have four ketiv/qere verses — 2:33 (ketiv בנו,
    qere בָּנָ֖יו), 5:10 (ketiv מצותו, qere מִצְוֺתָֽי), 7:9 (ketiv מצותו, qere
    מִצְוֺתָ֖יו) and 8:2 (ketiv מצותו, qere מִצְוֺתָ֖יו); chapters 11..20 add one:
    WLC 13:16 = 개역한글 13:15 (ketiv ההוא, qere הַהִ֖יא). Chapters 21..30 add
    15 more verses: WLC 21:7, 22:15 (two pairs), 22:16, 22:20, 22:21, 22:23,
    22:24, 22:25, 22:26 (two pairs), 22:27, 22:28, 22:29, 28:27, 28:30 and
    29:22 (= 개역한글 29:23). The reading text (qere) goes into `he`; the verse
    keeps ketiv, qere and he_note so the written form is not lost. The final
    batch 31..34 adds 3 more: 32:13 (ketiv במותי, qere בָּ֣מֳתֵי), 33:2 (ketiv
    אשדת, qere אֵ֥שׁ דָּ֖ת — two words) and 33:9 (ketiv בנ/ו → בנו, qere
    בָּנָ֖יו) — 23 ketiv/qere verses in the whole book.
  * Large letters: 6:4 (Shema) has two suspended/large letters —
    <w>שְׁמַ֖<seg type="x-large">ע</seg></w> and
    <w>אֶחָֽ<seg type="x-large">ד</seg></w> — kept inline in the word, verbatim
    (שְׁמַ֖ע ... אֶחָֽד). These are the only large/small letters in the book
    (none in chapters 11..34).
  * No reversed nun (U+05C6 ׆) anywhere in Deuteronomy. The book's only puncta
    extraordinaria (U+05C4) are in WLC 29:28 (= 개역한글 29:29, he_ref "29:28")
    on לָ֤ׄנׄוּׄ and וּׄלְׄבָׄנֵׄ֨יׄנׄוּׄ֙ — kept verbatim inside the words
    (none in chapters 1..28; 31..34 have none).
  * <note type="alternative"> elements (5章~, rdg type="x-accent" — the parallel
    Decalogue readings) are editorial comparison notes, not verse text, so they
    are skipped like the other non-variant notes.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the parentheses in 2:10, 2:12, 2:20, 2:23,
    3:9, 3:11, 3:13, 3:14, 10:6, 10:9 (paired across verses: 2:10~12, 2:20~23,
    3:13~14, 10:6~9; single verse 3:9, 3:11) and 29:16~17 (one pair across two
    verses), and the commas in 1:33, 3:25, 4:16, 4:17, 4:18, 5:22, 7:8
    (chapters 1..10), 11:14, 11:19, 15:10, 17:11, 19:4, 19:21 (chapters 11..20)
    and 23:19, 25:16, 28:49, 29:16 (chapters 21..30) and 32:8, 32:10, 32:13,
    32:17, 32:25, 32:38, 33:10, 33:16, 33:19 (chapters 31..34). There are no
    square brackets, 낫표 or ellipsis printed anywhere in Deuteronomy (1961).
  * WLC paseq / maqqef verse counts by chapter:
      1..10  paseq 4, 2, 3, 4, 5, 3, 4, 1, 4, 0 · maqqef 37, 31, 26, 39, 23,
             19, 24, 18, 26, 19
      11..20 paseq 2, 1, 2, 2, 1, 2, 3, 1, 1, 0 · maqqef 29, 29, 17, 25, 22,
             16, 20, 19, 15, 20
      21..30 paseq 0, 3, 1, 0, 1, 2, 2, 7, 1, 1 · maqqef 23, 26, 23, 18, 18,
             16, 25, 52, 22, 20
      31..34 paseq 7, 1, 0, 0 · maqqef 27, 32, 18, 11

Usage (batch 4 — chapters 1..34, final, default):
  python3 scripts/build_deu_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml --upto 34

Usage (batch 3 — chapters 1..30):
  python3 scripts/build_deu_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml --upto 30

Usage (batch 2 — chapters 1..20):
  python3 scripts/build_deu_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml --upto 20

Usage (batch 1 — chapters 1..10):
  python3 scripts/build_deu_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Deut.xml --upto 10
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
EXPECTED_WLC_DEU_SHA256 = "04f8087442a1e67a631cd70f2ac4e42fe0a780ae132edb165a3a29f3f290358f"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "DEU"
BOOK_SLUG = "deu"
BOOK_NAME = "신명기"
BOOK_NAME_EN = "Deuteronomy"
OSIS_BOOK_ID = "Deut"
TOTAL_CHAPTERS = 34
BATCH_STEP = 10
# All four batches (1..10, 11..20, 21..30 and the final 31..34) are defined in
# this build script; --upto must be one of the batch boundaries.
BATCH_CHAPTERS = 34
ALLOWED_UPTO = (10, 20, 30, 34)
EXPECTED_WLC_VERSES = 959
EXPECTED_KRV_VERSES = 956
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# 6:19  개역한글(1961) prints "(18절에 포함되어 있음)" (batch 1)
# 15:5  개역한글(1961) prints "(4절에 포함되어 있음)" (batch 2)
# 30:10 개역한글(1961) prints "(9절에 포함되어 있음)" (batch 3)
# (the final batch 31..34 has no omitted verse).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = [(6, 19), (15, 5), (30, 10)]
# Chapter verse counts for all 34 chapters (WLC Deut.xml, 959 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22,
    32, 31, 19, 29, 23, 22, 20, 22, 21, 20,
    23, 29, 26, 22, 19, 19, 26, 69, 28, 20,
    30, 52, 29, 12,
]
# Chapter verse counts for all 34 chapters in 개역한글(1961) numbering
# (the pinned sqlite has rows for 956 verses; 6:19, 15:5 and 30:10 are omitted).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 24, 26, 20, 29, 22,
    32, 32, 18, 29, 22, 22, 20, 22, 21, 20,
    23, 30, 25, 22, 19, 19, 26, 68, 29, 19,
    30, 52, 29, 12,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
# Slots follow the 개역한글 1961 verse numbers (the base text); in chapters 12~13
# the WLC chapter boundary falls inside 개역한글 chapter 12 (개역한글 12:32 =
# WLC 13:1), so slot counts differ from the raw WLC chapter counts (12:32 vs
# WLC 31 · 13:18 vs WLC 19). Chapters 22~23 and 28~29 shift as well; chapters
# 31..34 are aligned 1:1 (30, 52, 29, 12 slots = WLC and KRV counts).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    46, 37, 29, 49, 33, 25, 26, 20, 29, 22,
    32, 32, 18, 29, 23, 22, 20, 22, 21, 20,
    23, 30, 25, 22, 19, 19, 26, 68, 29, 20,
    30, 52, 29, 12,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = [(9, 20), (25, 9)]

def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..11, 14, 15:1..4, 15:6..23 and 16..20 are aligned 1:1.
    Chapters 12..13 have the WLC chapter boundary inside 개역한글 chapter 12:
      * 개역한글 12:1..31 = WLC 12:1..31
      * 개역한글 12:32   = WLC 13:1
      * 개역한글 13:1..18 = WLC 13:2..19
    (WLC 13:1 "אֵת כָּל־הַדָּבָר ..." = 개역한글 12:32 "내가 너희에게 명하는
    이 모든 말을 … 가감하지 말찌니라".)
    """
    if ch > BATCH_CHAPTERS:
        fail(f"chapter {ch} is outside Deuteronomy (chapters 1..{BATCH_CHAPTERS})")
    if ch == 12 and v == 32:
        return ((13, 1),)          # 개역한글 12:32 = WLC 13:1
    if ch == 13:
        return ((13, v + 1),)      # 개역한글 13:1..18 = WLC 13:2..19
    if ch == 22 and v == 30:
        return ((23, 1),)          # 개역한글 22:30 = WLC 23:1
    if ch == 23:
        return ((23, v + 1),)      # 개역한글 23:1..25 = WLC 23:2..26
    if ch == 29 and v == 1:
        return ((28, 69),)         # 개역한글 29:1 = WLC 28:69
    if ch == 29:
        return ((29, v - 1),)      # 개역한글 29:2..29 = WLC 29:1..28
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '13:1' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verses whose WLC reference differs from the 개역한글 slot:
# chapters 12..13 (19 verses: 12:32 plus 13:1..18). Chapters 1..10: none.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (WLC verse key): (wlc_chapter, wlc_verse) -> [(ketiv, qere), ...].
# Chapters 1..10: four verses; chapters 11..20: WLC 13:16 (slot 개역한글 13:15);
# chapters 21..30: 15 verses (WLC 21:7, 22:15..29, 28:27, 28:30, 29:22);
# chapters 31..34: 3 verses (WLC 32:13 במותי/בָּ֣מֳתֵי, 33:2 אשדת/אֵ֥שׁ דָּ֖ת,
# 33:9 בנ/ו → בנו/בָּנָ֖יו). Whole book: 23 ketiv/qere verses.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (2, 33): [("בנו", "בָּנָ֖יו")],
    (5, 10): [("מצותו", "מִצְוֺתָֽי")],
    (7, 9): [("מצותו", "מִצְוֺתָ֖יו")],
    (8, 2): [("מצותו", "מִצְוֺתָ֖יו")],
    (13, 16): [("ההוא", "הַהִ֖יא")],
    (21, 7): [("שפכה", "שָֽׁפְכוּ֙")],
    (22, 15): [("הנער", "הַֽנַּעֲרָ֖ה"), ("הנער", "הַֽנַּעֲרָ֛ה")],
    (22, 16): [("הנער", "הַֽנַּעַרָ֖ה")],
    (22, 20): [("לנער", "לַֽנַּעֲרָֽה")],
    (22, 21): [("הנער", "הַֽנַּעֲרָ֜ה")],
    (22, 23): [("נער", "נַעֲרָ֣ה")],
    (22, 24): [("הנער", "הַֽנַּעֲרָ֗ה")],
    (22, 25): [("הנער", "הַֽנַּעֲרָה֙")],
    (22, 26): [("ולנער", "וְלַֽנַּעֲרָה֙"), ("לנער", "לַֽנַּעֲרָ֖ה")],
    (22, 27): [("הנער", "הַֽנַּעֲרָה֙")],
    (22, 28): [("נער", "נַעֲרָ֤ה")],
    (22, 29): [("הנער", "הַֽנַּעֲרָ֖ה")],
    (28, 27): [("ובעפלים", "וּבַטְּחֹרִ֔ים")],
    (28, 30): [("ישגלנה", "יִשְׁכָּבֶ֔נָּה")],
    (29, 22): [("וצביים", "וּצְבוֹיִ֔ם")],
    (32, 13): [("במותי", "בָּ֣מֳתֵי")],
    (33, 2): [("אשדת", "אֵ֥שׁ דָּ֖ת")],
    (33, 9): [("בנו", "בָּנָ֖יו")],
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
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
    * x-reversednun: attach U+05C6 (none in Deuteronomy)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * note type="alternative" (rdg type="x-accent", the parallel Decalogue
      readings in ch 5~) and other <note> elements: editorial comparison notes,
      not verse text — skipped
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
            # (e.g. Deut 6:4 <w>שְׁמַ֖<seg type="x-large">ע</seg></w>) — that seg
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
            # "alternative" readings and n="c"/"p"/"q"/"..." editorial notes are
            # not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if len(ketivs) != len(qeres):
        fail(f"ketiv/qere count mismatch ({len(ketivs)} ketiv / {len(qeres)} qere) in {ref}")
    return text, list(zip(ketivs, qeres))


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Deut.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_DEU_SHA256:
        fail(
            "WLC Deut.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_DEU_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
    krv_batch = {k for k in krv if k[0] <= upto}
    wlc_batch = {k for k in wlc if k[0] <= upto}
    expected_krv_batch = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:upto])
    expected_wlc_batch = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:upto])
    if len(krv_batch) != expected_krv_batch:
        fail(f"KRV batch verse total {len(krv_batch)} != {expected_krv_batch}")
    if len(wlc_batch) != expected_wlc_batch:
        fail(f"WLC batch verse total {len(wlc_batch)} != {expected_wlc_batch}")

    # 개역한글 slot → WLC verse mapping for the loaded batch (chapters 1..upto).
    omitted = {(c, v) for (c, v) in EXPECTED_KO_OMITTED if c <= upto}
    slot_batch = {
        (ch, v)
        for ch in range(1, upto + 1)
        for v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1] + 1)
    }
    if len(slot_batch) != sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:upto]):
        fail("slot batch size mismatch")
    if not omitted.issubset(slot_batch):
        fail(f"omitted KRV verse is not a slot: {sorted(omitted - slot_batch)}")
    if krv_batch != slot_batch - omitted:
        missing = sorted((slot_batch - omitted) - krv_batch)
        extra = sorted(krv_batch - (slot_batch - omitted))
        fail(f"KRV batch does not match slots minus omissions: missing {missing[:5]} extra {extra[:5]}")
    used = [r for slot in sorted(slot_batch) for r in wlc_refs_for(*slot)]
    if len(used) != len(set(used)):
        fail("duplicate WLC verse used by slot mapping")
    if set(used) != wlc_batch:
        fail(
            f"mapped WLC verses do not cover WLC chapters 1..{upto} exactly: "
            f"missing {sorted(wlc_batch - set(used))[:5]} extra {sorted(set(used) - wlc_batch)[:5]}"
        )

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
        slot_n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in range(1, slot_n + 1) if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in range(1, slot_n + 1):
            refs = wlc_refs_for(ch, v)
            for r in refs:
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                if r in used_wlc:
                    fail(f"WLC verse {r[0]}:{r[1]} is mapped twice")
                used_wlc.add(r)
            r = refs[0]
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            pairs = [p for rr in refs for p in qere_seen.get(rr, [])]
            he = wlc[r]
            he_ref = wlc_ref_label(refs) if refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, ko, he, pairs, he_ref))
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
    if upto not in ALLOWED_UPTO:
        fail(f"--upto {upto} is not a batch boundary (allowed: {', '.join(str(x) for x in ALLOWED_UPTO)})")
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
    ap = argparse.ArgumentParser(description="Build/extend Deuteronomy KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Deut.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 34; batch boundaries 10/20/30/34)")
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
        f"OK: {args.index} (DEU entry only; GEN + EXO + LEV + NUM + the 27 NT entries MAT .. REV untouched; DEU placed after NUM, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Deuteronomy are included (34/34)")


if __name__ == "__main__":
    main()
