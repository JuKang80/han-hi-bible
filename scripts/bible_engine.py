#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared build/verify engine for the 한·히 대조 성경 data files.

The per-book parameters (names, chapter verse counts, KRV↔WLC verse slot map,
ketiv/qere expectations, editorial punctuation stats …) live in books.json; this
module holds the single implementation of:

  * KRV 개역한글(1961) SQLite loading,
  * Delitzsch Hebrew New Testament (OSIS XML) loading,
  * Westminster Leningrad Codex (OSIS XML) parsing (niqqud, cantillation,
    ketiv/qere, maqqef/paseq/sof pasuq, KJV verse markers),
  * the KRV slot → WLC verse part mapping,
  * verse / chapter / counts / editions / index-entry construction,
  * JSON writing and index updating.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(SCRIPT_DIR, "books.json")

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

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
NIQQUD_RE = re.compile(r"[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]")

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
HE_OMITTED_NOTE = "히브리어 WLC(4.20)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = (
    "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — "
    "본문 칸에는 읽는 말(케레)을 실었습니다."
)
KETIV_ONLY_NOTE_TEMPLATE = (
    "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — "
    "본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."
)
VERSE_REF_NOTE_TEMPLATE = (
    "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — "
    "히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
)
MERGED_REF_NOTE_TEMPLATE = (
    "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — "
    "히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
)
SPLIT_REF_NOTE_TEMPLATE = (
    "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — "
    "WLC {wlc_ref} 한 절을 개역한글(1961)의 절 구분에 따라 두 절로 나누어 실었습니다({part})."
)
SPLIT_PART_LABELS = {"first": "앞부분", "second": "뒷부분"}


class EngineError(Exception):
    """Fatal build/source validation error."""


def fail(msg: str) -> None:
    raise EngineError(msg)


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


# --------------------------------------------------------------------------
# configuration
# --------------------------------------------------------------------------
def load_config(path: str = CONFIG_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    if cfg.get("schema_version") != 1 or not isinstance(cfg.get("books"), list):
        fail(f"unexpected books.json structure: {path}")
    return cfg


def get_book(cfg: dict, name: str) -> dict:
    """Look up a book by slug or code (case-insensitive)."""
    key = name.strip().lower()
    for book in cfg["books"]:
        if key in (book["slug"].lower(), book["code"].lower()):
            return book
    fail(f"unknown book {name!r} (use a slug/code from scripts/books.json)")


# --------------------------------------------------------------------------
# source loading
# --------------------------------------------------------------------------
def load_krv(sqlite_path: str, code: str):
    if not os.path.isfile(sqlite_path):
        fail(f"KRV sqlite not found: {sqlite_path}")
    con = sqlite3.connect(f"file:{sqlite_path}?mode=ro", uri=True)
    try:
        meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
        if meta.get("translation") != "성경전서 개역한글판(1961)":
            fail(f"unexpected KRV translation meta: {meta.get('translation')!r}")
        rows = con.execute(
            "SELECT chapter, verse, text FROM verses WHERE book_code = ? ORDER BY chapter, verse",
            (code,),
        ).fetchall()
        book = con.execute(
            "SELECT book_no, code, name, testament, chapter_count FROM books WHERE code = ?",
            (code,),
        ).fetchone()
    finally:
        con.close()
    if not book:
        fail(f"{code} not found in KRV sqlite")
    verses = {}
    for chapter, verse, text in rows:
        require_clean_text(text, "KRV", f"{chapter}:{verse}")
        verses[(int(chapter), int(verse))] = text
    return verses, meta, book


def append_word(out: list[str], word: str, after_maqqef: bool) -> None:
    if out and not after_maqqef and out[-1] != " " and not out[-1].endswith(" "):
        out.append(" ")
    out.append(word)


def parse_wlc_verse(v_el, keep_ketiv_maqqef: bool = False):
    """Return (reading text, ketiv/qere pairs, ketiv-only words, KJV-split parts).

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6
    * x-pe / x-samekh / x-suspended: layout marks, not verse text — skipped
    * a <seg subType="x-ketiv"> (maqqef between ketiv words) belongs to the ketiv
      word being read, not to the reading text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading and
      are joined with a space in `ketiv`
    * an empty qere reading leaves the ketiv word in the reading text as
      written and is returned as a ketiv-only word
    * a qere reading with no ketiv word is reading text only (qere-only)
    * <note>KJV:... markers split the verse text into `parts` (superscriptions
      and KJV verse boundaries inside one WLC verse); the marker itself is not
      verse text
    * other <note> elements (editorial notes) are not verse text — skipped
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
            # A word may contain an inline <seg> — that seg text and the tail
            # after it are part of the word, not a layout mark.
            word = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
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
            if el.attrib.get("subType") == "x-ketiv" and not keep_ketiv_maqqef:
                continue  # a maqqef between ketiv words belongs to the ketiv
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
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
                # editorial notes are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    flush_part()
    if not parts:
        fail(f"empty WLC verse text in {ref}")
    text = " ".join(parts)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only, parts


def load_wlc(wlc_path: str, book: dict, cfg: dict) -> dict:
    """Parse a WLC morphhb book XML and validate it against the pinned source."""
    name = book["osis_id"]
    if not os.path.isfile(wlc_path):
        fail(f"WLC {name}.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != book["wlc_sha256"]:
        fail(
            f"WLC {name}.xml SHA-256 mismatch: got {digest}, "
            f"expected {book['wlc_sha256']} (commit {cfg['sources']['wlc']['commit']})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{book["osis_id"]}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{book["osis_id"]}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    split_parts: dict[tuple[int, int], list[str]] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    no_sof_full = {tuple(x) for x in book.get("wlc_no_sof_full", [])}
    keep_ketiv_maqqef = bool(book.get("ketiv_maqqef_text"))
    for ch_el in div.findall("o:chapter", OSIS_NS):
        ch_num = int(ch_el.attrib["osisID"].split(".")[1])
        for v_el in ch_el.findall("o:verse", OSIS_NS):
            parts_id = v_el.attrib["osisID"].split(".")
            if int(parts_id[1]) != ch_num:
                fail(f"osisID chapter mismatch: {v_el.attrib['osisID']}")
            verse_num = int(parts_id[2])
            text, pairs, ketiv_only, parts = parse_wlc_verse(v_el, keep_ketiv_maqqef)
            require_clean_text(text, "WLC", f"{ch_num}:{verse_num}")
            if not HEBREW_LETTER_RE.search(text):
                fail(f"no Hebrew letters in WLC {ch_num}:{verse_num}")
            if "  " in text:
                fail(f"double space in WLC {ch_num}:{verse_num}")
            if (ch_num, verse_num) in no_sof_full:
                if ends_with_sof_pasuq(text):
                    fail(
                        f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)"
                    )
            elif not ends_with_sof_pasuq(text):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            if len(parts) > 1:
                split_parts[(ch_num, verse_num)] = parts
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            if (
                not pairs
                and not ketiv_only
                and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None
            ):
                qere_only_seen.append((ch_num, verse_num))
    # Whole-verse word-boundary splits (a WLC verse split across two KRV slots
    # without a KJV marker, e.g. Song of Songs 7:1 over slots 6:13 / 6:14).
    for key_str, spec in book.get("wlc_word_splits", {}).items():
        c, vv = (int(x) for x in key_str.split(":"))
        key = (c, vv)
        if key not in verses:
            fail(f"WLC {c}:{vv} not found — cannot split at a word boundary")
        if key in split_parts:
            fail(f"WLC {c}:{vv} is already split at a KJV marker")
        text = verses[key]
        second_start = spec["first_word_second"]
        idx = text.find(" " + second_start)
        if idx < 0:
            fail(f"WLC {c}:{vv} split boundary not found (second half start {second_start!r})")
        first, second = text[:idx], text[idx + 1 :]
        if not first.endswith(spec["last_word_first"]):
            fail(f"WLC {c}:{vv} first half does not end at the expected word")
        if not second.startswith(second_start) or not second.endswith(SOF_PASUQ):
            fail(f"WLC {c}:{vv} second half unexpected: {second!r}")
        if SOF_PASUQ in first or "  " in first or "  " in second:
            fail(f"WLC {c}:{vv} halves malformed")
        if first + " " + second != text:
            fail(f"WLC {c}:{vv} split does not rejoin to the source text")
        split_parts[key] = [first, second]

    return {
        "verses": verses,
        "split_parts": split_parts,
        "qere_seen": qere_seen,
        "qere_only_seen": sorted(qere_only_seen),
        "ketiv_only_seen": ketiv_only_seen,
        "digest": digest,
    }


def load_delitzsch(osis_path: str, book: dict, cfg: dict):
    """Parse the Delitzsch base.osis and return (verses, digest)."""
    if not os.path.isfile(osis_path):
        fail(f"Delitzsch OSIS not found: {osis_path}")
    digest = sha256_file(osis_path)
    expected = cfg["sources"]["delitzsch"]["sha256"]
    if digest != expected:
        fail(
            f"Delitzsch base.osis SHA-256 mismatch: got {digest}, "
            f"expected {expected} (commit {cfg['sources']['delitzsch']['commit']})"
        )
    root = ET.parse(osis_path).getroot()
    div = root.find(f'.//o:div[@osisID="{book["osis_id"]}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{book["osis_id"]}" not found in OSIS XML')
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


# --------------------------------------------------------------------------
# KRV slot ↔ WLC verse mapping
# --------------------------------------------------------------------------
def slot_verse_numbers(book: dict, ch: int) -> list[int]:
    """Printed 개역한글 verse numbers of a chapter (skips 「상동」 verse numbers)."""
    skips = book.get("skipped_verse_numbers", {}).get(str(ch), [])
    n = book["slot_chapter_verses"][ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


def parts_for(book: dict, ch: int, v: int) -> tuple:
    """WLC part(s) carrying the 개역한글 slot (ch, v).

    A part is (chapter, verse) for a whole WLC verse, or (chapter, verse,
    "first"/"second") for a half of a WLC verse split across two KRV slots.
    An empty tuple means the slot has no WLC verse (he_omitted).
    """
    if ch > book["chapters"]:
        fail(f"chapter {ch} is outside {book['name']} (chapters 1..{book['chapters']})")
    override = book.get("mapping_overrides", {}).get(f"{ch}:{v}")
    if override is not None:
        return tuple(tuple(p) for p in override)
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:3' or '3:1+3:2' (joined)."""
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def build_he(parts: tuple, wlc: dict, split_parts: dict) -> str:
    """Hebrew reading text for a slot (whole WLC verses joined, or a split half)."""
    out: list[str] = []
    for p in parts:
        if len(p) == 3:
            c, vv, which = p
            pieces = split_parts.get((c, vv))
            if not pieces or len(pieces) != 2:
                fail(f"WLC {c}:{vv} is not split into two KJV-marked parts")
            out.append(pieces[0] if which == "first" else pieces[1])
        else:
            out.append(wlc[(p[0], p[1])])
    return " ".join(out)


# --------------------------------------------------------------------------
# verse / record construction
# --------------------------------------------------------------------------
def build_verse(book: dict, ch: int, v: int, ko: str | None, he: str | None,
                pairs: list[tuple[str, str]], parts: tuple | None,
                ketiv_only: str | None = None) -> dict:
    entry: dict = {"v": v, "ko": ko, "he": he}
    if ko is None:
        entry["ko_omitted"] = True
        entry["ko_note"] = KO_OMITTED_NOTE
    else:
        entry["ko_omitted"] = False
    notes: list[str] = []
    if book.get("nullable_he"):
        if he is None:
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
    if parts and parts != ((ch, v),):
        he_ref = wlc_ref_label(parts)
        entry["he_ref"] = he_ref
        if len(parts) == 1 and len(parts[0]) == 3 and book.get("split_ref_note"):
            notes.append(
                SPLIT_REF_NOTE_TEMPLATE.format(
                    ko_ref=f"{ch}:{v}", wlc_ref=he_ref,
                    part=SPLIT_PART_LABELS[parts[0][2]],
                )
            )
        elif "+" in he_ref and book.get("merged_ref_note"):
            notes.append(
                MERGED_REF_NOTE_TEMPLATE.format(
                    ko_ref=f"{ch}:{v}", wlc_ref=he_ref,
                    wlc_list=he_ref.replace("+", "와 "),
                )
            )
        else:
            notes.append(
                VERSE_REF_NOTE_TEMPLATE.format(ko_ref=f"{ch}:{v}", wlc_ref=he_ref)
            )
    if notes:
        entry["he_note"] = " ".join(notes)
    return entry


def build_editions(book: dict, cfg: dict, krv_meta: dict, he_sha: str) -> dict:
    src = cfg["sources"]
    krv = src["krv"]
    he_cfg = src[book["he_source"]]
    ko = {
        "id": krv["id"],
        "name": krv["name"],
        "short": krv["short"],
        "attribution": krv["attribution"],
        "rights": krv["rights"],
        "obligations": krv["obligations"],
        "source": krv_meta.get("source", ""),
        "source_commit": krv_meta.get("source_commit", ""),
        "source_sha256": krv_meta.get("source_sha256", ""),
    }
    he = {
        "id": he_cfg["id"],
        "name": he_cfg["name"],
        "short": he_cfg["short"],
        "attribution": he_cfg["attribution"],
        "rights": he_cfg["rights"],
        "is_translation": he_cfg["is_translation"],
        "badge": he_cfg["badge"],
        "badge_note": he_cfg["badge_note"],
        "source": he_cfg["source"],
        "source_commit": he_cfg["commit"],
        "source_sha256": he_sha,
        "niqqud": he_cfg["niqqud"],
    }
    if book["testament"] == "OT":
        he["cantillation"] = he_cfg["cantillation"]
    return {"ko": ko, "he": he}


def build_counts(book: dict, chapters: list[dict]) -> dict:
    counts = {
        "chapters": len(chapters),
        "verse_slots": sum(c["verse_count"] for c in chapters),
        "ko_verses": sum(c["ko_count"] for c in chapters),
        "he_verses": sum(c["he_count"] for c in chapters),
        "ko_omitted": [{"chapter": c, "verse": v} for (c, v) in book["ko_omitted"]],
    }
    if book.get("nullable_he"):
        counts["he_omitted"] = [
            {"chapter": c, "verse": v} for (c, v) in book.get("he_omitted", [])
        ]
    return counts


def build_index_entry(book: dict, counts: dict) -> dict:
    entry = {
        "code": book["code"],
        "slug": book["slug"],
        "name": book["name"],
        "name_en": book["name_en"],
        "testament": book["testament"],
        "chapters": counts["chapters"],
    }
    if book["testament"] == "OT":
        total = book["total_chapters"]
        entry["total_chapters"] = total
        entry["is_partial"] = counts["chapters"] < total
    entry.update(
        {
            "verse_slots": counts["verse_slots"],
            "ko_verses": counts["ko_verses"],
            "he_verses": counts["he_verses"],
            "path": f"data/books/{book['slug']}.json",
            "editions": {
                "ko": "krv1961",
                "he": "wlc" if book["testament"] == "OT" else "delitzsch",
            },
            "he_is_translation": book["testament"] == "NT",
        }
    )
    return entry


# --------------------------------------------------------------------------
# source validation + build
# --------------------------------------------------------------------------
def _check_krv_meta(krv_meta: dict, cfg: dict) -> None:
    krv = cfg["sources"]["krv"]
    if krv_meta.get("source_sha256") != krv["candidate_source_sha256"]:
        fail(
            "KRV sqlite source_sha256 mismatch: "
            f"got {krv_meta.get('source_sha256')!r}, expected {krv['candidate_source_sha256']}"
        )
    if krv_meta.get("source_commit") != krv["candidate_source_commit"]:
        fail(
            "KRV sqlite source_commit mismatch: "
            f"got {krv_meta.get('source_commit')!r}, expected {krv['candidate_source_commit']}"
        )


def _check_krv_book(book: dict, krv: dict, krv_book, cfg: dict) -> None:
    if krv_book[3] != book["testament"]:
        fail(f"KRV {book['code']} testament is {krv_book[3]!r}, expected {book['testament']!r}")
    if krv_book[4] != book["chapters"]:
        fail(f"KRV chapter_count {krv_book[4]} != {book['chapters']}")
    if len(krv) != book["krv_verses"]:
        fail(f"KRV verse count {len(krv)} != {book['krv_verses']}")
    for ch in range(1, book["chapters"] + 1):
        got = sum(1 for (c, _v) in krv if c == ch)
        if got != book["krv_chapter_verses"][ch - 1]:
            fail(
                f"KRV chapter {ch} verse count {got} != {book['krv_chapter_verses'][ch - 1]}"
            )
    for key, text in krv.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in KRV {key}")


def _check_forbidden_wlc(wlc: dict) -> None:
    for key, text in wlc.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in WLC {key}")


def build_ot(book: dict, cfg: dict, krv: dict, krv_meta: dict, krv_book, wlc_data: dict) -> dict:
    wlc = wlc_data["verses"]
    split_parts = wlc_data["split_parts"]
    qere_seen = wlc_data["qere_seen"]
    ketiv_only_seen = wlc_data["ketiv_only_seen"]

    if len(wlc) != book["he_verses"]:
        fail(f"WLC verse count {len(wlc)} != {book['he_verses']}")
    # WLC chapter count can differ from the KRV chapter count (Joel 4 vs 3,
    # Malachi 3 vs 4): he_chapter_verses is indexed by WLC chapter.
    for ch in range(1, len(book["he_chapter_verses"]) + 1):
        got = sum(1 for (c, _v) in wlc if c == ch)
        if got != book["he_chapter_verses"][ch - 1]:
            fail(
                f"WLC chapter {ch} verse count {got} != {book['he_chapter_verses'][ch - 1]}"
            )
    extra_wlc_ch = sum(1 for (c, _v) in wlc if c > len(book["he_chapter_verses"]))
    if extra_wlc_ch:
        fail(f"WLC has {extra_wlc_ch} verses in chapters beyond {len(book['he_chapter_verses'])}")
    _check_forbidden_wlc(wlc)

    ko_omitted = {tuple(x) for x in book["ko_omitted"]}
    he_omitted = {tuple(x) for x in book.get("he_omitted", [])}
    slot_keys = []
    for ch in range(1, book["chapters"] + 1):
        nums = slot_verse_numbers(book, ch)
        if len(nums) != book["slot_chapter_verses"][ch - 1]:
            fail(f"slot count mismatch in chapter {ch}")
        for v in nums:
            slot_keys.append((ch, v))
    slot_set = set(slot_keys)
    if not ko_omitted.issubset(slot_set):
        fail(f"omitted KRV verse is not a slot: {sorted(ko_omitted - slot_set)}")
    if set(krv) != slot_set - ko_omitted:
        missing = sorted((slot_set - ko_omitted) - set(krv))
        extra = sorted(set(krv) - (slot_set - ko_omitted))
        fail(f"KRV does not match slots minus omissions: missing {missing[:5]} extra {extra[:5]}")

    used = []
    empty_slots = set()
    slot_qere: dict[tuple[int, int], list[tuple[str, str]]] = {}
    slot_ketiv_only: dict[tuple[int, int], str] = {}
    for slot in slot_keys:
        parts = parts_for(book, *slot)
        if not parts:
            empty_slots.add(slot)
            continue
        refs = []
        for p in parts:
            r = (p[0], p[1])
            if r not in wlc:
                fail(f"slot {slot[0]}:{slot[1]} maps to missing WLC verse {r[0]}:{r[1]}")
            used.append(r)
            refs.append(r)
        pairs = [q for r in refs for q in qere_seen.get(r, [])]
        if pairs:
            slot_qere[slot] = pairs
        konly = " ".join(ketiv_only_seen[r] for r in refs if r in ketiv_only_seen) or None
        if konly:
            slot_ketiv_only[slot] = konly
    if empty_slots != he_omitted:
        fail(f"he-omitted slots {sorted(empty_slots)} != expected {sorted(he_omitted)}")
    # duplicate WLC verse use is allowed only for split WLC verses
    dup = {r for r in used if used.count(r) > 1}
    for r in dup:
        if len(split_parts.get(r, [])) != 2:
            fail(f"WLC verse {r} mapped to two slots but is not a split verse")
    if set(used) != set(wlc):
        fail(
            "mapped WLC verses do not cover the source exactly: "
            f"missing {sorted(set(wlc) - set(used))[:5]} extra {sorted(set(used) - set(wlc))[:5]}"
        )

    # ketiv/qere and ketiv-only expectations (slot-keyed)
    exp_qere = {
        tuple(int(x) for x in k.split(":")): [tuple(p) for p in pairs]
        for k, pairs in book.get("qere", {}).items()
    }
    if slot_qere != exp_qere:
        only_src = sorted(set(slot_qere) - set(exp_qere))[:5]
        only_cfg = sorted(set(exp_qere) - set(slot_qere))[:5]
        diff = [k for k in exp_qere if k in slot_qere and slot_qere[k] != exp_qere[k]][:5]
        fail(f"unexpected ketiv/qere verses: src-only {only_src} cfg-only {only_cfg} diff {diff}")
    exp_ketiv_only = {
        tuple(int(x) for x in k.split(":")): s
        for k, s in book.get("ketiv_only", {}).items()
    }
    if slot_ketiv_only != exp_ketiv_only:
        fail(f"unexpected ketiv-only verses: {sorted(slot_ketiv_only.items())} != {sorted(exp_ketiv_only.items())}")
    if "qere_only_wlc" in book:
        if sorted(wlc_data["qere_only_seen"]) != sorted(
            tuple(x) for x in book["qere_only_wlc"]
        ):
            fail(
                f"unexpected qere-only verses: {wlc_data['qere_only_seen']} "
                f"(expected {book['qere_only_wlc']})"
            )

    chapters = []
    for ch in range(1, book["chapters"] + 1):
        nums = slot_verse_numbers(book, ch)
        omitted_ch = sorted(v for (c, v) in ko_omitted if c == ch)
        expected_krv_nums = [v for v in nums if v not in omitted_ch]
        got_krv = sorted(v for (c, v) in krv if c == ch)
        if got_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations")
        verses = []
        for v in nums:
            parts = parts_for(book, ch, v)
            if parts:
                refs = [(p[0], p[1]) for p in parts]
                he = build_he(parts, wlc, split_parts)
                pairs = [q for r in refs for q in qere_seen.get(r, [])]
                konly = " ".join(ketiv_only_seen[r] for r in refs if r in ketiv_only_seen) or None
            else:
                he, pairs, konly = None, [], None
            ko = krv.get((ch, v))
            if ko is None and (ch, v) not in ko_omitted:
                fail(f"KRV {ch}:{v} missing but not in ko_omitted")
            if ko is not None and (ch, v) in ko_omitted:
                fail(f"KRV {ch}:{v} present but listed in ko_omitted")
            verses.append(build_verse(book, ch, v, ko, he, pairs, parts, konly))
        chobj = {
            "chapter": ch,
            "verse_count": len(verses),
            "ko_count": sum(1 for x in verses if x["ko"] is not None),
            "he_count": sum(1 for x in verses if x["he"] is not None),
            "omitted_ko_verses": [x["v"] for x in verses if x["ko_omitted"]],
        }
        if book.get("nullable_he"):
            chobj["omitted_he_verses"] = [x["v"] for x in verses if x["he_omitted"]]
        chobj["verses"] = verses
        chapters.append(chobj)

    data_book = {
        "code": book["code"],
        "slug": book["slug"],
        "name": book["name"],
        "name_en": book["name_en"],
        "testament": book["testament"],
        "chapters": book["chapters"],
        "total_chapters": book["total_chapters"],
        "is_partial": book["chapters"] < book["total_chapters"],
    }
    if book.get("aramaic_span"):
        data_book["aramaic_span"] = dict(book["aramaic_span"])

    return {
        "schema_version": 1,
        "book": data_book,
        "editions": build_editions(book, cfg, krv_meta, wlc_data["digest"]),
        "counts": build_counts(book, chapters),
        "chapters": chapters,
    }


def split_delitzsch_slots(book: dict, heb: dict) -> dict:
    """Apply the configured Delitzsch verse split (3 John 1:14 → slots 14 + 15)."""
    spec = book.get("delitzsch_split")
    if not spec:
        return heb
    ch, verse = 1, spec["verse"]
    key = (ch, verse)
    if key not in heb:
        fail(f"Delitzsch {ch}:{verse} not found — cannot build {book['chapters']} chapter slots")
    if (ch, verse + 1) in heb:
        fail(f"Delitzsch unexpectedly already has a verse {verse + 1}")
    text = heb[key]
    words = text.split(" ")
    if len(words) != spec["words"]:
        fail(f"Delitzsch {ch}:{verse} word count {len(words)} != {spec['words']}")
    if "" in words:
        fail(f"Delitzsch {ch}:{verse} has unexpected double/edge space")
    i = spec["word_index"]
    first = " ".join(words[:i])
    second = " ".join(words[i:])
    if not first or not second:
        fail(f"Delitzsch {ch}:{verse} split produced an empty half")
    if first + " " + second != text:
        fail(f"Delitzsch {ch}:{verse} split does not round-trip to the source")
    if second.split(" ")[0] != spec["first_word_second_half"]:
        fail(f"Delitzsch {ch}:{verse} split is not right before the expected word")
    if not first.endswith(spec["last_word_first_half"]):
        fail(f"Delitzsch {ch}:{verse} first half does not end at the expected word")
    slots = {}
    for k, t in heb.items():
        if k == key:
            slots[(ch, verse)] = first
            slots[(ch, verse + 1)] = second
        else:
            slots[k] = t
    return slots


def build_nt(book: dict, cfg: dict, krv: dict, krv_meta: dict, krv_book, heb_raw: dict,
             heb_sha: str) -> dict:
    if len(heb_raw) != book["he_verses"]:
        fail(f"Delitzsch verse count {len(heb_raw)} != {book['he_verses']}")
    if len(book["he_chapter_verses"]) != book["chapters"]:
        fail(f"he_chapter_verses length {len(book['he_chapter_verses'])} != chapters {book['chapters']}")
    for key, text in heb_raw.items():
        if any(s in text for s in FORBIDDEN_STRINGS):
            fail(f"forbidden string in Delitzsch {key}")
    heb = split_delitzsch_slots(book, heb_raw)

    ko_omitted = {tuple(x) for x in book["ko_omitted"]}
    slot_keys = []
    for ch in range(1, book["chapters"] + 1):
        n = book["slot_chapter_verses"][ch - 1]
        for v in range(1, n + 1):
            slot_keys.append((ch, v))
    slot_set = set(slot_keys)
    omitted = sorted(set(heb) - set(krv))
    if omitted != sorted(ko_omitted):
        fail(f"unexpected KRV omissions: {omitted} (expected {sorted(ko_omitted)})")
    extra = sorted(set(krv) - set(heb))
    if extra:
        fail(f"KRV verses missing from Delitzsch: {extra}")
    for ch in range(1, book["chapters"] + 1):
        got = sum(1 for (c, _v) in heb if c == ch)
        if got != book["he_chapter_verses"][ch - 1]:
            fail(f"Delitzsch chapter {ch} slot count {got} != {book['he_chapter_verses'][ch - 1]}")

    chapters = []
    for ch in range(1, book["chapters"] + 1):
        n = book["slot_chapter_verses"][ch - 1]
        verses = []
        for v in range(1, n + 1):
            ko = krv.get((ch, v))
            he = heb.get((ch, v))
            if he is None and (ch, v) not in ko_omitted:
                fail(f"Delitzsch {ch}:{v} missing but not a ko_omitted slot")
            verses.append(build_verse(book, ch, v, ko, he, [], None, None))
        chapters.append(
            {
                "chapter": ch,
                "verse_count": len(verses),
                "ko_count": sum(1 for x in verses if x["ko"] is not None),
                "he_count": sum(1 for x in verses if x["he"] is not None),
                "omitted_ko_verses": [x["v"] for x in verses if x["ko_omitted"]],
                "verses": verses,
            }
        )

    data_book = {
        "code": book["code"],
        "slug": book["slug"],
        "name": book["name"],
        "name_en": book["name_en"],
        "testament": book["testament"],
        "chapters": book["chapters"],
    }
    return {
        "schema_version": 1,
        "book": data_book,
        "editions": build_editions(book, cfg, krv_meta, heb_sha),
        "counts": build_counts(book, chapters),
        "chapters": chapters,
    }


def build_book(book: dict, cfg: dict, krv_path: str, he_path: str | None = None,
               wlc_data: dict | None = None, heb_raw: dict | None = None,
               heb_sha: str | None = None) -> dict:
    """Build one book from its sources and return the data dict.

    * Old Testament book: pass `wlc_path` (parsed here) or pre-parsed `wlc_data`.
    * New Testament book: pass `he_path` (Delitzsch base.osis) or pre-parsed
      `heb_raw` + `heb_sha`.
    """
    krv, krv_meta, krv_book = load_krv(krv_path, book["code"])
    _check_krv_meta(krv_meta, cfg)
    _check_krv_book(book, krv, krv_book, cfg)
    if book["testament"] == "OT":
        if wlc_data is None:
            if he_path is None:
                fail(f"--wlc is required to build Old Testament book {book['slug']}")
            wlc_data = load_wlc(he_path, book, cfg)
        return build_ot(book, cfg, krv, krv_meta, krv_book, wlc_data)
    if heb_raw is None:
        if he_path is None:
            fail(f"--hebd is required to build New Testament book {book['slug']}")
        heb_raw, heb_sha = load_delitzsch(he_path, book, cfg)
    return build_nt(book, cfg, krv, krv_meta, krv_book, heb_raw, heb_sha)


# --------------------------------------------------------------------------
# output
# --------------------------------------------------------------------------
def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def update_index(index_path: str, cfg: dict, entries: list[tuple[dict, dict]]) -> None:
    """Insert/replace index entries (book cfg, entry); keep canonical order."""
    if os.path.isfile(index_path):
        with open(index_path, encoding="utf-8") as f:
            index = json.load(f)
        if index.get("schema_version") != 1 or not isinstance(index.get("books"), list):
            fail(f"unexpected index.json structure: {index_path}")
    else:
        index = {"schema_version": 1, "books": []}
    books = index["books"]
    order = {b["code"]: i for i, b in enumerate(cfg["books"])}
    for book, entry in entries:
        hits = [
            i for i, b in enumerate(books)
            if b.get("code") == book["code"] or b.get("slug") == book["slug"]
        ]
        if len(hits) > 1:
            fail(f"index.json has duplicate {book['code']} entries")
        if hits:
            books[hits[0]] = entry
        else:
            pos = order[book["code"]]
            at = next(
                (
                    i for i, b in enumerate(books)
                    if order.get(b.get("code"), len(order)) > pos
                ),
                len(books),
            )
            books.insert(at, entry)
    write_json(index_path, index)
