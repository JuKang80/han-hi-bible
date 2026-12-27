#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the 1 Thessalonians sequential data (data/books/1th.json).

Works for any number of chapters present (partial draft up to the full 5장).

Checks (exit non-zero on any failure):
  1. index.json 1TH entry + 1th.json structure, chapters 1..N, contiguous verse numbers,
     and the MAT/MRK/LUK/JHN/ACT/ROM/1CO/2CO/GAL/EPH/PHP/COL entries are still present
     untouched.
  2. No "undefined"/"null"/empty-string leaks; `ko: null` only for explicitly
     flagged `ko_omitted` verses (1 Thessalonians has none — the pinned 1961
     sqlite source has a row for all 89 verses).
  3. Every verse has Hebrew letters (U+05D0-U+05EA); niqqud marks exist and
     stripping combining marks keeps letters and sentence punctuation (U+05C3).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
  5. Hebrew text is verbatim identical to Delitzsch base.osis (when --hebd).
  6. Zero prohibited edition strings in data (checked by code points).
  7. Totals match the pinned source (1 Thessalonians 89 Delitzsch / 89 KRV verses in full).
  8. The comma printed in the 1961 text (5:3) is kept verbatim, and there are no
     parentheses, square-bracket verses or ellipsis in 1 Thessalonians (1961).

Usage:
  python3 scripts/verify_1th_data.py \\
      --data data/books/1th.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --hebd /path/to/base.osis
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import xml.etree.ElementTree as ET

HEBREW_LETTER_RE = re.compile(r"[\u05D0-\u05EA]")
NIQQUD_RE = re.compile(r"[\u0591-\u05BD\u05BF\u05C1\u05C2\u05C4\u05C5\u05C7]")

FORBIDDEN_CODEPOINTS = [
    [0xAC1C, 0xC5ED, 0xAC1C, 0xC815],
    [0xBC14, 0xB978, 0xC131, 0xACBD],
    [0x0042, 0x0048, 0x0053],
    [0x0042, 0x0048, 0x0051],
    [0x004E, 0x0041, 0x0032, 0x0038],
    [0x0055, 0x0042, 0x0053, 0x0035],
]
FORBIDDEN_STRINGS = ["".join(chr(c) for c in cps) for cps in FORBIDDEN_CODEPOINTS]

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_DELITZSCH_VERSES = 89
EXPECTED_KRV_VERSES = 89
TOTAL_CHAPTERS = 5
EXPECTED_CHAPTER_VERSE_COUNTS = [10, 20, 13, 18, 28]
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = []
EXPECTED_COMMA_VERSES = [(5, 3)]
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/1th.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--hebd", default=None, help="optional path to Delitzsch base.osis")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    mrk_entries = [b for b in entries if b.get("code") == "MRK" or b.get("slug") == "mrk"]
    mat_entries = [b for b in entries if b.get("code") == "MAT" or b.get("slug") == "mat"]
    luk_entries = [b for b in entries if b.get("code") == "LUK" or b.get("slug") == "luk"]
    jhn_entries = [b for b in entries if b.get("code") == "JHN" or b.get("slug") == "jhn"]
    act_entries = [b for b in entries if b.get("code") == "ACT" or b.get("slug") == "act"]
    rom_entries = [b for b in entries if b.get("code") == "ROM" or b.get("slug") == "rom"]
    cor1_entries = [b for b in entries if b.get("code") == "1CO" or b.get("slug") == "1co"]
    cor2_entries = [b for b in entries if b.get("code") == "2CO" or b.get("slug") == "2co"]
    gal_entries = [b for b in entries if b.get("code") == "GAL" or b.get("slug") == "gal"]
    eph_entries = [b for b in entries if b.get("code") == "EPH" or b.get("slug") == "eph"]
    check("index has exactly one MAT entry", len(mat_entries) == 1, str(len(mat_entries)))
    check("index has exactly one MRK entry", len(mrk_entries) == 1, str(len(mrk_entries)))
    check("index has exactly one LUK entry", len(luk_entries) == 1, str(len(luk_entries)))
    check("index has exactly one JHN entry", len(jhn_entries) == 1, str(len(jhn_entries)))
    check("index has exactly one ACT entry", len(act_entries) == 1, str(len(act_entries)))
    check("index has exactly one ROM entry", len(rom_entries) == 1, str(len(rom_entries)))
    check("index has exactly one 1CO entry", len(cor1_entries) == 1, str(len(cor1_entries)))
    check("index has exactly one 2CO entry", len(cor2_entries) == 1, str(len(cor2_entries)))
    check("index has exactly one GAL entry", len(gal_entries) == 1, str(len(gal_entries)))
    check("index has exactly one EPH entry", len(eph_entries) == 1, str(len(eph_entries)))
    if mat_entries:
        mat = mat_entries[0]
        check("MAT entry path untouched", mat.get("path") == "data/books/mat.json", str(mat.get("path")))
        check("MAT entry chapters == 28", mat.get("chapters") == 28, str(mat.get("chapters")))
        check("MAT entry verse_slots == 1071", mat.get("verse_slots") == 1071, str(mat.get("verse_slots")))
        check("MAT entry ko/he verses == 1068/1071",
              mat.get("ko_verses") == 1068 and mat.get("he_verses") == 1071,
              f"{mat.get('ko_verses')}/{mat.get('he_verses')}")
    if mrk_entries:
        mrk = mrk_entries[0]
        check("MRK entry path untouched", mrk.get("path") == "data/books/mrk.json", str(mrk.get("path")))
        check("MRK entry chapters == 16", mrk.get("chapters") == 16, str(mrk.get("chapters")))
        check("MRK entry verse_slots == 678", mrk.get("verse_slots") == 678, str(mrk.get("verse_slots")))
        check("MRK entry ko/he verses == 674/678",
              mrk.get("ko_verses") == 674 and mrk.get("he_verses") == 678,
              f"{mrk.get('ko_verses')}/{mrk.get('he_verses')}")
    if luk_entries:
        luk = luk_entries[0]
        check("LUK entry path untouched", luk.get("path") == "data/books/luk.json", str(luk.get("path")))
        check("LUK entry chapters == 24", luk.get("chapters") == 24, str(luk.get("chapters")))
        check("LUK entry verse_slots == 1151", luk.get("verse_slots") == 1151, str(luk.get("verse_slots")))
        check("LUK entry ko/he verses == 1149/1151",
              luk.get("ko_verses") == 1149 and luk.get("he_verses") == 1151,
              f"{luk.get('ko_verses')}/{luk.get('he_verses')}")
    if jhn_entries:
        jentry = jhn_entries[0]
        check("index JHN entry untouched (chapters 21, verse_slots 879)",
              jentry.get("path") == "data/books/jhn.json" and jentry.get("slug") == "jhn"
              and jentry.get("name") == "요한복음" and jentry.get("chapters") == 21
              and jentry.get("verse_slots") == 879
              and jentry.get("ko_verses") == 879 and jentry.get("he_verses") == 879
              and jentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and jentry.get("he_is_translation") is True,
              str(jentry))
    if act_entries:
        aentry = act_entries[0]
        check("index ACT entry untouched (chapters 28, verse_slots 1007)",
              aentry.get("path") == "data/books/act.json" and aentry.get("slug") == "act"
              and aentry.get("name") == "사도행전" and aentry.get("chapters") == 28
              and aentry.get("verse_slots") == 1007
              and aentry.get("ko_verses") == 1003 and aentry.get("he_verses") == 1007
              and aentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and aentry.get("he_is_translation") is True,
              str(aentry))
    if rom_entries:
        rentry = rom_entries[0]
        check("index ROM entry untouched (chapters 16, verse_slots 433)",
              rentry.get("path") == "data/books/rom.json" and rentry.get("slug") == "rom"
              and rentry.get("name") == "로마서" and rentry.get("chapters") == 16
              and rentry.get("verse_slots") == 433
              and rentry.get("ko_verses") == 431 and rentry.get("he_verses") == 433
              and rentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and rentry.get("he_is_translation") is True,
              str(rentry))
    if cor1_entries:
        c1entry = cor1_entries[0]
        check("index 1CO entry untouched (chapters 16, verse_slots 437)",
              c1entry.get("path") == "data/books/1co.json" and c1entry.get("slug") == "1co"
              and c1entry.get("name") == "고린도전서" and c1entry.get("chapters") == 16
              and c1entry.get("verse_slots") == 437
              and c1entry.get("ko_verses") == 437 and c1entry.get("he_verses") == 437
              and c1entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and c1entry.get("he_is_translation") is True,
              str(c1entry))
    if cor2_entries:
        c2entry = cor2_entries[0]
        check("index 2CO entry untouched (chapters 13, verse_slots 256)",
              c2entry.get("path") == "data/books/2co.json" and c2entry.get("slug") == "2co"
              and c2entry.get("name") == "고린도후서" and c2entry.get("chapters") == 13
              and c2entry.get("verse_slots") == 256
              and c2entry.get("ko_verses") == 256 and c2entry.get("he_verses") == 256
              and c2entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and c2entry.get("he_is_translation") is True,
              str(c2entry))
    if gal_entries:
        gentry = gal_entries[0]
        check("index GAL entry untouched (chapters 6, verse_slots 149)",
              gentry.get("path") == "data/books/gal.json" and gentry.get("slug") == "gal"
              and gentry.get("name") == "갈라디아서" and gentry.get("chapters") == 6
              and gentry.get("verse_slots") == 149
              and gentry.get("ko_verses") == 149 and gentry.get("he_verses") == 149
              and gentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and gentry.get("he_is_translation") is True,
              str(gentry))
    if eph_entries:
        eentry = eph_entries[0]
        check("index EPH entry untouched (chapters 6, verse_slots 155)",
              eentry.get("path") == "data/books/eph.json" and eentry.get("slug") == "eph"
              and eentry.get("name") == "에베소서" and eentry.get("chapters") == 6
              and eentry.get("verse_slots") == 155
              and eentry.get("ko_verses") == 155 and eentry.get("he_verses") == 155
              and eentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and eentry.get("he_is_translation") is True,
              str(eentry))
    php_entries = [b for b in entries if b.get("code") == "PHP" or b.get("slug") == "php"]
    check("index has exactly one PHP entry", len(php_entries) == 1, str(len(php_entries)))
    if php_entries:
        pentry = php_entries[0]
        check("index PHP entry untouched (chapters 4, verse_slots 104)",
              pentry.get("path") == "data/books/php.json" and pentry.get("slug") == "php"
              and pentry.get("name") == "빌립보서" and pentry.get("chapters") == 4
              and pentry.get("verse_slots") == 104
              and pentry.get("ko_verses") == 104 and pentry.get("he_verses") == 104
              and pentry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and pentry.get("he_is_translation") is True,
              str(pentry))
    col_entries = [b for b in entries if b.get("code") == "COL" or b.get("slug") == "col"]
    check("index has exactly one COL entry", len(col_entries) == 1, str(len(col_entries)))
    if col_entries:
        centry = col_entries[0]
        check("index COL entry untouched (chapters 4, verse_slots 95)",
              centry.get("path") == "data/books/col.json" and centry.get("slug") == "col"
              and centry.get("name") == "골로새서" and centry.get("chapters") == 4
              and centry.get("verse_slots") == 95
              and centry.get("ko_verses") == 95 and centry.get("he_verses") == 95
              and centry.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and centry.get("he_is_translation") is True,
              str(centry))
    thess1_entries = [b for b in entries if b.get("code") == "1TH" or b.get("slug") == "1th"]
    check("index has exactly one 1TH entry", len(thess1_entries) == 1, str(len(thess1_entries)))
    if thess1_entries:
        entry = thess1_entries[0]
        check("index 1TH path", entry.get("path") == "data/books/1th.json")
        check("index 1TH slug", entry.get("slug") == "1th")
        check("index 1TH name", entry.get("name") == "데살로니가전서")
        check("index 1TH name_en", entry.get("name_en") == "First Epistle to the Thessalonians")
        check("index 1TH chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index 1TH editions", entry.get("editions") == {"ko": "krv1961", "he": "delitzsch"})
        check("index 1TH he_is_translation = true", entry.get("he_is_translation") is True)
        check("index 1TH verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index 1TH ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index 1TH he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code 1TH", data["book"]["code"] == "1TH")
    check("book slug 1th", data["book"]["slug"] == "1th")
    check("book name 데살로니가전서", data["book"]["name"] == "데살로니가전서")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("data chapters length >= 1 and <= 5", 1 <= loaded_n <= TOTAL_CHAPTERS, str(loaded_n))
    check("data.counts.chapters == loaded chapters", data["counts"]["chapters"] == loaded_n)

    # 2. walk raw JSON for leaks
    def walk(node, path="", out=None):
        if out is None:
            out = []
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}", out)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]", out)
        elif node is None:
            out.append((path, "NULL"))
        elif isinstance(node, str):
            if node.strip() == "" or node in ("undefined", "null", "None", "NaN"):
                out.append((path, "BAD_STRING:" + node[:20]))
        return out

    leaks = walk(data)
    bad_leaks = []
    for path, kind in leaks:
        if kind == "NULL" and path.endswith(".ko"):
            continue
        bad_leaks.append((path, kind))
    check("no null/undefined/empty string leaks", len(bad_leaks) == 0, str(bad_leaks[:5]))

    # 3-5. per-chapter audit
    print()
    print(f"{'장':>3} | {'KRV':>4} | {'Delitzsch':>9} | {'상태':<8} | 비고")
    print("----+------+-----------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    missing_hebrew = 0
    niqqud_missing = 0
    ko_mismatch = 0
    he_mismatch = 0

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='1TH'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    hebd_src = None
    if args.hebd:
        root = ET.parse(args.hebd).getroot()
        mark = root.find('.//o:div[@osisID="1Thess"]', OSIS_NS)
        hebd_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                hebd_src[(cn, vn)] = "".join(v_el.itertext())

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        contiguous = vs == list(range(1, len(vs) + 1))
        ko_count = sum(1 for x in verses if x.get("ko") is not None)
        he_count = sum(1 for x in verses if isinstance(x.get("he"), str) and x["he"])
        om = [x["v"] for x in verses if x.get("ko_omitted") is True]
        notes = []
        if om:
            notes.append("개역한글 미수록: " + ", ".join(f"{i}:{v}" for v in om) + " (히브리어만 표시)")
            for v in om:
                omitted_found.append((i, v))
        if not ch_ok:
            notes.append("chapter index mismatch")
        if not contiguous:
            notes.append("verse numbers not contiguous")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if i <= TOTAL_CHAPTERS and len(verses) != EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]} verses")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            if not isinstance(he, str) or not HEBREW_LETTER_RE.search(he):
                missing_hebrew += 1
                notes.append(f"no Hebrew letters at {ref}")
            if isinstance(he, str) and not NIQQUD_RE.search(he):
                niqqud_missing += 1
            stripped = NIQQUD_RE.sub("", he) if isinstance(he, str) else ""
            if stripped and (not HEBREW_LETTER_RE.search(stripped) or "\u05C3" not in stripped):
                notes.append(f"strip check failed at {ref}")
            ko = x.get("ko")
            if ko is None:
                if x.get("ko_omitted") is not True:
                    notes.append(f"null ko without ko_omitted at {ref}")
                if x.get("ko_note") != KO_OMITTED_NOTE:
                    notes.append(f"ko_note mismatch at {ref}")
                if ref not in EXPECTED_KO_OMITTED_ALL:
                    notes.append(f"unexpected ko omission at {ref}")
            else:
                if x.get("ko_omitted") is not False:
                    notes.append(f"ko present but ko_omitted not false at {ref}")
                if krv_src is not None and krv_src.get(ref) != ko:
                    ko_mismatch += 1
                    notes.append(f"KRV mismatch at {ref}")
                if krv_src is None and ref in EXPECTED_KO_OMITTED_ALL:
                    notes.append(f"expected ko omission at {ref}")
            if hebd_src is not None and hebd_src.get(ref) != he:
                he_mismatch += 1
                notes.append(f"Delitzsch mismatch at {ref}")

        status = "OK" if not notes else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>9} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-----------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>9} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절")
    print()

    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_slots = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    check("total verse slots matches pinned chapter counts", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check("Delitzsch verse count matches slots", total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud marks", niqqud_missing == 0, str(niqqud_missing))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite 1TH rows == 89", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if hebd_src is not None:
        check("Delitzsch text verbatim vs base.osis", he_mismatch == 0, str(he_mismatch))
        check("base.osis 1 Thessalonians verses == 89", len(hebd_src) == EXPECTED_DELITZSCH_VERSES, str(len(hebd_src)))
        all_book_omitted = sorted(set(hebd_src) - set(krv_src)) if krv_src is not None else None
        if all_book_omitted is not None:
            check("source 1 Thessalonians omissions == none",
                  all_book_omitted == EXPECTED_KO_OMITTED_ALL, str(all_book_omitted))

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    check("he edition marked translation with 번역본 badge",
          data["editions"]["he"].get("is_translation") is True and data["editions"]["he"].get("badge") == "번역본")
    check("he edition id delitzsch", data["editions"]["he"]["id"] == "delitzsch")
    check("same edition sources as Matthew (krv sha / hebd sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"
          and data["editions"]["he"]["source_sha256"] == "2d74d404194e2cf248f2fa61fb93bfa8fc674ec1bf9df26da118d30ce6cf0816")

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [(1, 1), (1, 2), (1, 3), (1, 5), (1, 6), (1, 8), (1, 10),
            (2, 1), (2, 2), (2, 4), (2, 7), (2, 8), (2, 9), (2, 13), (2, 19), (2, 20),
            (3, 1), (3, 2), (3, 6), (3, 8), (3, 13),
            (4, 1), (4, 2), (4, 3), (4, 13), (4, 14), (4, 16), (4, 17), (4, 18),
            (5, 1), (5, 2), (5, 3), (5, 4), (5, 11), (5, 16), (5, 17), (5, 18), (5, 23), (5, 28)]
    for ref in spot:
        if ref[0] > loaded_n:
            continue
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko'] if x['ko'] is not None else '(개역한글 미수록)'}")
            print(f"  {ref[0]}:{ref[1]} HE: {x['he']}")

    # brackets, parentheses, commas and ellipsis printed in the 1961 text are kept verbatim
    bracket_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("[" in x["ko"] or "]" in x["ko"])
    )
    paren_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("(" in x["ko"] or ")" in x["ko"])
    )
    comma_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("," in x["ko"] or "，" in x["ko"])
    )
    ellipsis_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("......" in x["ko"] or "…" in x["ko"] or "‥" in x["ko"])
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    check("bracketed verses in 1 Thessalonians (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in 1 Thessalonians (1961): none, matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("comma verses match expected (5:3)", comma_found == expected_commas,
          f"{comma_found} vs {expected_commas}")
    check("ellipsis verses in 1 Thessalonians (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    if loaded_n >= 1:
        check("1:1 Korean text (opening salutation)",
              vmap.get((1, 1), {}).get("ko") == "바울과 실루아노와 디모데는 하나님 아버지와 주 예수 그리스도 안에 있는 데살로니가인의 교회에 편지하노니 은혜와 평강이 너희에게 있을찌어다",
              str(vmap.get((1, 1), {}).get("ko")))
        check("1:8 Korean text (원천 표기 그대로: 들릴 뿐아니라 ... 퍼진고로 ... 할것이 없노라)",
              vmap.get((1, 8), {}).get("ko") == "주의 말씀이 너희에게로부터 마게도냐와 아가야에만 들릴 뿐아니라 하나님을 향하는 너희 믿음의 소문이 각처에 퍼진고로 우리는 아무 말도 할것이 없노라",
              str(vmap.get((1, 8), {}).get("ko")))
        check("1:10 Korean text (다시 살리신 그의 아들이 ... 강림하심을 기다린다고 말하니)",
              vmap.get((1, 10), {}).get("ko") == "또 죽은 자들 가운데서 다시 살리신 그의 아들이 하늘로부터 강림하심을 기다린다고 말하니 이는 장래 노하심에서 우리를 건지시는 예수시니라",
              str(vmap.get((1, 10), {}).get("ko")))
    if loaded_n >= 2:
        check("2:2 Korean text (빌립보에서 고난과 능욕을 당하였으나)",
              vmap.get((2, 2), {}).get("ko") == "너희 아는 바와 같이 우리가 먼저 빌립보에서 고난과 능욕을 당하였으나 우리 하나님을 힘입어 많은 싸움 중에 하나님의 복음을 너희에게 말하였노라",
              str(vmap.get((2, 2), {}).get("ko")))
        check("2:20 Korean text (너희는 우리의 영광이요 기쁨이니라)",
              vmap.get((2, 20), {}).get("ko") == "너희는 우리의 영광이요 기쁨이니라",
              str(vmap.get((2, 20), {}).get("ko")))
    if loaded_n >= 3:
        check("3:13 Korean text (그의 모든 성도와 함께 강림하실 때에)",
              vmap.get((3, 13), {}).get("ko") == "너희 마음을 굳게 하시고 우리 주 예수께서 그의 모든 성도와 함께 강림하실 때에 하나님 우리 아버지 앞에서 거룩함에 흠이 없게 하시기를 원하노라",
              str(vmap.get((3, 13), {}).get("ko")))
    if loaded_n >= 4:
        check("4:14 Korean text (믿을찐대 ... 다시 사심을)",
              vmap.get((4, 14), {}).get("ko") == "우리가 예수의 죽었다가 다시 사심을 믿을찐대 이와 같이 예수 안에서 자는 자들도 하나님이 저와 함께 데리고 오시리라",
              str(vmap.get((4, 14), {}).get("ko")))
        check("4:18 Korean text (서로 위로하라)",
              vmap.get((4, 18), {}).get("ko") == "그러므로 이 여러 말로 서로 위로하라",
              str(vmap.get((4, 18), {}).get("ko")))
    if loaded_n >= 5:
        check("5:3 keeps comma from source (평안하다, 안전하다)",
              vmap.get((5, 3), {}).get("ko") == "저희가 평안하다, 안전하다 할 그 때에 잉태된 여자에게 해산 고통이 이름과 같이 멸망이 홀연히 저희에게 이르리니 결단코 피하지 못하리라",
              str(vmap.get((5, 3), {}).get("ko")))
        check("5:16 Korean text (항상 기뻐하라)",
              vmap.get((5, 16), {}).get("ko") == "항상 기뻐하라",
              str(vmap.get((5, 16), {}).get("ko")))
        check("5:17 Korean text (쉬지 말고 기도하라)",
              vmap.get((5, 17), {}).get("ko") == "쉬지 말고 기도하라",
              str(vmap.get((5, 17), {}).get("ko")))
        check("5:28 Korean text (closing benediction)",
              vmap.get((5, 28), {}).get("ko") == "우리 주 예수 그리스도의 은혜가 너희에게 있을찌어다",
              str(vmap.get((5, 28), {}).get("ko")))
    for ref in EXPECTED_KO_OMITTED_ALL:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            check(f"{ref[0]}:{ref[1]} is a ko-omitted slot (ko null, ko_omitted true, ko_note)",
                  x.get("ko") is None and x.get("ko_omitted") is True
                  and x.get("ko_note") == KO_OMITTED_NOTE,
                  str(x.get("ko"))[:30] + f" / omitted={x.get('ko_omitted')}")

    check("no ko_omitted verses in 1 Thessalonians (loaded chapters)",
          omitted_found == [], str(omitted_found))

    failed = [c for c in checks if not c[1]]
    passed = len(checks) - len(failed)
    print(f"\nRESULT: {'PASS' if not failed else 'FAIL'} — {passed}/{len(checks)} checks passed")
    print(f"CHAPTERS: {loaded_n}/{TOTAL_CHAPTERS}" + (f" — next: {loaded_n + 1}" if loaded_n < TOTAL_CHAPTERS else " — complete"))
    if failed:
        for name, _, detail in failed:
            print(f"  FAILED: {name} {detail}")
        sys.exit(1)


if __name__ == "__main__":
    main()
