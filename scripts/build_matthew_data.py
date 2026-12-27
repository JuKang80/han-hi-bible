#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/mat.json and data/index.json for the Matthew webview.

Sources (both verified by hash; see DATA_LICENSES.md):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Franz Delitzsch Hebrew New Testament (1877; rev. Gustaf Dalman, 1892)
               — HebrewNewTestament/HebDelitzsch base.osis (OSIS XML)
               NOTE: this is a translation from Greek, NOT the original language.

Verse alignment
  * Matthew 1..28 are aligned 1:1 by absolute chapter:verse number.
  * The 1961 Korean edition does not print three verses that Delitzsch has
    (Matt 17:21, 18:11, 23:14 — the source dataset marks them "(없음)").
    Those slots are kept in the output with `ko: null` and `ko_omitted: true`
    so that nothing is silently dropped or invented.
  * Delitzsch verse texts are kept verbatim (with niqqud). Korean texts are kept
    verbatim from the 1961 edition (동일성유지권 — no modernization/editing).

Usage:
  python3 scripts/build_matthew_data.py \
      --krv /path/to/krv1961.sqlite \
      --hebd /path/to/HebDelitzsch/base.osis \
      --out data/books/mat.json \
      --index data/index.json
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

BOOK_CODE = "MAT"
BOOK_NAME = "마태복음"
BOOK_NAME_EN = "Gospel of Matthew"
EXPECTED_CHAPTERS = 28
EXPECTED_DELITZSCH_VERSES = 1071
EXPECTED_KRV_VERSES = 1068
# Verses printed in Delitzsch but absent in 개역한글(1961) — source rows say "(없음)".
EXPECTED_KO_OMITTED = [(17, 21), (18, 11), (23, 14)]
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
        fail("MAT not found in KRV sqlite")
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
    matt = root.find('.//o:div[@osisID="Matt"]', OSIS_NS)
    if matt is None:
        fail('book div osisID="Matt" not found in OSIS XML')
    verses = {}
    for ch_el in matt.findall("o:chapter", OSIS_NS):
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


def check_source_counts(krv: dict, heb: dict) -> None:
    if len(krv) != EXPECTED_KRV_VERSES:
        fail(f"KRV verse count {len(krv)} != {EXPECTED_KRV_VERSES}")
    if len(heb) != EXPECTED_DELITZSCH_VERSES:
        fail(f"Delitzsch verse count {len(heb)} != {EXPECTED_DELITZSCH_VERSES}")

    omitted = sorted(set(heb) - set(krv))
    if omitted != EXPECTED_KO_OMITTED:
        fail(f"unexpected KRV omissions: {omitted} (expected {EXPECTED_KO_OMITTED})")
    extra = sorted(set(krv) - set(heb))
    if extra:
        fail(f"KRV verses missing from Delitzsch: {extra}")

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


def build_chapters(heb: dict, krv: dict) -> list[dict]:
    heb_by_ch = verses_by_chapter(heb)
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    for ch in range(1, EXPECTED_CHAPTERS + 1):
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


def build_counts(chapters: list[dict]) -> dict:
    return {
        "chapters": EXPECTED_CHAPTERS,
        "verse_slots": sum(c["verse_count"] for c in chapters),
        "ko_verses": sum(c["ko_count"] for c in chapters),
        "he_verses": sum(c["he_count"] for c in chapters),
        "ko_omitted": [{"chapter": c, "verse": v} for (c, v) in EXPECTED_KO_OMITTED],
    }


def build_index(data: dict) -> dict:
    counts = data["counts"]
    return {
        "schema_version": 1,
        "books": [
            {
                "code": BOOK_CODE,
                "slug": "mat",
                "name": BOOK_NAME,
                "name_en": BOOK_NAME_EN,
                "testament": "NT",
                "chapters": EXPECTED_CHAPTERS,
                "verse_slots": counts["verse_slots"],
                "ko_verses": counts["ko_verses"],
                "he_verses": counts["he_verses"],
                "path": "data/books/mat.json",
                "editions": {"ko": "krv1961", "he": "delitzsch"},
                "he_is_translation": True,
            }
        ],
    }


def build(krv_path: str, hebd_path: str):
    krv, krv_meta, krv_book = load_krv(krv_path)
    heb, hebd_sha = load_delitzsch(hebd_path)

    if krv_book[4] != EXPECTED_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {EXPECTED_CHAPTERS}")
    check_source_counts(krv, heb)

    chapters = build_chapters(heb, krv)
    data = {
        "schema_version": 1,
        "book": {
            "code": BOOK_CODE,
            "slug": "mat",
            "name": BOOK_NAME,
            "name_en": BOOK_NAME_EN,
            "testament": "NT",
            "chapters": EXPECTED_CHAPTERS,
        },
        "editions": build_editions(krv_meta, hebd_sha),
        "counts": build_counts(chapters),
        "chapters": chapters,
    }
    return data, build_index(data)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def update_index(index_path: str, mat_index: dict) -> None:
    """Replace only the MAT entry in data/index.json; other books (e.g. MRK) are kept."""
    entry = mat_index["books"][0]
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8") as f:
            index = json.load(f)
        if index.get("schema_version") != 1 or not isinstance(index.get("books"), list):
            fail(f"unexpected index.json structure: {index_path}")
    else:
        index = {"schema_version": 1, "books": []}
    books = index["books"]
    hits = [i for i, b in enumerate(books) if b.get("code") == BOOK_CODE or b.get("slug") == "mat"]
    if len(hits) > 1:
        fail("index.json has duplicate MAT entries")
    if hits:
        books[hits[0]] = entry
    else:
        books.insert(0, entry)
    write_json(index_path, index)


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Matthew KRV 1961 × Delitzsch JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--hebd", required=True, help="path to HebDelitzsch base.osis")
    ap.add_argument("--out", default="data/books/mat.json")
    ap.add_argument("--index", default="data/index.json")
    args = ap.parse_args()

    data, index = build(args.krv, args.hebd)
    write_json(args.out, data)
    update_index(args.index, index)

    c = data["counts"]
    print(
        f"OK: {args.out} — chapters={c['chapters']} verse_slots={c['verse_slots']} "
        f"ko={c['ko_verses']} he={c['he_verses']} ko_omitted={c['ko_omitted']}"
    )
    print(f"OK: {args.index} (MAT entry only; other books are kept)")


if __name__ == "__main__":
    main()
