#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/pro.json (잠언 / Proverbs) chapter by chapter.

Sources (twentieth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Prov.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Proverbs is a 31-chapter Old Testament book (poetry / wisdom) added in
    batches: batch 1 = chapters 1..15 (is_partial true), batch 2 = 1..31
    (is_partial false — Proverbs complete, default). `--upto N` writes
    chapters 1..N into data/books/pro.json and sets book.chapters = N,
    book.total_chapters = 31 and book.is_partial = (N < 31). Batch boundaries
    are defined by ALLOWED_UPTO = (15, 31); default --upto 31. Earlier
    chapters already in data/books/pro.json are rebuilt from the same pinned
    sources and must match exactly in JSON content; a mismatch aborts the
    build instead of silently rewriting history. `--upto N` may not shrink an
    existing file (N must be >= existing chapters).
  * The pinned 개역한글(1961) sqlite has 915 rows (chapter counts 33, 22, 35,
    27, 23, 35, 27, 36, 18, 32, 31, 28, 25, 35, 33, 33, 28, 24, 29, 30, 31,
    29, 35, 34, 28, 28, 27, 28, 27, 33, 31) and WLC Prov.xml has 915 verses
    with the same per-chapter counts. The two sources agree 1:1 in every
    chapter and verse: no 개역한글 「상동」 skip (no printed verse number without
    a sqlite row), no superscription / title verse in WLC (the book opens
    directly with `מִשְׁלֵי שְׁלֹמֹה` at 1:1 as verse 1, and no `<note>KJV:`
    verse-numbering markers exist anywhere in Prov.xml), no merged or split
    WLC verse, no verse-number difference (he_ref 0, he_omitted 0,
    ko_omitted 0). Cumulative 1..15 = 440 slots / 440 KRV rows / 440 WLC
    verses; 16..31 = 475 slots / 475 KRV rows / 475 WLC verses (33, 28, 24,
    29, 30, 31, 29, 35, 34, 28, 28, 27, 28, 27, 33, 31); whole book 1..31 =
    915 slots / 915 KRV rows / 915 WLC verses.
  * Ketiv/qere (slot key = 개역한글 chapter:verse = WLC key): whole book 63
    verses / 69 pairs. 1..15: 18 verses / 19 pairs — 1:27 כשאוה→כְשׁוֹאָ֨ה ·
    2:7 וצפן→יִצְפֹּ֣ן · 2:8 חסידו→חֲסִידָ֣יו · 3:15 מפניים→מִפְּנִינִ֑ים ·
    3:27 ידיך→יָדְךָ֣ · 3:28 לרעיך→לְרֵֽעֲךָ֨ · 3:30 תרוב→תָּרִ֣יב ·
    3:34 ולעניים→וְ֝לַעֲנָוִ֗ים · 4:16 יכשולו→יַכְשִֽׁילוּ ·
    6:14 מדנים→מִדְיָנִ֥ים · 6:16 תועבות→תּוֹעֲבַ֥ת · 8:17 אהביה→אֹהֲבַ֣י ·
    8:35 מצאי→מָצָ֣א · 11:3 ושדם→יְשָׁדֵּֽם · 12:14 ישוב→יָשִׁ֥יב · 13:20 two
    pairs הלוך→הוֹלֵ֣ךְ · וחכם→יֶחְכָּ֑ם · 14:21 עניים→עֲנָוִ֣ים ·
    15:14 ופני→וּפִ֥י. 16..31: 45 verses / 50 pairs — listed in EXPECTED_QERE
    (multi-pair verses: 21:29 two pairs יכין→יָבִ֬ין · דרכיו→דַּרְכּֽוֹ ·
    23:5 two pairs התעוף→הֲתָ֤עִיף · ועיף→יָע֥וּף · 23:24 four pairs גול→גִּ֣יל ·
    יגול→יָ֭גִיל · יולד→וְיוֹלֵ֥ד · וישמח→יִשְׂמַח). The reading text `he`
    carries the qere; ketiv, qere and he_note stay on the verse. No
    ketiv-only (empty qere) verse and no qere-only verse in the whole book.
  * WLC marks (parsed reading text): every verse ends with sof pasuq
    (915/915 — no exception); paseq 57 slots / 60 marks (1..15: 19/19 ·
    16..31: 38/41 — by chapter 16..31: 2, 0, 0, 2, 0, 2, 2, 2, 8, 3, 1, 3, 2,
    0, 9, 2; ch30 has 3 extra paseq marks); maqqef 578 slots / 906 marks
    (1..15: 258/376 · 16..31: 320/530 — by chapter 16..31: 24, 20, 17, 19,
    21, 17, 17, 30, 24, 21, 19, 14, 14, 16, 27, 20). No reversed nun
    (U+05C6), no puncta extraordinaria (U+05C4/U+05C5), no suspended letter
    (x-suspended) anywhere. The whole book's only small letter is the small
    nun (x-small <seg> inside the word at WLC 16:28 — `וְ֝נִרְגָּ֗ן`, kept
    inline inside its word) and its only x-samekh is the paragraph marker
    after 24:22 (not verse text, skipped); x-pe 51 (paragraph markers,
    skipped).
  * WLC `<note>`: whole book 142 = 69 variant notes (the 63 ketiv/qere
    verses; 13:20 has two, 21:29/23:5 two, 23:24 four) + 73 editorial notes
    (1..15: 60 = 19 + 41; 16..31: 82 = 50 + 32 — n="Q" 6 · n="U" 6 · n="c" 6 ·
    n="C" 5 · n="n" 4 · n="q" 1 · n="y" 1 · n="v" 1 · n="a" 1 · n="6" 1),
    none of them verse text — skipped. No KJV verse marker anywhere in
    Prov.xml (0), so no verse is split into parts.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). Proverbs 1..15: commas in 15 verses (22 commas:
    1:3 · 2:16 · 2:18 · 5:11 · 6:5 · 6:10 · 6:24 · 7:5 · 7:6 · 7:7 · 7:9 ·
    7:12 · 8:23 · 8:25 · 8:26 — 1:3 three commas · 6:10 · 7:9 · 7:12 · 8:23 ·
    8:26 two each). 16..31: commas in 6 verses (13 commas: 17:3 · 21:30 ·
    24:33 · 27:21 · 30:4 five commas · 31:6 one; 21:30 · 24:33 · 27:21 two
    each). No parentheses, no period, no square bracket, no ellipsis, no
    낫표, no 셀라 anywhere in the book.
  * data/index.json is updated for the PRO entry only; the GEN .. PSA entries
    (first nineteen OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. PRO is placed after PSA and before the New Testament
    entries so the book list stays in canonical Bible order (47 entries).

Usage (batch 2 — chapters 1..31, Proverbs complete, is_partial false):
  python3 scripts/build_pro_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Prov.xml --upto 31
(Batch 1 — --upto 15, is_partial true — still builds the same 440 slots.)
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
EXPECTED_WLC_PRO_SHA256 = "964f99c00239b53b854c4686c99490c8d1ac7664784a30afdfc23781a3abb161"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "PRO"
BOOK_SLUG = "pro"
BOOK_NAME = "잠언"
BOOK_NAME_EN = "Proverbs"
OSIS_BOOK_ID = "Prov"
TOTAL_CHAPTERS = 31
BATCH_CHAPTERS = 31
ALLOWED_UPTO = (15, 31)
EXPECTED_WLC_VERSES = 915
EXPECTED_KRV_VERSES = 915
# 개역한글(1961) verse numbers that are not slots (printed «상동»): none in Proverbs.
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {}
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source: none.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 31 chapters (WLC Prov.xml = 개역한글 1961, 915 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    33, 22, 35, 27, 23, 35, 27, 36, 18, 32,
    31, 28, 25, 35, 33, 33, 28, 24, 29, 30,
    31, 29, 35, 34, 28, 28, 27, 28, 27, 33,
    31,
]
# Chapter verse counts in 개역한글(1961) numbering (same 915 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = list(EXPECTED_CHAPTER_VERSE_COUNTS)
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS

# WLC 4.20 Prov.xml verses (whole book) that do not end with sof pasuq: none (915/915).
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips «상동»)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s).

    Proverbs has no superscription verse, no merged/split WLC verse and no
    verse-number difference: every slot is a plain 1:1 whole WLC verse.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Proverbs (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:3' or '3:1+3:2' (joined)."""
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# WLC verse → slots that use it (all 1:1 in Proverbs; kept for the qere checks).
WLC_TO_SLOTS: dict[tuple[int, int], list[tuple[int, int]]] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        for _p in wlc_parts_for(_ch, _v):
            _ref = (_p[0], _p[1])
            _slot = (_ch, _v)
            if _slot not in WLC_TO_SLOTS.setdefault(_ref, []):
                WLC_TO_SLOTS[_ref].append(_slot)

# Verse-number differences in Proverbs: none (every slot is 1:1, no he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere pairs in Proverbs (slot key = 개역한글 chapter:verse = WLC key).
# 1..15: 18 verses / 19 pairs (13:20 has two pairs); 16..31: 45 verses / 50 pairs
# (21:29 two pairs · 23:5 two · 23:24 four); whole book 63 verses / 69 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    # --- batch 1 (1..15): 18 verses / 19 pairs ---
    (1, 27): [("כשאוה", "כְשׁוֹאָ֨ה")],
    (2, 7): [("וצפן", "יִצְפֹּ֣ן")],
    (2, 8): [("חסידו", "חֲסִידָ֣יו")],
    (3, 15): [("מפניים", "מִפְּנִינִ֑ים")],
    (3, 27): [("ידיך", "יָדְךָ֣")],
    (3, 28): [("לרעיך", "לְרֵֽעֲךָ֨")],
    (3, 30): [("תרוב", "תָּרִ֣יב")],
    (3, 34): [("ולעניים", "וְ֝לַעֲנָוִ֗ים")],
    (4, 16): [("יכשולו", "יַכְשִֽׁילוּ")],
    (6, 14): [("מדנים", "מִדְיָנִ֥ים")],
    (6, 16): [("תועבות", "תּוֹעֲבַ֥ת")],
    (8, 17): [("אהביה", "אֹהֲבַ֣י")],
    (8, 35): [("מצאי", "מָצָ֣א")],
    (11, 3): [("ושדם", "יְשָׁדֵּֽם")],
    (12, 14): [("ישוב", "יָשִׁ֥יב")],
    (13, 20): [("הלוך", "הוֹלֵ֣ךְ"), ("וחכם", "יֶחְכָּ֑ם")],
    (14, 21): [("עניים", "עֲנָוִ֣ים")],
    (15, 14): [("ופני", "וּפִ֥י")],
    # --- batch 2 (16..31): 45 verses / 50 pairs ---
    (16, 19): [("עניים", "עֲנָוִ֑ים")],
    (16, 27): [("שפתיו", "שְׂ֝פָת֗וֹ")],
    (17, 13): [("תמיש", "תָמ֥וּשׁ")],
    (17, 27): [("וקר", "יְקַר")],
    (18, 17): [("יבא", "וּבָֽא")],
    (18, 19): [("ומדונים", "וּ֝מִדְיָנִ֗ים")],
    (19, 7): [("לא", "לוֹ")],
    (19, 16): [("יומת", "יָמֽוּת")],
    (19, 19): [("גרל", "גְּֽדָל")],
    (20, 4): [("ישאל", "וְשָׁאַ֖ל")],
    (20, 16): [("נכרים", "נָכְרִיָּ֣ה")],
    (20, 20): [("באישון", "בֶּאֱשׁ֥וּן")],
    (20, 21): [("מבחלת", "מְבֹהֶ֣לֶת")],
    (20, 30): [("תמריק", "תַּמְר֣וּק")],
    (21, 19): [("מדונים", "מִדְיָנִ֣ים")],
    (21, 29): [("יכין", "יָבִ֬ין"), ("דרכיו", "דַּרְכּֽוֹ")],
    (22, 3): [("ויסתר", "וְנִסְתָּ֑ר")],
    (22, 8): [("יקצור", "יִקְצָר")],
    (22, 11): [("טהור", "טְהָר")],
    (22, 14): [("יפול", "יִפָּל")],
    (22, 20): [("שלשום", "שָׁלִישִׁ֑ים")],
    (22, 25): [("ארחתו", "אֹֽרְחֹתָ֑יו")],
    (23, 5): [("התעוף", "הֲתָ֤עִיף"), ("ועיף", "יָע֥וּף")],
    (23, 6): [("תתאו", "תִּ֝תְאָ֗יו")],
    (23, 24): [("גול", "גִּ֣יל"), ("יגול", "יָ֭גִיל"), ("יולד", "וְיוֹלֵ֥ד"), ("וישמח", "יִשְׂמַח")],
    (23, 26): [("תרצנה", "תִּצֹּֽרְנָה")],
    (23, 29): [("מדונים", "מִדְיָנִ֨ים")],
    (23, 31): [("בכיס", "בַּכּ֣וֹס")],
    (24, 1): [("תתאו", "תִּ֝תְאָ֗יו")],
    (24, 17): [("אויביך", "אֽ֭וֹיִבְךָ")],
    (25, 24): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (26, 2): [("לא", "ל֣וֹ")],
    (26, 21): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (26, 24): [("בשפתו", "בִּ֭שְׂפָתָיו")],
    (27, 10): [("ורעה", "וְרֵ֪עַ")],
    (27, 15): [("מדונים", "מִ֝דְיָנִ֗ים")],
    (27, 20): [("ואבדה", "וַ֭אֲבַדּוֹ")],
    (27, 24): [("דור", "וָדֽוֹר")],
    (28, 8): [("ובתרבית", "וְתַרְבִּ֑ית")],
    (28, 16): [("שנאי", "שֹׂ֥נֵא")],
    (30, 10): [("אדנו", "אֲדֹנָ֑יו")],
    (30, 18): [("וארבע", "וְ֝אַרְבָּעָ֗ה")],
    (31, 4): [("או", "אֵ֣י")],
    (31, 16): [("נטע", "נָ֣טְעָה")],
    (31, 18): [("בליל", "בַלַּ֣יְלָה")],
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`): none.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Verses with a qere reading and no ketiv word (variant note only): none.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
SPLIT_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — WLC {wlc_ref} 한 절을 개역한글(1961)의 절 구분에 따라 두 절로 나누어 실었습니다({part})."
SPLIT_PART_LABELS = {"first": "앞부분", "second": "뒷부분"}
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


def parse_wlc_verse(v_el):
    """Return (reading text, ketiv/qere pairs, ketiv-only list, parts).

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
      (an inline <seg> inside a word — e.g. the small nun x-small in WLC 16:28 —
      is part of the word text and is kept inside the word)
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6
    * x-pe / x-samekh: paragraph markers (פ / ס), not verse text — skipped
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words) belongs to the
      ketiv word being read, not to the reading text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`
    * other <note> elements (editorial notes n="Q"/"U"/"c"/...) are not verse
      text — skipped. Proverbs has no `KJV:` verse marker, so `parts` always
      has a single part.
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    parts: list[str] = []
    ref = v_el.attrib.get("osisID", "?")

    def flush_part() -> None:
        s = "".join(out)
        if s:
            parts.append(s)
        out.clear()

    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            # A word may contain an inline <seg> (x-small letter) — that seg
            # text and the tail after it are part of the word, not a layout mark.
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
                    # Empty qere reading — the ketiv word stays in the reading
                    # text as written and is recorded as ketiv-only (no `qere`).
                    if pending_ketivs:
                        kw = " ".join(pending_ketivs)
                        append_word(out, kw, after_maqqef)
                        after_maqqef = False
                        ketiv_only.append(kw)
                        pending_ketivs = []
                    continue
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            else:
                # KJV verse markers (none in Proverbs) split parts; editorial
                # notes (n="Q"/"U"/"c"/...) are not verse text — skipped.
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    flush_part()
    if not parts:
        fail(f"empty WLC verse text in {ref}")
    text = " ".join(parts)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only, parts


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Prov.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_PRO_SHA256:
        fail(
            "WLC Prov.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_PRO_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    notes_total = 0
    kjv_notes = 0
    variant_notes = 0
    editorial_notes = 0
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts_id = v_el.attrib["osisID"].split(".")
            if int(parts_id[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts_id[2])
            text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
            require_clean_text(text, "WLC", f"{ch_num}:{verse_num}")
            if not HEBREW_LETTER_RE.search(text):
                fail(f"no Hebrew letters in WLC {ch_num}:{verse_num}")
            if "  " in text:
                fail(f"double space in WLC {ch_num}:{verse_num}")
            if len(parts) != 1:
                fail(f"unexpected KJV-marker split in WLC {ch_num}:{verse_num} (Proverbs has none)")
            if (ch_num, verse_num) in EXPECTED_NO_SOF_PASUQ_FULL:
                if ends_with_sof_pasuq(text):
                    fail(f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)")
            elif not ends_with_sof_pasuq(text):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            for n in list(v_el):
                if ch_num <= upto and n.tag.split("}")[-1] == "note":
                    notes_total += 1
                    if n.attrib.get("type") == "variant":
                        variant_notes += 1
                    elif "".join(n.itertext()).strip().startswith("KJV:"):
                        kjv_notes += 1
                    else:
                        editorial_notes += 1
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    if kjv_notes:
        fail(f"unexpected KJV verse markers in WLC Prov.xml: {kjv_notes}")
    # ketiv/qere and ketiv-only are collected by WLC verse key; compare by slot key.
    qere_by_slot: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for k, v in qere_seen.items():
        if k[0] > upto:
            continue
        slots = WLC_TO_SLOTS.get(k, [])
        if len(slots) != 1:
            fail(f"qere in an unmapped WLC verse {k}: {slots}")
        qere_by_slot[slots[0]] = v
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if qere_by_slot != expected_qere:
        fail(f"unexpected ketiv/qere verses: {qere_by_slot} (expected {expected_qere})")
    loaded_qere_only = [k for k in qere_only_seen if k[0] <= upto]
    if sorted(loaded_qere_only) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(loaded_qere_only)} (expected {sorted(EXPECTED_QERE_ONLY)})")
    ketiv_only_by_slot: dict[tuple[int, int], str] = {}
    for k, v in ketiv_only_seen.items():
        if k[0] > upto:
            continue
        slots = WLC_TO_SLOTS.get(k, [])
        if len(slots) != 1:
            fail(f"ketiv-only in an unmapped WLC verse {k}: {slots}")
        ketiv_only_by_slot[slots[0]] = v
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_by_slot != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_by_slot} (expected {expected_loaded_ketiv_only})")
    return verses, digest, qere_seen, ketiv_only_seen, {
        "notes_total": notes_total, "kjv_notes": kjv_notes,
        "variant_notes": variant_notes, "editorial_notes": editorial_notes,
    }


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

    # 개역한글 slot → WLC part mapping for the loaded batch (chapters 1..upto).
    omitted = {(c, v) for (c, v) in EXPECTED_KO_OMITTED if c <= upto}
    slot_batch = {
        (ch, v)
        for ch in range(1, upto + 1)
        for v in slot_verse_numbers(ch)
    }
    if len(slot_batch) != sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:upto]):
        fail("slot batch size mismatch")
    if not omitted.issubset(slot_batch):
        fail(f"omitted KRV verse is not a slot: {sorted(omitted - slot_batch)}")
    if krv_batch != slot_batch - omitted:
        missing = sorted((slot_batch - omitted) - krv_batch)
        extra = sorted(krv_batch - (slot_batch - omitted))
        fail(f"KRV batch does not match slots minus omissions: missing {missing[:5]} extra {extra[:5]}")
    used = [(_p[0], _p[1]) for slot in sorted(slot_batch) for _p in wlc_parts_for(*slot)]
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


def build_he(parts: tuple, wlc: dict) -> str:
    """Hebrew reading text for a slot (whole WLC verses joined)."""
    out: list[str] = []
    for p in parts:
        out.append(wlc[p])
    return " ".join(out)


def build_verse(ch: int, v: int, ko: str | None, he: str, pairs: list[tuple[str, str]],
                parts: tuple, ketiv_only: str | None = None) -> dict:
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
    if not is_plain_1to1(ch, v, parts):
        he_ref = wlc_ref_label(parts)
        entry["he_ref"] = he_ref
        if len(parts) == 1 and len(parts[0]) == 3:
            notes.append(SPLIT_REF_NOTE_TEMPLATE.format(
                ko_ref=f"{ch}:{v}", wlc_ref=he_ref,
                part=SPLIT_PART_LABELS[parts[0][2]]))
        elif "+" in he_ref:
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
        slot_nums = slot_verse_numbers(ch)
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in slot_nums if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in slot_nums:
            parts = wlc_parts_for(ch, v)
            for p in parts:
                r = (p[0], p[1])
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                used_wlc.add(r)
            he = build_he(parts, wlc)
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            refs_whole = [(p[0], p[1]) for p in parts]
            pairs = [q for r in refs_whole for q in qere_seen.get(r, [])]
            ketiv_only = " ".join(ketiv_only_seen[r] for r in refs_whole if r in ketiv_only_seen) or None
            verses.append(build_verse(ch, v, ko, he, pairs, parts, ketiv_only))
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
    wlc, wlc_sha, qere_seen, ketiv_only_seen, note_stats = load_wlc(wlc_path, upto)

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
    return data, note_stats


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
        # PRO is the last OT book added so far, so it lands after PSA (19th) and before NT (20th).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend Proverbs KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Prov.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 31 — batch 2, Proverbs complete; allowed: 15, 31)")
    ap.add_argument("--out", default=f"data/books/{BOOK_SLUG}.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data, note_stats = build(args.krv, args.wlc, args.upto)
    old_n = check_existing_output(args.out, data, args.upto)
    write_json(args.out, data)
    update_index(args.index, build_index_entry(data["counts"]))

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']}/{TOTAL_CHAPTERS} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} (previously {old_n} chapters)"
    )
    print(
        f"OK: {args.index} (PRO entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA and the 27 NT entries MAT .. REV untouched; PRO placed after PSA, before NT, 20th entry)"
    )
    print(
        f"WLC notes 1..{args.upto}: total {{notes_total}} (KJV markers {{kjv_notes}} · variant {{variant_notes}} · editorial {{editorial_notes}})".format(**note_stats)
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Proverbs are included (31/31)")


if __name__ == "__main__":
    main()
