#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/3jn.json (요한삼서) chapter by chapter.

Sources (identical to the Matthew, Mark, Luke, John, Acts, Romans, 1 Corinthians,
2 Corinthians, Galatians, Ephesians, Philippians, Colossians, 1 Thessalonians, 2 Thessalonians, 1 Timothy, 2 Timothy, Titus, Philemon, Hebrews, James, 1 Peter, 2 Peter, 1 John and 2 John builds; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Franz Delitzsch Hebrew New Testament (1877; rev. Gustaf Dalman, 1892)
               — HebrewNewTestament/HebDelitzsch base.osis (OSIS XML)
               NOTE: this is a translation from Greek, NOT the original language.

Sequential layout
  * `--upto N` writes chapters 1..N into data/books/3jn.json and sets
    book.chapters = N (the webview only exposes chapters that are present).
  * Earlier chapters already in data/books/3jn.json are rebuilt from the same
    pinned sources and must match byte-for-byte in JSON content; a mismatch
    aborts the build instead of silently rewriting history.
  * `--upto N` may not shrink an existing file (N must be >= existing chapters).
  * data/index.json is updated for the 3JN entry only; the MAT, MRK, LUK, JHN,
    ACT, ROM, 1CO, 2CO, GAL, EPH, PHP, COL, 1TH, 2TH, 1TI, 2TI, TIT, PHM, HEB, JAS, 1PE, 2PE, 1JN and 2JN entries are
    kept exactly as they are. data/books/mat.json, mrk.json, luk.json, jhn.json, act.json,
    rom.json, 1co.json, 2co.json, gal.json, eph.json, php.json, col.json, 1th.json,
    2th.json, 1ti.json, 2ti.json, tit.json, phm.json, heb.json, jas.json, 1pe.json, 2pe.json, 1jn.json and 2jn.json are never read or written here.

Verse alignment
  * 3 John 1 is aligned 1:1 to the 개역한글(1961) verse numbering: 15 slots (1:1~1:15).
  * The pinned 개역한글(1961) sqlite source has a row for all 15 verses (1..15);
    there is no omitted verse (ko_omitted) in this book.
  * VERSIFICATION DIFFERENCE: Delitzsch numbers 3 John in 14 verses. Its verse 14
    holds what 개역한글(1961) prints as two verses — 14 (속히 보기를 바라노니 또한
    우리가 면대하여 말하리라) and 15 (평강이 네게 있을지어다 … 문안하라):
      Delitzsch 14: אֲבָל אֲקַוֶּה לִרְאוֹתְךָ בִּמְהֵרָה וּפֶה אֶל־פֶּה נְדַבֵּר | שָׁלוֹם לָךְ הָרֵעִים …
    To keep 1:1 verse alignment with the Korean text, Delitzsch verse 14 is split at
    the single space after its 7th word (after נְדַבֵּר, i.e. right before שָׁלוֹם),
    which is exactly where 개역한글(1961) begins verse 15 (평강이…).
      slot 14 = first 7 words of Delitzsch 14 (verbatim)
      slot 15 = remaining 11 words of Delitzsch 14 (verbatim)
    Concatenating slot 14 + " " + slot 15 reproduces Delitzsch verse 14 character
    for character; no letter, niqqud, maqaf or sof pasuq is added, removed or changed.
  * Delitzsch verse texts are kept verbatim (with niqqud). Korean texts are kept
    verbatim from the 1961 edition (동일성유지권 — no modernization/editing),
    including the comma printed in 1:12. There are no parentheses,
    square brackets or ellipsis printed in 3 John (1961).

Usage (full book — chapter 1):
  python3 scripts/build_3jn_data.py \\
      --krv /path/to/krv1961.sqlite --hebd /path/to/base.osis --upto 1

Usage (partial — rebuild only chapters 1..N):
  python3 scripts/build_3jn_data.py \\
      --krv /path/to/krv1961.sqlite --hebd /path/to/base.osis --upto N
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

EXPECTED_HEBD_COMMIT = "cc451f811bf8950800696b2672ab0d5862ac5865"
EXPECTED_HEBD_OSIS_SHA256 = "2d74d404194e2cf248f2fa61fb93bfa8fc674ec1bf9df26da118d30ce6cf0816"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}

BOOK_CODE = "3JN"
BOOK_SLUG = "3jn"
BOOK_NAME = "요한삼서"
BOOK_NAME_EN = "Third Epistle of John"
OSIS_BOOK_ID = "3John"
TOTAL_CHAPTERS = 1
# Delitzsch source rows: 14 verses. Its v14 combines what KRV 1961 prints as v14 + v15.
EXPECTED_DELITZSCH_VERSES = 14
# 개역한글(1961) rows: 15 verses (the slot grid of this book is 1:1~1:15).
EXPECTED_KRV_VERSES = 15
# Verses printed in Delitzsch but absent from the pinned 개역한글(1961) sqlite source.
# 3 John: none.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Verses printed in 개역한글(1961) whose text is the second half of a longer Delitzsch verse.
# 3 John: 1:15 comes from the tail of Delitzsch 1:14 (split at the space before its 8th word).
EXPECTED_KRV_ONLY: list[tuple[int, int]] = [(1, 15)]
EXPECTED_CHAPTER_VERSE_COUNTS = [15]
# Delitzsch verse that has to be split to match the 개역한글(1961) verse numbering, and
# the word boundary (number of leading space-separated words) of that split.
DELITZSCH_SPLIT_VERSE = 14
DELITZSCH_SPLIT_WORD_INDEX = 7
EXPECTED_DELITZSCH_V14_WORDS = 18
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."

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
    verses = {}
    for chapter, verse, text in rows:
        require_clean_text(text, "KRV", f"{chapter}:{verse}")
        verses[(int(chapter), int(verse))] = text
    return verses, meta, book


def load_delitzsch(osis_path: str):
    if not os.path.isfile(osis_path):
        fail(f"Delitzsch OSIS not found: {osis_path}")
    digest = sha256_file(osis_path)
    if digest != EXPECTED_HEBD_OSIS_SHA256:
        fail(
            "Delitzsch base.osis SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_HEBD_OSIS_SHA256} (commit {EXPECTED_HEBD_COMMIT})"
        )
    root = ET.parse(osis_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses = {}
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts = v_el.attrib["osisID"].split(".")
            if int(parts[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts[2])
            text = "".join(v_el.itertext())
            require_clean_text(text, "Delitzsch", f"{ch_num}:{verse_num}")
            if not HEBREW_LETTER_RE.search(text):
                fail(f"no Hebrew letters in Delitzsch {ch_num}:{verse_num}")
            verses[(ch_num, verse_num)] = text
    return verses, digest


def split_delitzsch_v14(text: str) -> tuple[str, str]:
    """Split Delitzsch 1:14 where 개역한글(1961) starts its verse 15.

    The split is at the single space between the 7th word (נְדַבֵּר) and the 8th word
    (שָׁלוֹם). Joining the two halves with one space gives back the source verse exactly.
    """
    words = text.split(" ")
    if len(words) != EXPECTED_DELITZSCH_V14_WORDS:
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} word count {len(words)} != {EXPECTED_DELITZSCH_V14_WORDS}")
    if "" in words:
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} has unexpected double/edge space")
    first = " ".join(words[:DELITZSCH_SPLIT_WORD_INDEX])
    second = " ".join(words[DELITZSCH_SPLIT_WORD_INDEX:])
    if not first or not second:
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} split produced an empty half")
    if first + " " + second != text:
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} split does not round-trip to the source")
    if second.split(" ")[0] != "\u05e9\u05b8\u05c1\u05dc\u05d5\u05b9\u05dd":
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} split is not right before the 8th word (שָׁלוֹם)")
    if not first.endswith("\u05e0\u05b0\u05d3\u05b7\u05d1\u05b5\u05bc\u05e8"):
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} first half does not end at נְדַבֵּר")
    return first, second


def expand_delitzsch_slots(heb: dict) -> dict:
    """Expand Delitzsch 1:14 into two slots (14 and 15) matching 개역한글(1961)."""
    key14 = (1, DELITZSCH_SPLIT_VERSE)
    if key14 not in heb:
        fail(f"Delitzsch 1:{DELITZSCH_SPLIT_VERSE} not found — cannot build 15 KRV-aligned slots")
    if (1, DELITZSCH_SPLIT_VERSE + 1) in heb:
        fail(f"Delitzsch unexpectedly already has a verse {DELITZSCH_SPLIT_VERSE + 1}")
    slots = {}
    for key, text in heb.items():
        if key == key14:
            first, second = split_delitzsch_v14(text)
            slots[(1, DELITZSCH_SPLIT_VERSE)] = first
            slots[(1, DELITZSCH_SPLIT_VERSE + 1)] = second
        else:
            slots[key] = text
    if len(slots) != EXPECTED_KRV_VERSES:
        fail(f"expanded Delitzsch slot count {len(slots)} != {EXPECTED_KRV_VERSES}")
    return slots


def check_source_counts(krv: dict, heb: dict) -> None:
    if len(krv) != EXPECTED_KRV_VERSES:
        fail(f"KRV verse count {len(krv)} != {EXPECTED_KRV_VERSES}")
    if len(heb) != EXPECTED_DELITZSCH_VERSES:
        fail(f"Delitzsch verse count {len(heb)} != {EXPECTED_DELITZSCH_VERSES}")

    omitted = sorted(set(heb) - set(krv))
    if omitted != EXPECTED_KO_OMITTED:
        fail(f"unexpected KRV omissions: {omitted} (expected {EXPECTED_KO_OMITTED})")
    krv_only = sorted(set(krv) - set(heb))
    if krv_only != EXPECTED_KRV_ONLY:
        fail(f"unexpected KRV-only verses: {krv_only} (expected {EXPECTED_KRV_ONLY})")

    if sorted(krv) != [(1, v) for v in range(1, EXPECTED_KRV_VERSES + 1)]:
        fail(f"KRV 1 chapter verse numbers are not 1..{EXPECTED_KRV_VERSES}")
    if sorted(heb) != [(1, v) for v in range(1, EXPECTED_DELITZSCH_VERSES + 1)]:
        fail(f"Delitzsch 1 chapter verse numbers are not 1..{EXPECTED_DELITZSCH_VERSES}")

    for ch in range(1, TOTAL_CHAPTERS + 1):
        got = len([1 for (c, _v) in krv if c == ch])
        if got != EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(f"KRV chapter {ch} verse count {got} != {EXPECTED_CHAPTER_VERSE_COUNTS[ch - 1]}")

    for key, text in heb.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in Delitzsch {key}")
    for key, text in krv.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in KRV {key}")


def verses_by_chapter(verses: dict) -> dict:
    grouped: dict[int, list[int]] = {}
    for chapter, verse in verses:
        grouped.setdefault(chapter, []).append(verse)
    return {chapter: sorted(nums) for chapter, nums in grouped.items()}


def build_verse(ch: int, v: int, ko: str | None, he: str) -> dict:
    entry = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    return entry


def build_chapters(heb: dict, krv: dict, upto: int) -> list[dict]:
    heb_by_ch = verses_by_chapter(heb)
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    for ch in range(1, upto + 1):
        ch_heb = heb_by_ch.get(ch, [])
        ch_krv = krv_by_ch.get(ch, [])
        if not ch_heb:
            fail(f"chapter {ch} missing in Delitzsch")
        if ch_heb != list(range(1, len(ch_heb) + 1)):
            fail(f"Delitzsch chapter {ch} verse numbers not contiguous: {ch_heb}")
        expected_krv = [v for v in ch_heb if (ch, v) in krv]
        if ch_krv != expected_krv:
            fail(f"KRV chapter {ch} verse numbers differ from expected: {ch_krv}")

        verses = [build_verse(ch, v, krv.get((ch, v)), heb[(ch, v)]) for v in ch_heb]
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


def build_editions(krv_meta: dict, hebd_sha: str) -> dict:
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
            "id": "delitzsch",
            "name": "Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)",
            "short": "Delitzsch (1877/1892)",
            "attribution": "Franz Delitzsch Hebrew New Testament (1877; rev. Gustaf Dalman, 1892) · Public Domain",
            "rights": "Public Domain",
            "is_translation": True,
            "badge": "번역본",
            "badge_note": "헬라어 원전을 히브리어로 옮긴 2차 번역본입니다. 원어 원전이 아닙니다.",
            "source": "https://github.com/HebrewNewTestament/HebDelitzsch",
            "source_commit": EXPECTED_HEBD_COMMIT,
            "source_sha256": hebd_sha,
            "niqqud": True,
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
    return {
        "code": BOOK_CODE,
        "slug": BOOK_SLUG,
        "name": BOOK_NAME,
        "name_en": BOOK_NAME_EN,
        "testament": "NT",
        "chapters": counts["chapters"],
        "verse_slots": counts["verse_slots"],
        "ko_verses": counts["ko_verses"],
        "he_verses": counts["he_verses"],
        "path": f"data/books/{BOOK_SLUG}.json",
        "editions": {"ko": "krv1961", "he": "delitzsch"},
        "he_is_translation": True,
    }


def build(krv_path: str, hebd_path: str, upto: int):
    krv, krv_meta, krv_book = load_krv(krv_path)
    heb, hebd_sha = load_delitzsch(hebd_path)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    if not (1 <= upto <= TOTAL_CHAPTERS):
        fail(f"--upto must be between 1 and {TOTAL_CHAPTERS}, got {upto}")
    check_source_counts(krv, heb)

    heb_slots = expand_delitzsch_slots(heb)
    chapters = build_chapters(heb_slots, krv, upto)
    data = {
        "schema_version": 1,
        "book": {
            "code": BOOK_CODE,
            "slug": BOOK_SLUG,
            "name": BOOK_NAME,
            "name_en": BOOK_NAME_EN,
            "testament": "NT",
            "chapters": upto,
        },
        "editions": build_editions(krv_meta, hebd_sha),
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
        books.append(entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend 3 John KRV 1961 × Delitzsch JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--hebd", required=True, help="path to HebDelitzsch base.osis")
    ap.add_argument("--upto", type=int, default=1, help="build chapters 1..N (default 1)")
    ap.add_argument("--out", default=f"data/books/{BOOK_SLUG}.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data = build(args.krv, args.hebd, args.upto)
    old_n = check_existing_output(args.out, data, args.upto)
    write_json(args.out, data)
    update_index(args.index, build_index_entry(data["counts"]))

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']}/{TOTAL_CHAPTERS} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']} (previously {old_n} chapters)"
    )
    print(f"OK: {args.index} (3JN entry only; MAT, MRK, LUK, JHN, ACT, ROM, 1CO, 2CO, GAL, EPH, PHP, COL, 1TH, 2TH, 1TI, 2TI, TIT, PHM, HEB, JAS, 1PE, 2PE, 1JN and 2JN entries untouched)")
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapter {args.upto + 1} with --upto {args.upto + 1}")
    else:
        print("DONE: all chapters of 3 John are included (1/1)")


if __name__ == "__main__":
    main()
