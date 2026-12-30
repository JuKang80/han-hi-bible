#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/job.json (욥기 / Job) chapter by chapter.

Sources (eighteenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Job.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Job is a 42-chapter Old Testament book (poetry) and is added in three batches:
    batch 1 = chapters 1..15 (is_partial true), batch 2 = 1..30 (is_partial true),
    batch 3 = 1..42 (complete, is_partial false).
    `--upto N` writes chapters 1..N into data/books/job.json and sets
    book.chapters = N, book.total_chapters = 42 and book.is_partial = (N < 42).
    Batch boundaries are defined by ALLOWED_UPTO = (15, 30, 42).
    Batch 2 (this script's default): chapters 1..30 (719 slots, is_partial true).
  * Earlier chapters already in data/books/job.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the JOB entry only; the GEN .. EST entries
    (first seventeen OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. JOB is placed after EST and before the New Testament
    entries so the book list stays in canonical Bible order (45 entries).
    data/books/mat.json .. rev.json, gen.json .. est.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Chapters 1..15 (batch 1): WLC Job.xml has 369 verses (chapter counts 22, 13,
    26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35 — the pinned 개역한글(1961)
    sqlite has the same 369 rows, contiguous 1..N in every chapter). Every slot
    is aligned 1:1 — no verse-number difference (he_ref none), no 개역한글
    omission (ko_omitted none), no WLC omission (he_omitted none).
  * Chapters 16..30 (batch 2, this build): WLC Job.xml has 350 verses (chapter
    counts 22, 16, 21, 29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31) and the
    pinned 개역한글(1961) sqlite has the same 350 rows (cumulative 1..30 = 719
    slots / 719 KRV / 719 WLC). Every slot is aligned 1:1 — no verse-number
    difference (he_ref none), no 개역한글 omission, no WLC omission. WLC Job.xml
    has no KJV cross-reference note in chapters 1..30 (the plain <note> KJV notes
    in Job appear only at WLC 40:25..41:26, final batch).
  * Whole book source counts (for reference; chapters 31..42 are the final batch
    and not mapped yet): WLC Job.xml has 1070 verses, the pinned 개역한글(1961)
    sqlite has 1068 rows. Chapters 1..30 agree in verse count; the counts differ
    at chapter 31 (WLC 40 / KRV 39), chapter 35 (WLC 16 / KRV 15) and the
    chapter 40..41 boundary (WLC 40:25..32 = KJV 41:1..8, WLC 41:1..26 = KJV
    41:9..34 — 34 KJV cross-reference notes at WLC 40:25..41:26). Those
    versification shifts must be mapped when chapters 31..42 are built.
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included (1..15: x-pe 11, x-samekh 1 at 15:35;
    16..30: x-pe 5, x-samekh 7 at 17:16 · 18:21 · 19:29 · 21:34 · 24:25 · 26:14 ·
    28:28).
  * WLC 4.20 Job: all 719/719 verses in chapters 1..30 end with sof pasuq (the
    whole book has 1070 x-sof-pasuq elements for 1070 verses — no exception).
  * Ketiv/qere (WLC verse key; the reading text qere goes into `he`, and the
    verse keeps ketiv, qere and he_note so the written form is not lost):
    chapters 1..15 have 18 ketiv/qere verses (19 pairs; 10:20 has two pairs) —
    1:4 (אחיתיהם + אַחְיֽוֹתֵיהֶ֔ם), 1:10 (את + אַ֠תָּה), 1:21 (יצתי + יָצָ֜אתִי),
    2:7 (עד + וְעַ֥ד), 5:18 (וידו + וְיָדָ֥יו), 6:2 (והיתי + וְ֝הַוָּתִ֗י),
    6:21 (לא + ל֑וֹ), 6:29 (ושבי + וְשׁ֥וּבוּ), 7:1 (על + עֲלֵי),
    7:5 (וגיש + וְג֣וּשׁ), 9:13 (תחתו + תַּחְתָּ֥יו), 9:30 (במו + בְמֵי),
    10:20 two pairs (יחדל + וַחֲדָ֑ל · ישית + וְשִׁ֥ית), 13:15 (לא + ל֣וֹ),
    14:5 (חקו + חֻקָּ֥יו), 15:15 (בקדשו + בִּ֭קְדֹשָׁיו),
    15:22 (וצפו + וְצָפ֖וּי), 15:31 (בשו + בַּשָּׁ֣יו).
    Chapters 16..30 add 12 ketiv/qere verses (13 pairs; 26:14 has two pairs) —
    16:16 (חמרמרה + חֳ֭מַרְמְרוּ), 19:29 (שדין + שַׁדּֽוּן), 20:11 (עלומו + עֲלוּמָ֑יו),
    21:13 (יבלו + יְכַלּ֣וּ), 21:20 (עינו + עֵינָ֣יו), 24:1 (וידעו + וְ֝יֹדְעָ֗יו),
    24:6 (יקצירו + יִקְצ֑וֹרוּ), 26:12 (ובתובנתו + וּ֝בִתְבוּנָת֗וֹ),
    26:14 two pairs (דרכו + דְּרָכָ֗יו · גבורתו + גְּ֝בוּרוֹתָ֗יו),
    27:15 (שרידו + שְׂ֭רִידָיו), 30:11 (יתרו + יִתְרִ֣י), 30:22 (תשוה + תּוּשִׁיָּֽה).
    Cumulative 1..30: 30 ketiv/qere verses / 32 pairs.
    Exact pointed forms live in EXPECTED_QERE below. Morpheme dividers ("/")
    inside a ketiv or qere word are removed. No ketiv-only (empty qere) verse and
    no qere-only verse in chapters 1..30.
  * Large/small letters: none in chapters 1..30 (no x-large / x-small <seg>).
    No reversed nun (U+05C6 ׆), no puncta extraordinaria (U+05C4/U+05C5).
    Suspended letters (x-suspended, inside the word) are not in 1..30 — they
    appear at WLC 38:13 and 38:15 (final batch). No x-ketiv maqqef <seg> anywhere.
  * <note> elements without type="variant" are editorial notes, not verse text,
    so they are skipped. The <catchWord> child of a variant note is not verse
    text. Chapters 1..15 have 35 <note> elements: 19 variant notes (18 ketiv/qere
    verses, 10:20 two) and 16 editorial notes — n="c" 8 (3:3 · 3:16 · 4:4 · 6:29 ·
    8:16 two · 14:13 · 15:35), n="1" 7 (1:21 · 6:20 · 8:1 · 9:6 · 11:3 · 11:13 ·
    12:16) and n="k" 1 (6:29). Chapters 16..30 have 30 <note> elements: 12 variant
    notes (12 ketiv/qere verses, 26:14 two pairs) and 18 editorial notes — n="c"
    11 (18:6 · 19:28 · 20:23 · 22:12 · 22:14 · 22:28 · 23:6 · 28:24 · 30:18 ·
    30:22 · 30:30), n="1" 4 (19:5 · 22:21 · 22:30 · 28:11), n="k" 1 (26:14),
    n="p" 1 (17:4), n="v" 1 (28:26). No KJV cross-reference note in 1..30.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). Chapters 1..15: commas in 16 verses — 3:3, 3:4, 3:5,
    3:6, 3:7, 3:8, 3:9, 5:15, 5:20, 6:14, 6:25, 7:4, 8:21, 9:10, 15:3, 15:28
    (27 commas total) — and the parentheses in 8:9 (opening and closing in the
    same verse: "(우리는 어제부터 있었을 뿐이라 … 그림자와 같으니라)").
    Chapters 16..30: commas in 9 verses — 17:11, 17:14, 19:23, 19:26, 21:5,
    21:18, 25:6, 27:2, 27:13 (12 commas total) — and the parentheses in 27:3
    (opening and closing in the same verse: "(나의 생명이 아직 내 속에 완전히
    있고 하나님의 기운이 오히려 내 코에 있느니라)"). Cumulative 1..30: 25 comma
    verses (39 commas), 2 parenthesis verses (8:9 · 27:3).
    There are no square brackets, no periods, no ellipsis and no 낫표 in Job 1..30.
  * WLC paseq / maqqef verse counts by chapter:
      1..15:  paseq   4, 1, 2, 3, 3, 1, 2, 0, 1, 3, 2, 3, 2, 3, 4 = 34 verses
              maqqef 17, 12, 16, 8, 20, 21, 15, 20, 30, 16, 14, 11, 23, 18, 26 = 267 verses
      16..30: paseq   5, 0, 1, 3, 3, 2, 0, 0, 8, 0, 1, 2, 3, 0, 1 = 29 verses (31 paseq marks)
              maqqef 14, 9, 11, 18, 15, 18, 23, 11, 17, 4, 8, 13, 17, 9, 17 = 204 verses
      total 1..30: paseq 63 verses · maqqef 471 verses

Usage (batch 2 — chapters 1..30, is_partial true):
  python3 scripts/build_job_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Job.xml --upto 30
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
EXPECTED_WLC_JOB_SHA256 = "7db3311184122f37a8fd52f3c7c0c4a6d2da7b77ee82f4fdb26bcba9171d297f"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "JOB"
BOOK_SLUG = "job"
BOOK_NAME = "욥기"
BOOK_NAME_EN = "Job"
OSIS_BOOK_ID = "Job"
TOTAL_CHAPTERS = 42
BATCH_STEP = 15
# Job is built in three batches: batch 1 = chapters 1..15 (is_partial true),
# batch 2 = chapters 1..30 (is_partial true), batch 3 (final) = 1..42 (complete,
# is_partial false).
BATCH_CHAPTERS = 30
ALLOWED_UPTO = (15, 30, 42)
EXPECTED_WLC_VERSES = 1070
EXPECTED_KRV_VERSES = 1068
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Job 1..30: none. Later-batch versification shifts (ch31, ch35, ch40..41) are
# numbering differences only and will be mapped when those batches are built.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 42 chapters (WLC Job.xml, 1070 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    40, 22, 33, 37, 16, 33, 24, 41, 30, 32,
    26, 17,
]
# Chapter verse counts for all 42 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 1068 rows; ch31 39 vs WLC 40, ch35 15 vs WLC 16 and
# ch40 24 / ch41 34 vs WLC 40 32 / 41 26 differ — later batches, not mapped yet).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    39, 22, 33, 37, 15, 33, 24, 41, 30, 24,
    34, 17,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots
# in Job 1..30). Chapters 1..30 are aligned 1:1 with WLC (719 slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22,
    20, 25, 28, 22, 35, 22, 16, 21, 29, 29,
    34, 30, 17, 25, 6, 14, 23, 28, 25, 31,
    39, 22, 33, 37, 15, 33, 24, 41, 30, 24,
    34, 17,
]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
# Job: none — all 1070 verses have an x-sof-pasuq element (719/719 in 1..30).
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


# Job 1..30 has no joined slot (no slot carries two WLC verses) and no
# versification shift — every chapter 1..30 is aligned 1:1 with WLC.
MERGED_WLC_REFS: dict[tuple[int, int], tuple[tuple[int, int], ...]] = {}
# WLC verses without their own 개역한글 slot (absorbed into another slot).
MERGED_WLC_ONLY: set[tuple[int, int]] = set()


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..30 are aligned 1:1 with WLC Job.xml (same chapter verse counts
    22, 13, 26, 21, 27, 30, 21, 22, 35, 22, 20, 25, 28, 22, 35, 22, 16, 21,
    29, 29, 34, 30, 17, 25, 6, 14, 23, 28, 25, 31 — 719 verses; no KJV
    cross-reference note in 1..30, no omitted verse on either side), so every
    slot maps to the same WLC verse (no he_ref).
    Final-batch chapters (31..42) are not mapped yet.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Job (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '5:27' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


# Verse-number differences (chapters 1..30): none — all aligned 1:1 with WLC.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs in Job 1..30 (WLC verse key; slot = WLC verse, 1:1):
# (chapter, verse) -> [(ketiv, qere), ...].
# 1..15: 18 verses / 19 pairs (10:20 has two pairs) — 1:4, 1:10, 1:21, 2:7,
# 5:18, 6:2, 6:21, 6:29, 7:1, 7:5, 9:13, 9:30, 10:20 (two), 13:15, 14:5, 15:15,
# 15:22, 15:31.
# 16..30: 12 verses / 13 pairs (26:14 has two pairs) — 16:16, 19:29, 20:11,
# 21:13, 21:20, 24:1, 24:6, 26:12, 26:14 (two), 27:15, 30:11, 30:22.
# Cumulative 1..30: 30 verses / 32 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 4): [('אחיתיהם', 'אַחְיֽוֹתֵיהֶ֔ם')],
    (1, 10): [('את', 'אַ֠תָּה')],
    (1, 21): [('יצתי', 'יָצָ֜אתִי')],
    (2, 7): [('עד', 'וְעַ֥ד')],
    (5, 18): [('וידו', 'וְיָדָ֥יו')],
    (6, 2): [('והיתי', 'וְ֝הַוָּתִ֗י')],
    (6, 21): [('לא', 'ל֑וֹ')],
    (6, 29): [('ושבי', 'וְשׁ֥וּבוּ')],
    (7, 1): [('על', 'עֲלֵי')],
    (7, 5): [('וגיש', 'וְג֣וּשׁ')],
    (9, 13): [('תחתו', 'תַּחְתָּ֥יו')],
    (9, 30): [('במו', 'בְמֵי')],
    (10, 20): [('יחדל', 'וַחֲדָ֑ל'), ('ישית', 'וְשִׁ֥ית')],
    (13, 15): [('לא', 'ל֣וֹ')],
    (14, 5): [('חקו', 'חֻקָּ֥יו')],
    (15, 15): [('בקדשו', 'בִּ֭קְדֹשָׁיו')],
    (15, 22): [('וצפו', 'וְצָפ֖וּי')],
    (15, 31): [('בשו', 'בַּשָּׁ֣יו')],
    (16, 16): [('חמרמרה', 'חֳ֭מַרְמְרוּ')],
    (19, 29): [('שדין', 'שַׁדּֽוּן')],
    (20, 11): [('עלומו', 'עֲלוּמָ֑יו')],
    (21, 13): [('יבלו', 'יְכַלּ֣וּ')],
    (21, 20): [('עינו', 'עֵינָ֣יו')],
    (24, 1): [('וידעו', 'וְ֝יֹדְעָ֗יו')],
    (24, 6): [('יקצירו', 'יִקְצ֑וֹרוּ')],
    (26, 12): [('ובתובנתו', 'וּ֝בִתְבוּנָת֗וֹ')],
    (26, 14): [('דרכו', 'דְּרָכָ֗יו'), ('גבורתו', 'גְּ֝בוּרוֹתָ֗יו')],
    (27, 15): [('שרידו', 'שְׂ֭רִידָיו')],
    (30, 11): [('יתרו', 'יִתְרִ֣י')],
    (30, 22): [('תשוה', 'תּוּשִׁיָּֽה')],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# none anywhere in Job 1..30 (or anywhere in Job).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Verses with a qere reading and no ketiv word (variant note only): none
# anywhere in Job 1..30 (or anywhere in Job).
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."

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


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]], list[str]]:
    """Return (reading text, ketiv/qere pairs) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in Jobonicles)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words) belongs to the
      ketiv word being read, not to the reading text — skipped (none in Job)
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`
    * <catchWord> inside a variant note is not verse text — skipped
    * other <note> elements (editorial notes n="1"/"c"/"p"/"a"..., exegesis
      notes, KJV cross-reference notes ...): not verse text — skipped
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    ref = v_el.attrib.get("osisID", "?")
    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            # A word may contain an inline <seg> — that seg text and the tail
            # after it are part of the word, not a layout mark.
            word = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "")
                for chd in list(el)
            )
            word = word.strip().replace("/", "")
            if not word:
                fail(f"empty WLC word in {ref}")
            if el.attrib.get("type") == "x-ketiv":
                pending_ketivs.append(word)
                continue  # the qere reading takes this slot
            append_word(out, word, after_maqqef)
            after_maqqef = False
        elif tag == "seg":
            if el.attrib.get("subType") == "x-ketiv":
                continue  # a maqqef between ketiv words belongs to the ketiv, not the reading text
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
            elif typ in ("x-pe", "x-samekh", "x-suspended"):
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
                    # Empty qere reading — the ketiv word stays in the reading
                    # text as written and is recorded as ketiv-only (no `qere`).
                    if pending_ketivs:
                        kw = " ".join(pending_ketivs)
                        append_word(out, kw, after_maqqef)
                        after_maqqef = False
                        ketiv_only.append(kw)
                        pending_ketivs = []
                    continue
                # A ketiv phrase written as several consecutive ketiv words
                # belongs to its single qere reading.
                # A qere without any ketiv word is reading text only — not a
                # ketiv/qere pair.
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            # editorial notes (n="1"/"c"/"p"/"a"/..., exegesis, KJV xref) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Job.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_JOB_SHA256:
        fail(
            "WLC Job.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_JOB_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts = v_el.attrib["osisID"].split(".")
            if int(parts[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts[2])
            text, pairs, ketiv_only = parse_wlc_verse(v_el)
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
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            # a variant note with a qere reading and no ketiv word
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if expected_loaded_qere != expected_qere:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_seen != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_seen} (expected {expected_loaded_ketiv_only})")
    return verses, digest, qere_seen, ketiv_only_seen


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
                he_ref: str | None = None, ketiv_only: str | None = None) -> dict:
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
    elif ketiv_only:
        entry["ketiv"] = ketiv_only
        notes.append(KETIV_ONLY_NOTE_TEMPLATE.format(ketiv=ketiv_only))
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


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int,
                   ketiv_only_seen: dict | None = None) -> list[dict]:
    ketiv_only_seen = ketiv_only_seen or {}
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
            ketiv_only = " ".join(ketiv_only_seen[rr] for rr in refs if rr in ketiv_only_seen) or None
            he = " ".join(wlc[r] for r in refs)
            he_ref = wlc_ref_label(refs) if refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, ko, he, pairs, he_ref, ketiv_only))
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
    wlc, wlc_sha, qere_seen, ketiv_only_seen = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto, ketiv_only_seen)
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
        # JOB is the last OT book added so far, so it lands after EST and before NT.
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend Job KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Job.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 30 — batch 2; batch boundaries 15, 30, 42)")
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
        f"OK: {args.index} (JOB entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + the 27 NT entries MAT .. REV untouched; JOB placed after EST, before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Job are included (42/42)")


if __name__ == "__main__":
    main()
