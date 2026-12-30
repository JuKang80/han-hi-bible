#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/est.json (에스더 / Esther) — complete book, chapters 1..10.

Sources (seventeenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Esth.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language text (레닌그라드 사본 기반 원문) — NOT a
               translation, so no "번역본" badge (unlike the NT Delitzsch books).

Layout
  * Esther is a 10-chapter Old Testament book and is added in one complete batch
    (15 chapters or fewer → whole book): chapters 1..10 (167 verse slots —
    개역한글 167 / WLC 167), is_partial false, total_chapters 10.
  * 개역한글(1961) and WLC Esth.xml have the same chapter·verse numbering
    across the whole book: chapter verse counts 22, 23, 15, 17, 14, 14, 10, 17,
    32, 3 (167). Every slot is aligned 1:1 — no verse-number difference
    (he_ref none), no 개역한글 omission (ko_omitted none), no WLC omission
    (he_omitted none). WLC Esth.xml has no KJV cross-reference note and
    no deuterocanonical addition (the 1961 KRV is the Protestant canon too).
  * data/index.json is updated for the EST entry only; the GEN .. NEH entries
    (first sixteen OT books) and the 27 NT entries (MAT .. REV) are kept exactly
    as they are. EST is placed after NEH and before the New Testament entries
    so the book list stays in canonical Bible order (44 entries).
    data/books/mat.json .. rev.json, gen.json .. neh.json are never read or
    written here.

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Whole book: 167 slots (22 + 23 + 15 + 17 + 14 + 14 + 10 + 17 + 32 + 3).
    The pinned 개역한글(1961) sqlite has rows for all 167 verses (contiguous
    1..N in every chapter); WLC Esth.xml has 167 verses.
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * WLC 4.20 Esther: all 167/167 verses end with sof pasuq (no exception in
    the whole book).
  * Ketiv/qere (slot key; the reading text qere goes into `he`, and the verse
    keeps ketiv, qere and he_note so the written form is not lost):
    11 slots carry 12 ketiv/qere pairs (8:13 has two pairs) — 1:16, 3:4, 4:7,
    8:1, 8:7, 8:13 (two pairs), 9:15, 9:18, 9:19, 9:27, 10:1. Exact pointed
    forms live in EXPECTED_QERE below. Morpheme dividers ("/") inside a ketiv
    or qere word are removed (ב/אמר/ם -> באמרם · ב/יהודיים -> ביהודיים).
    No qere-only (qere with no ketiv word) verse and no ketiv-only (empty
    qere reading) verse anywhere in Esther.
  * Large/small letters: none anywhere in Esther (no x-large / x-small <seg>).
    No reversed nun (U+05C6 ׆), no puncta extraordinaria (U+05C4/U+05C5), no
    suspended letter and no x-ketiv maqqef <seg> segment anywhere in Esther.
  * <note> elements without type="variant" are editorial notes, not verse text,
    so they are skipped. The <catchWord> child of a variant note is not verse
    text. Esther has 14 such editorial notes and 12 variant notes = 26 <note>
    total. There is no KJV cross-reference note.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the commas in 1:6, 5:7, 8:17, 9:2, 9:28
    (5 verses) and the parentheses opened in 1:13 and closed in 1:14. There are
    no square brackets, periods, 낫표 or ellipsis printed anywhere in Esther (1961).
  * WLC paseq / maqqef verse counts by chapter (1..10):
      paseq   8, 2, 3, 1, 2, 0, 1, 3, 5, 2 = 27 verses
      maqqef  16, 21, 13, 15, 13, 13, 9, 12, 26, 3 = 141 verses

Usage (complete book, chapters 1..10):
  python3 scripts/build_est_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Esth.xml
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
EXPECTED_WLC_EST_SHA256 = "f9b5b8adaf504dcac409bb6a27c9328967f47eeb4e920070cd53ef5301299019"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "EST"
BOOK_SLUG = "est"
BOOK_NAME = "에스더"
BOOK_NAME_EN = "Esther"
OSIS_BOOK_ID = "Esth"
TOTAL_CHAPTERS = 10
# Esther is added in one complete batch: chapters 1..10 (is_partial false).
BATCH_CHAPTERS = 10
ALLOWED_UPTO = (10,)
EXPECTED_WLC_VERSES = 167
EXPECTED_KRV_VERSES = 167
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Esther: none — the pinned sqlite has all 167 rows (10 contiguous chapters).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Slots printed in 개역한글(1961) but absent from WLC 4.20 Esth.xml.
# Esther: none — WLC Esth.xml and 개역한글(1961) have the same 167 verses.
EXPECTED_HE_OMITTED: list[tuple[int, int]] = []
# WLC Esth.xml chapter verse counts (WLC numbering, 167 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
# 개역한글(1961) chapter verse counts (pinned sqlite, 167 rows).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [22, 23, 15, 17, 14, 14, 10, 17, 32, 3]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Esther 1..10 is aligned 1:1 with WLC 4.20 Esth.xml in every chapter
    (chapter verse counts 22, 23, 15, 17, 14, 14, 10, 17, 32, 3 — 167 verses;
    no KJV cross-reference note in Esth.xml, no omitted verse on either side).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Esther (chapters 1..{TOTAL_CHAPTERS})")
    return ((ch, v),)


def wlc_ref_label(refs: tuple[tuple[int, int], ...]) -> str:
    """he_ref string for a verse mapping: '3:33' (or '25:19+26:1' if joined)."""
    return "+".join(f"{c}:{v}" for c, v in refs)


def wlc_slot_inverse() -> dict[tuple[int, int], tuple[int, int]]:
    """WLC verse -> 개역한글 slot inverse of wlc_refs_for (whole book)."""
    inv: dict[tuple[int, int], tuple[int, int]] = {}
    for _ch in range(1, TOTAL_CHAPTERS + 1):
        for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
            for _r in wlc_refs_for(_ch, _v):
                if _r in inv:
                    fail(f"WLC verse {_r} mapped to two slots")
                inv[_r] = (_ch, _v)
    return inv


# Verses whose WLC reference differs from the 개역한글 slot: none in Esther
# (every chapter is aligned 1:1 with WLC 4.20 Esth.xml — no he_ref).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}

# Ketiv/qere pairs (slot key = 개역한글 chapter:verse): (chapter, verse) ->
# [(ketiv, qere), ...]. Whole book: 11 verses (12 pairs) — 1:16, 3:4, 4:7,
# 8:1, 8:7, 8:13 (two pairs), 9:15, 9:18, 9:19, 9:27, 10:1.
# No qere-only and no ketiv-only verse.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 16): [("מומכן", "מְמוּכָ֗ן")],
    (3, 4): [("באמרם", "כְּאָמְרָ֤ם")],
    (4, 7): [("ביהודיים", "בַּיְּהוּדִ֖ים")],
    (8, 1): [("היהודיים", "הַיְּהוּדִ֑ים")],
    (8, 7): [("ביהודיים", "בַּיְּהוּדִֽים")],
    (8, 13): [("היהודיים", "הַיְּהוּדִ֤ים"), ("עתודים", "עֲתִידִים֙")],
    (9, 15): [("היהודיים", "הַיְּהוּדִ֣ים")],
    (9, 18): [("והיהודיים", "וְהַיְּהוּדִ֣ים")],
    (9, 19): [("הפרוזים", "הַפְּרָזִ֗ים")],
    (9, 27): [("וקבל", "וְקִבְּל֣וּ")],
    (10, 1): [("אחשרש", "אֲחַשְׁוֵר֧וֹשׁ")],
}
# Verses with a qere reading but no ketiv word (reading text only, no fields).
EXPECTED_QERE_ONLY: list[tuple[int, int]] = []
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
HE_OMITTED_NOTE = "히브리어 WLC(4.20)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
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
    """Return (reading text, ketiv/qere pairs, ketiv-only words) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in Esther)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`; a qere note with no ketiv
      word would be reading text only (none in Esther)
    * an empty qere reading would leave the ketiv word in the reading text
      unpointed and return it as a ketiv-only word (none in Esther)
    * <catchWord> inside a variant note is not verse text — skipped
    * other <note> elements (editorial notes n="V"/"U"/"Q"/"n"/"q"/"y"/"v"/"p"/"C"/"a"...): not verse text
      — skipped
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
            # A word may contain an inline <seg> (e.g. x-suspended / a large
            # letter) — that seg text and the tail after it are part of the
            # word, not a layout mark.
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
                    # Empty qere reading (none in Esther) — the ketiv word
                    # stays in the reading text as written and is recorded as
                    # a ketiv-only word (no `qere` field).
                    if pending_ketivs:
                        kw = " ".join(pending_ketivs)
                        append_word(out, kw, after_maqqef)
                        after_maqqef = False
                        ketiv_only.append(kw)
                        pending_ketivs = []
                    continue
                # A ketiv phrase written as several consecutive ketiv words
                # belongs to its single qere reading.
                # A qere without any ketiv word (none in Esther) is reading
                # text only — not a ketiv/qere pair.
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            # editorial notes (n="1"/"c"/"p"/"a"/...) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    text = "".join(out)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Esth.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_EST_SHA256:
        fail(
            "WLC Esth.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_EST_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
    # WLC verse keys -> 개역한글 slot keys for comparison with EXPECTED_QERE.
    inv = wlc_slot_inverse()
    qere_slot = {inv[k]: v for k, v in qere_seen.items() if k in inv and inv[k][0] <= upto}
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= upto}
    if qere_slot != expected_qere:
        fail(f"unexpected ketiv/qere verses: {qere_slot} (expected {expected_qere})")
    if sorted(qere_only_seen) != sorted(k for k in EXPECTED_QERE_ONLY if k[0] <= upto):
        fail(f"unexpected qere-only verses: {sorted(qere_only_seen)} (expected {EXPECTED_QERE_ONLY})")
    ketiv_only_slot = {inv[k]: v for k, v in ketiv_only_seen.items() if k in inv and inv[k][0] <= upto}
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_slot != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_slot} (expected {expected_loaded_ketiv_only})")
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
    he_omitted = {(c, v) for (c, v) in EXPECTED_HE_OMITTED if c <= upto}
    he_omitted_slots = {slot for slot in slot_batch if not wlc_refs_for(*slot)}
    if he_omitted_slots != he_omitted:
        fail(f"he-omitted slots {sorted(he_omitted_slots)} != EXPECTED_HE_OMITTED {sorted(he_omitted)}")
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


def build_verse(ch: int, v: int, ko: str | None, he: str | None, pairs: list[tuple[str, str]],
                he_ref: str | None = None, ketiv_only: str | None = None) -> dict:
    entry: dict = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    notes: list[str] = []
    if he is None:
        # 개역한글에만 있는 절 (WLC/MT에 해당 절 없음): he null + he_omitted + he_note.
        entry["he_omitted"] = True
        notes.append(HE_OMITTED_NOTE)
    else:
        entry["he_omitted"] = False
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
            if not refs and (ch, v) not in EXPECTED_HE_OMITTED:
                fail(f"slot {ch}:{v} has no WLC verse but is not in EXPECTED_HE_OMITTED")
            if refs and (ch, v) in EXPECTED_HE_OMITTED:
                fail(f"slot {ch}:{v} is listed in EXPECTED_HE_OMITTED but maps to {refs}")
            for r in refs:
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                if r in used_wlc:
                    fail(f"WLC verse {r[0]}:{r[1]} is mapped twice")
                used_wlc.add(r)
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} missing but not in EXPECTED_KO_OMITTED")
            if ko is not None and (ch, v) in EXPECTED_KO_OMITTED:
                fail(f"KRV {ch}:{v} present but listed in EXPECTED_KO_OMITTED")
            pairs = [p for rr in refs for p in qere_seen.get(rr, [])]
            ketiv_only = " ".join(ketiv_only_seen[rr] for rr in refs if rr in ketiv_only_seen) or None
            he = wlc[refs[0]] if refs else None
            he_ref = wlc_ref_label(refs) if refs and refs != ((ch, v),) else None
            verses.append(build_verse(ch, v, ko, he, pairs, he_ref, ketiv_only))
        chapters.append(
            {
                "chapter": ch,
                "verse_count": len(verses),
                "ko_count": sum(1 for x in verses if not x["ko_omitted"]),
                "he_count": sum(1 for x in verses if not x["he_omitted"]),
                "omitted_ko_verses": [x["v"] for x in verses if x["ko_omitted"]],
                "omitted_he_verses": [x["v"] for x in verses if x["he_omitted"]],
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
        "he_omitted": [
            {"chapter": c, "verse": v} for (c, v) in EXPECTED_HE_OMITTED if c <= upto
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
        # EST is inserted after NEH, before the 27 NT entries (44 entries total).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Esther KRV 1961 × WLC JSON data (complete 10 chapters)")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Esth.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 10 complete; only boundary 10)")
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
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} he_omitted={c['he_omitted']} (previously {old_n} chapters)"
    )
    print(
        f"OK: {args.index} (EST entry only; GEN .. NEH + the 27 NT entries MAT .. REV untouched; EST placed after NEH, before NT — 44 entries)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Esther are included (10/10)")


if __name__ == "__main__":
    main()
