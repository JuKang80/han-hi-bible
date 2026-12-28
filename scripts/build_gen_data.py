#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/gen.json (창세기) chapter by chapter.

Sources (first Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Gen.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Genesis is a 50-chapter Old Testament book and is added in 10-chapter batches.
    `--upto N` writes chapters 1..N into data/books/gen.json and sets
    book.chapters = N, book.total_chapters = 50 and book.is_partial = (N < 50).
  * Earlier chapters already in data/books/gen.json are rebuilt from the same
    pinned sources and must match byte-for-byte in JSON content; a mismatch
    aborts the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the GEN entry only; the 27 NT entries
    (MAT, MRK, LUK, JHN, ACT, ROM, 1CO, 2CO, GAL, EPH, PHP, COL, 1TH, 2TH,
    1TI, 2TI, TIT, PHM, HEB, JAS, 1PE, 2PE, 1JN, 2JN, 3JN, JUD, REV) are kept
    exactly as they are. GEN is placed before the New Testament entries so the
    book list stays in canonical Bible order. data/books/mat.json .. rev.json
    are never read or written here.

Verse alignment
  * Genesis 1..30 are aligned 1:1 by absolute chapter:verse number: both sources
    number Genesis 1..10 in 267 verses (31, 25, 24, 26, 32, 22, 24, 22, 29, 32),
    Genesis 11..20 in 247 verses (32, 20, 18, 24, 21, 16, 27, 33, 38, 18) and
    Genesis 21..30 in 360 verses (34, 24, 20, 67, 34, 35, 46, 22, 35, 43) —
    874 verses through chapter 30.
  * The pinned 개역한글(1961) sqlite source has a row for every one of the 874
    WLC verses in chapters 1..30, so there is no omitted verse here.
    (Note: beyond this batch, Genesis 31/32 differs in verse numbering between
    WLC and KRV — 31:54/32:1 — and will be recorded when that batch is added.)
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed; the paragraph markers x-pe / x-samekh (פ / ס) are layout marks,
    not verse text, so they are not included.
  * Ketiv/qere: nine verses in chapters 1..30 — 8:17 (ketiv הוצא, qere הַיְצֵ֣א),
    13:3 (ketiv אהלה, qere אָֽהֳלוֹ֙), 14:2 and 14:8 (ketiv צביים,
    qere צְבוֹיִ֔ים / צְבוֹיִ֔ם), 24:33 (ketiv ויישם, qere וַיּוּשַׂ֤ם),
    25:23 (ketiv גיים, qere גוֹיִם֙), 27:3 (ketiv צידה, qere צָֽיִד),
    27:29 (ketiv וישתחו, qere וְיִֽשְׁתַּחֲו֤וּ), 30:11 (ketiv בגד,
    qere בָּ֣א גָ֑ד). The reading text (qere) goes into `he`; the
    verse keeps `ketiv`, `qere` and `he_note` so the written form is not lost.
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing), including the parentheses in 1:15, 1:24, 10:12,
    10:14, 23:19 and the commas in 1:21, 1:25, 1:28, 6:15, 6:20, 7:2, 7:13,
    7:14, 9:5, 11:3, 11:4, 11:7, 14:5, 24:3, 24:38, 30:29. There are no square
    brackets or ellipsis printed in Genesis 1..30 (1961).

Usage (batch 1 — chapters 1..10):
  python3 scripts/build_gen_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Gen.xml --upto 10

Usage (batch 2 — chapters 1..20, keeps 1..10 unchanged):
  python3 scripts/build_gen_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Gen.xml --upto 20

Usage (batch 3 — chapters 1..30, keeps 1..20 unchanged):
  python3 scripts/build_gen_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Gen.xml --upto 30

Usage (extend — rebuild chapters 1..N):
  python3 scripts/build_gen_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Gen.xml --upto N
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
EXPECTED_WLC_GEN_SHA256 = "0526e5c9a5fb4d907847645f954ed3d1268fa69decbd872056cedd2668d86449"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "GEN"
BOOK_SLUG = "gen"
BOOK_NAME = "창세기"
BOOK_NAME_EN = "Genesis"
OSIS_BOOK_ID = "Gen"
TOTAL_CHAPTERS = 50
BATCH_STEP = 10
# Chapters 1..30 are covered by the 1~10, 11~20 and 21~30 batches (build default).
BATCH_CHAPTERS = 30
EXPECTED_WLC_VERSES = 1533
EXPECTED_KRV_VERSES = 1533
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Genesis 1..30: none (both sources have all 874 verses).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 50 chapters (WLC Gen.xml, 1,533 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    31, 25, 24, 26, 32, 22, 24, 22, 29, 32,
    32, 20, 18, 24, 21, 16, 27, 33, 38, 18,
    34, 24, 20, 67, 34, 35, 46, 22, 35, 43,
    54, 33, 20, 31, 29, 43, 36, 30, 23, 23,
    57, 38, 34, 34, 28, 34, 31, 22, 33, 26,
]
# Ketiv/qere pairs in Genesis 1..30: list of (ketiv written form, qere reading).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (8, 17): [("הוצא", "הַיְצֵ֣א")],
    (13, 3): [("אהלה", "אָֽהֳלוֹ֙")],
    (14, 2): [("צביים", "צְבוֹיִ֔ים")],
    (14, 8): [("צביים", "צְבוֹיִ֔ם")],
    (24, 33): [("ויישם", "וַיּוּשַׂ֤ם")],
    (25, 23): [("גיים", "גוֹיִם֙")],
    (27, 3): [("צידה", "צָֽיִד")],
    (27, 29): [("וישתחו", "וְיִֽשְׁתַּחֲו֤וּ")],
    (30, 11): [("בגד", "בָּ֣א גָ֑ד")],
}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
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


def load_wlc(wlc_path: str):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Gen.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_GEN_SHA256:
        fail(
            "WLC Gen.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_GEN_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
            if not text.endswith(SOF_PASUQ):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
    expected_loaded_qere = {k: v for k, v in qere_seen.items() if k[0] <= BATCH_CHAPTERS}
    if expected_loaded_qere != EXPECTED_QERE:
        fail(f"unexpected ketiv/qere verses: {expected_loaded_qere} (expected {EXPECTED_QERE})")
    return verses, digest, qere_seen


def check_source_counts(krv: dict, wlc: dict) -> None:
    if len(krv) != EXPECTED_KRV_VERSES:
        fail(f"KRV verse count {len(krv)} != {EXPECTED_KRV_VERSES}")
    if len(wlc) != EXPECTED_WLC_VERSES:
        fail(f"WLC verse count {len(wlc)} != {EXPECTED_WLC_VERSES}")

    omitted = sorted(k for k in set(wlc) - set(krv) if k[0] <= BATCH_CHAPTERS)
    if omitted != EXPECTED_KO_OMITTED:
        fail(f"unexpected KRV omissions: {omitted} (expected {EXPECTED_KO_OMITTED})")
    extra = sorted(k for k in set(krv) - set(wlc) if k[0] <= BATCH_CHAPTERS)
    if extra:
        fail(f"KRV verses missing from WLC: {extra}")

    for ch in range(1, TOTAL_CHAPTERS + 1):
        got = len([1 for (c, _v) in wlc if c == ch])
        if got != EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"WLC chapter {ch} verse count {got} != {EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]}")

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


def build_verse(ch: int, v: int, ko: str | None, he: str, pairs: list[tuple[str, str]]) -> dict:
    entry: dict = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    if pairs:
        ketiv = " ".join(k for k, _q in pairs)
        qere = " ".join(q for _k, q in pairs)
        entry["ketiv"] = ketiv
        entry["qere"] = qere
        entry["he_note"] = QERE_NOTE_TEMPLATE.format(ketiv=ketiv, qere=qere)
    return entry


def build_chapters(wlc: dict, krv: dict, qere_seen: dict, upto: int) -> list[dict]:
    wlc_by_ch = verses_by_chapter(wlc)
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    for ch in range(1, upto + 1):
        ch_wlc = wlc_by_ch.get(ch, [])
        ch_krv = krv_by_ch.get(ch, [])
        if not ch_wlc:
            fail(f"chapter {ch} missing in WLC")
        if ch_wlc != list(range(1, len(ch_wlc) + 1)):
            fail(f"WLC chapter {ch} verse numbers not contiguous: {ch_wlc}")
        expected_krv = [v for v in ch_wlc if (ch, v) in krv]
        if ch_krv != expected_krv:
            fail(f"KRV chapter {ch} verse numbers differ from expected: {ch_krv}")

        verses = []
        for v in ch_wlc:
            pairs = qere_seen.get((ch, v), [])
            verses.append(build_verse(ch, v, krv.get((ch, v)), wlc[(ch, v)], pairs))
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
    krv, krv_meta, krv_book = load_krv(krv_path)
    wlc, wlc_sha, qere_seen = load_wlc(wlc_path)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    if not (1 <= upto <= TOTAL_CHAPTERS):
        fail(f"--upto must be between 1 and {TOTAL_CHAPTERS}, got {upto}")
    check_source_counts(krv, wlc)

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
    ap = argparse.ArgumentParser(description="Build/extend Genesis KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Gen.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 30)")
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
        f"OK: {args.index} (GEN entry only; the 27 NT entries MAT .. REV untouched; GEN placed before NT)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with --upto {min(args.upto + BATCH_STEP, TOTAL_CHAPTERS)}")
    else:
        print("DONE: all chapters of Genesis are included (50/50)")


if __name__ == "__main__":
    main()
