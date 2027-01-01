#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unified integrity audit for data/index.json and data/books/*.json (all 66 books).

Per-book parameters come from scripts/books.json; the shared logic comes from
scripts/bible_engine.py.

Default run (no source files; what CI runs):
  * data/index.json schema, 66 entries in canonical order, every entry matches
    the book config (counts, editions, path, testament flags)
  * data/books/*.json structure, book metadata, editions, counts
  * per-chapter verse numbers (개역한글 printed slot numbers), verse counts
  * every verse object equals the engine's canonical verse record built from
    its ko/he text + the book's mapping / ketiv-qere / flags
  * text hygiene: no leaks, Hebrew letters + niqqud, sof pasuq (except the
    configured exceptions), Korean text kept verbatim with the expected
    parentheses / brackets / commas / ellipsis, WLC paseq/maqqef/reversed-nun/
    puncta statistics, zero prohibited edition strings

Optional source verification (when source files are given):
  --krv PATH       krv1961.sqlite     Korean text verbatim vs SQLite rows
  --wlc PATH       WLC morphhb XML    Hebrew text verbatim vs WLC (one book)
  --wlc-dir DIR    WLC morphhb folder Hebrew text verbatim vs WLC (all OT books,
                                      files matched by pinned SHA-256)
  --hebd PATH      Delitzsch base.osis Hebrew text verbatim vs Delitzsch (NT)

Usage:
  python3 scripts/verify_all.py
  python3 scripts/verify_all.py --book gen --book psa
  python3 scripts/verify_all.py \\
      --krv /path/to/krv1961.sqlite \\
      --wlc-dir /path/to/morphhb/wlc \\
      --hebd /path/to/HebDelitzsch/base.osis
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bible_engine as eng  # noqa: E402

TOP_KEYS = ["schema_version", "book", "editions", "counts", "chapters"]


class Checker:
    def __init__(self, label: str):
        self.label = label
        self.count = 0
        self.fails: list[tuple[str, str]] = []

    def check(self, name: str, cond: bool, detail: str = "") -> bool:
        self.count += 1
        if not cond:
            self.fails.append((name, str(detail)[:400]))
        return bool(cond)

    @property
    def ok(self) -> bool:
        return not self.fails


def expected_book_meta(book: dict) -> dict:
    meta = {
        "code": book["code"],
        "slug": book["slug"],
        "name": book["name"],
        "name_en": book["name_en"],
        "testament": book["testament"],
        "chapters": book["chapters"],
    }
    if book["testament"] == "OT":
        meta["total_chapters"] = book["total_chapters"]
        meta["is_partial"] = book["chapters"] < book["total_chapters"]
        if book.get("aramaic_span"):
            meta["aramaic_span"] = dict(book["aramaic_span"])
    return meta


def expected_counts(book: dict) -> dict:
    slots = sum(book["slot_chapter_verses"])
    he_omitted = book.get("he_omitted", []) if book.get("nullable_he") else []
    counts = {
        "chapters": book["chapters"],
        "verse_slots": slots,
        "ko_verses": book["krv_verses"],
        "he_verses": slots - len(he_omitted),
        "ko_omitted": [{"chapter": c, "verse": v} for (c, v) in book["ko_omitted"]],
    }
    if book.get("nullable_he"):
        counts["he_omitted"] = [{"chapter": c, "verse": v} for (c, v) in he_omitted]
    return counts


def expected_editions(book: dict, cfg: dict) -> dict:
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
        "source": krv["source"],
        "source_commit": krv["candidate_source_commit"],
        "source_sha256": krv["candidate_source_sha256"],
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
        "source_sha256": (
            book["wlc_sha256"] if book["testament"] == "OT" else he_cfg["sha256"]
        ),
        "niqqud": he_cfg["niqqud"],
    }
    if book["testament"] == "OT":
        he["cantillation"] = he_cfg["cantillation"]
    return {"ko": ko, "he": he}


def expected_index_entry(book: dict) -> dict:
    counts = expected_counts(book)
    entry = {
        "code": book["code"],
        "slug": book["slug"],
        "name": book["name"],
        "name_en": book["name_en"],
        "testament": book["testament"],
        "chapters": book["chapters"],
    }
    if book["testament"] == "OT":
        entry["total_chapters"] = book["total_chapters"]
        entry["is_partial"] = book["chapters"] < book["total_chapters"]
    entry.update(
        {
            "verse_slots": counts["verse_slots"],
            "ko_verses": counts["ko_verses"],
            "he_verses": counts["he_verses"],
            "path": f"data/books/{book['slug']}.json",
            "editions": {
                "ko": cfg_id("ko"),
                "he": cfg_id("he", book),
            },
            "he_is_translation": book["testament"] == "NT",
        }
    )
    return entry


_CFG: dict | None = None


def cfg_id(which: str, book: dict | None = None) -> str:
    assert _CFG is not None
    if which == "ko":
        return _CFG["sources"]["krv"]["id"]
    return book["he_source"]

def walk_leaks(node, path="", out=None):
    if out is None:
        out = []
    if isinstance(node, dict):
        for k, v in node.items():
            walk_leaks(v, f"{path}.{k}", out)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            walk_leaks(v, f"{path}[{i}]", out)
    elif node is None:
        out.append((path, None))
    elif isinstance(node, str):
        if node.strip() == "" or node in ("undefined", "null", "None", "NaN"):
            out.append((path, node[:20]))
    return out


def verify_book_default(book: dict, cfg: dict, data: dict, index_entry: dict | None) -> Checker:
    c = Checker(book["slug"])
    slug = book["slug"]

    if index_entry is not None:
        c.check("index entry matches config",
                index_entry == expected_index_entry(book), str(index_entry))

    c.check("top-level key order", list(data.keys()) == TOP_KEYS, str(list(data.keys())))
    c.check("schema_version == 1", data.get("schema_version") == 1)
    exp_book = expected_book_meta(book)
    c.check("book metadata", data.get("book") == exp_book, str(data.get("book")))
    c.check("book key order", list(data.get("book", {}).keys()) == list(exp_book.keys()))
    exp_ed = expected_editions(book, cfg)
    c.check("editions metadata", data.get("editions") == exp_ed, str(data.get("editions")))
    c.check("editions key order",
            list(data.get("editions", {}).keys()) == ["ko", "he"]
            and list(data.get("editions", {}).get("ko", {}).keys()) == list(exp_ed["ko"].keys())
            and list(data.get("editions", {}).get("he", {}).keys()) == list(exp_ed["he"].keys()))
    exp_counts = expected_counts(book)
    c.check("counts match config", data.get("counts") == exp_counts, str(data.get("counts")))
    c.check("counts key order", list(data.get("counts", {}).keys()) == list(exp_counts.keys()))

    chapters = data.get("chapters")
    c.check("chapters is a list", isinstance(chapters, list))
    if not isinstance(chapters, list):
        return c
    c.check("chapter count", len(chapters) == book["chapters"],
            f"{len(chapters)} != {book['chapters']}")

    omit_ko = {tuple(x) for x in book["ko_omitted"]}
    omit_he = {tuple(x) for x in book.get("he_omitted", [])} if book.get("nullable_he") else set()
    qere_cfg = {
        tuple(int(x) for x in k.split(":")): [tuple(p) for p in pairs]
        for k, pairs in book.get("qere", {}).items()
    }
    ketiv_only_cfg = {
        tuple(int(x) for x in k.split(":")): s
        for k, s in book.get("ketiv_only", {}).items()
    }
    nullable = bool(book.get("nullable_he"))
    is_ot = book["testament"] == "OT"

    he_ref_n = merged_n = split_n = 0
    qere_n = qere_pairs_n = ketiv_only_n = 0
    he_note_n = ko_note_n = he_omit_n = ko_omit_n = 0
    bad_verse_shape = bad_verse_value = bad_map = 0
    missing_hebrew = niqqud_missing = bad_ws = sof_missing = 0
    forbidden_hits = 0
    paren, brack, comma, ell = [], [], [], []
    comma_marks = 0
    paseq_by_ch, maqqef_by_ch = [], []
    paseq_marks = maqqef_marks = 0
    rev_nun, puncta = [], []
    no_sof_allowed = {tuple(x) for x in book.get("no_sof_pasuq", [])}

    for i, ch in enumerate(chapters, 1):
        if ch.get("chapter") != i:
            c.check(f"chapter {i} number", False, str(ch.get("chapter")))
        verses = ch.get("verses")
        if not isinstance(verses, list):
            c.check(f"chapter {i} verses list", False)
            continue
        nums = eng.slot_verse_numbers(book, i)
        c.check(f"chapter {i} verse numbers",
                [x.get("v") for x in verses] == nums,
                f"{[x.get('v') for x in verses][:6]} != {nums[:6]}")
        ko_count = sum(1 for x in verses if x.get("ko") is not None)
        he_count = sum(1 for x in verses if x.get("he") is not None)
        om_ko = [v for v in nums if (i, v) in omit_ko]
        om_he = [v for v in nums if (i, v) in omit_he]
        exp_ch = {
            "chapter": i,
            "verse_count": len(nums),
            "ko_count": ko_count,
            "he_count": he_count,
            "omitted_ko_verses": om_ko,
        }
        if nullable:
            exp_ch["omitted_he_verses"] = om_he
        exp_ch["verses"] = verses  # order check only below
        c.check(f"chapter {i} fields",
                ch.get("chapter") == i
                and ch.get("verse_count") == len(verses)
                and ch.get("ko_count") == ko_count
                and ch.get("he_count") == he_count
                and ch.get("omitted_ko_verses") == om_ko
                and (not nullable or ch.get("omitted_he_verses") == om_he),
                str({k: v for k, v in ch.items() if k != "verses"}))
        c.check(f"chapter {i} key order",
                list(ch.keys()) == list(exp_ch.keys()), str(list(ch.keys())))
        c.check(f"chapter {i} slot count",
                len(nums) == book["slot_chapter_verses"][i - 1],
                f"{len(nums)} != {book['slot_chapter_verses'][i - 1]}")
        c.check(f"chapter {i} KRV count",
                ko_count == book["krv_chapter_verses"][i - 1],
                f"{ko_count} != {book['krv_chapter_verses'][i - 1]}")
        exp_he_ch = (book["slot_chapter_verses"][i - 1] if not nullable
                     else book["slot_chapter_verses"][i - 1] - len(om_he))
        c.check(f"chapter {i} he count", he_count == exp_he_ch,
                f"{he_count} != {exp_he_ch}")

        pc = mc = 0
        for x in verses:
            v = x.get("v")
            ref = (i, v)
            ko = x.get("ko")
            he = x.get("he")
            # canonical verse record from the engine
            parts = eng.parts_for(book, i, v) if is_ot else None
            pairs = qere_cfg.get(ref, [])
            konly = ketiv_only_cfg.get(ref)
            expected = eng.build_verse(book, i, v, ko, he, pairs, parts, konly)
            if x != expected:
                bad_verse_value += 1
                if bad_verse_value <= 3:
                    keys = set(x) | set(expected)
                    diff = {k: (x.get(k), expected.get(k)) for k in keys if x.get(k) != expected.get(k)}
                    c.check(f"verse {i}:{v} canonical record", False, str(diff))
            if list(x.keys()) != list(expected.keys()):
                bad_verse_shape += 1
                if bad_verse_shape <= 3:
                    c.check(f"verse {i}:{v} key order", False,
                            f"{list(x.keys())} != {list(expected.keys())}")

            if x.get("ko_omitted") is True:
                ko_omit_n += 1
                if ko is not None:
                    bad_verse_value += 1
            if ko is None:
                if x.get("ko_omitted") is not True:
                    bad_verse_value += 1
            else:
                if not isinstance(ko, str) or not ko.strip():
                    bad_verse_value += 1
                if ko != ko.strip() or "\n" in ko or "  " in ko:
                    bad_ws += 1
                if "(" in ko or ")" in ko:
                    paren.append([i, v])
                if "[" in ko or "]" in ko:
                    brack.append([i, v])
                if "," in ko:
                    comma.append([i, v])
                    comma_marks += ko.count(",")
                if "..." in ko or "…" in ko:
                    ell.append([i, v])
                if any(s in ko for s in eng.FORBIDDEN_STRINGS):
                    forbidden_hits += 1
            if "ko_note" in x:
                ko_note_n += 1

            if nullable:
                if x.get("he_omitted") is True:
                    he_omit_n += 1
                    if he is not None:
                        bad_verse_value += 1
                else:
                    if x.get("he_omitted") is not False:
                        bad_verse_value += 1
                    if he is None:
                        bad_verse_value += 1
            else:
                if "he_omitted" in x:
                    bad_verse_value += 1
                if he is None:
                    bad_verse_value += 1

            if isinstance(he, str):
                if not eng.HEBREW_LETTER_RE.search(he):
                    missing_hebrew += 1
                if not eng.NIQQUD_RE.search(he):
                    niqqud_missing += 1
                if he != he.strip() or "\n" in he or "  " in he:
                    bad_ws += 1
                if not self_ends_sof(he) and ref not in no_sof_allowed:
                    sof_missing += 1
                if any(s in he for s in eng.FORBIDDEN_STRINGS):
                    forbidden_hits += 1
                if eng.PASEQ in he:
                    pc += 1
                    paseq_marks += he.count(eng.PASEQ)
                if eng.MAQQEF in he:
                    mc += 1
                    maqqef_marks += he.count(eng.MAQQEF)
                if eng.REVERSED_NUN in he:
                    rev_nun.append([i, v])
                if eng.PUNCTUM in he or "\u05C5" in he:
                    puncta.append([i, v])

            if "he_ref" in x:
                he_ref_n += 1
                if "+" in x["he_ref"]:
                    merged_n += 1
            if "qere" in x:
                qere_n += 1
                qere_pairs_n += len(pairs) if pairs else 0
            if "ketiv" in x and "qere" not in x:
                ketiv_only_n += 1
            if "he_note" in x:
                he_note_n += 1
                if "나누어 실었습니다" in x["he_note"]:
                    split_n += 1
        paseq_by_ch.append(pc)
        maqqef_by_ch.append(mc)

    c.check("every verse canonical record", bad_verse_value == 0, f"{bad_verse_value} verses")
    c.check("every verse key order", bad_verse_shape == 0, f"{bad_verse_shape} verses")
    c.check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    c.check("every verse has niqqud marks", niqqud_missing == 0, str(niqqud_missing))
    c.check("verse text whitespace clean", bad_ws == 0, str(bad_ws))
    c.check("every verse ends with sof pasuq except exceptions", sof_missing == 0, str(sof_missing))
    c.check("zero prohibited edition strings", forbidden_hits == 0, str(forbidden_hits))

    # feature statistics (config assertions)
    feat = book.get("features", {})
    got_feat = {
        "he_ref_verses": he_ref_n,
        "he_ref_merged": merged_n,
        "split_ref_verses": split_n,
        "qere_verses": qere_n,
        "qere_pairs": qere_pairs_n,
        "ketiv_only_verses": ketiv_only_n,
        "he_note_verses": he_note_n,
        "ko_note_verses": ko_note_n,
        "he_omitted_verses": he_omit_n,
        "ko_omitted_verses": ko_omit_n,
    }
    for k, val in got_feat.items():
        if k in feat:
            c.check(f"feature {k}", feat[k] == val, f"{val} != {feat[k]}")

    # punctuation kept verbatim (1961 text)
    p = book.get("punctuation", {})
    if "paren_verses" in p:
        c.check("parenthesis verses", p["paren_verses"] == paren, str(paren[:5]))
    if "bracket_verses" in p:
        c.check("bracket verses", p["bracket_verses"] == brack, str(brack[:5]))
    if "comma_verses" in p:
        c.check("comma verses", p["comma_verses"] == comma, str(comma[:5]))
        c.check("comma marks", p["comma_marks"] == comma_marks, f"{comma_marks} != {p['comma_marks']}")
    if "ellipsis_verses" in p:
        c.check("ellipsis verses", p["ellipsis_verses"] == ell, str(ell[:5]))

    # Hebrew mark statistics
    m = book.get("he_marks", {})
    c.check("paseq verses by chapter", m.get("paseq_verses_by_chapter") == paseq_by_ch)
    c.check("maqqef verses by chapter", m.get("maqqef_verses_by_chapter") == maqqef_by_ch)
    c.check("paseq marks total", m.get("paseq_marks") == paseq_marks,
            f"{paseq_marks} != {m.get('paseq_marks')}")
    c.check("maqqef marks total", m.get("maqqef_marks") == maqqef_marks,
            f"{maqqef_marks} != {m.get('maqqef_marks')}")
    c.check("reversed nun verses", m.get("reversed_nun_verses") == rev_nun, str(rev_nun[:5]))
    c.check("puncta verses", m.get("puncta_verses") == puncta, str(puncta[:5]))

    # leak walk: only ko null (ko_omitted) and he null (he_omitted) are permitted
    bad_leaks = []
    for path, kind in walk_leaks(data):
        if kind is None and path.endswith(".ko"):
            continue
        if kind is None and path.endswith(".he") and nullable:
            continue
        bad_leaks.append((path, kind))
    c.check("no null/undefined/empty string leaks", not bad_leaks, str(bad_leaks[:5]))
    return c


def self_ends_sof(text: str) -> bool:
    return eng.ends_with_sof_pasuq(text)


def verify_index_global(cfg: dict, index: dict, data_dir: str) -> Checker:
    c = Checker("index")
    c.check("index schema_version == 1", index.get("schema_version") == 1)
    books = index.get("books")
    c.check("index books is a list", isinstance(books, list))
    if not isinstance(books, list):
        return c
    c.check("index has 66 entries", len(books) == 66, str(len(books)))
    c.check("index order matches canonical book order",
            [b.get("code") for b in books] == [b["code"] for b in cfg["books"]],
            str([b.get("code") for b in books])[:200])
    c.check("index has no duplicate code/slug",
            len({b.get("code") for b in books}) == len(books)
            and len({b.get("slug") for b in books}) == len(books))
    expected_files = sorted(f"{b['slug']}.json" for b in cfg["books"])
    actual_files = sorted(
        f for f in os.listdir(data_dir) if f.endswith(".json")
    ) if os.path.isdir(data_dir) else []
    c.check("data/books files match index", actual_files == expected_files,
            f"extra={sorted(set(actual_files) - set(expected_files))[:5]} "
            f"missing={sorted(set(expected_files) - set(actual_files))[:5]}")
    for i, book in enumerate(cfg["books"]):
        if i < len(books):
            c.check(f"index entry {book['slug']}",
                    books[i] == expected_index_entry(book), str(books[i]))
    return c


def verify_book_krv(book: dict, cfg: dict, c: Checker, data: dict, krv_all: dict) -> None:
    conv = krv_all.get(book["code"])
    c.check("KRV source rows present", conv is not None)
    if conv is None:
        return
    is_ot = book["testament"] == "OT"
    omit_ko = {tuple(x) for x in book["ko_omitted"]}
    mism = 0
    seen = set()
    for ch in data["chapters"]:
        i = ch["chapter"]
        for x in ch["verses"]:
            ref = (i, x["v"])
            ko = x.get("ko")
            if ko is None:
                if ref in conv or ref not in omit_ko:
                    mism += 1
            else:
                seen.add(ref)
                if conv.get(ref) != ko:
                    mism += 1
    c.check("KRV text verbatim vs sqlite", mism == 0, str(mism))
    c.check("KRV source rows used exactly", seen == set(conv),
            f"src {len(conv)} used {len(seen)}")
    c.check("KRV row count", len(conv) == book["krv_verses"], str(len(conv)))


def verify_book_wlc_source(book: dict, cfg: dict, c: Checker, data: dict, wlc_path: str) -> None:
    try:
        parsed = eng.load_wlc(wlc_path, book, cfg)
    except eng.EngineError as e:
        c.check("WLC source loads", False, str(e))
        return
    c.check("WLC source loads", True)
    wlc = parsed["verses"]
    c.check("WLC verse count", len(wlc) == book["he_verses"], str(len(wlc)))
    for ch in range(1, len(book["he_chapter_verses"]) + 1):
        got = sum(1 for (cc, _v) in wlc if cc == ch)
        c.check(f"WLC chapter {ch} count", got == book["he_chapter_verses"][ch - 1],
                f"{got} != {book['he_chapter_verses'][ch - 1]}")
    used = []
    mism = 0
    slot_qere = {}
    slot_ketiv = {}
    for ch in data["chapters"]:
        i = ch["chapter"]
        for x in ch["verses"]:
            v = x["v"]
            parts = eng.parts_for(book, i, v)
            if not parts:
                if x.get("he") is not None:
                    mism += 1
                continue
            refs = [(p[0], p[1]) for p in parts]
            if any(r not in wlc for r in refs):
                mism += 1
                continue
            used.extend(refs)
            expected_he = eng.build_he(parts, wlc, parsed["split_parts"])
            if x.get("he") != expected_he:
                mism += 1
            pairs = [q for r in refs for q in parsed["qere_seen"].get(r, [])]
            if pairs:
                slot_qere[(i, v)] = pairs
            konly = " ".join(
                parsed["ketiv_only_seen"][r] for r in refs if r in parsed["ketiv_only_seen"]
            ) or None
            if konly:
                slot_ketiv[(i, v)] = konly
    c.check("WLC text verbatim vs XML (mapped)", mism == 0, str(mism))
    # A WLC verse may be referenced twice only when it is split into a first
    # and a second half across two KRV slots.
    doubled = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            for p in eng.parts_for(book, ch["chapter"], x["v"]):
                if len(p) == 3:
                    doubled.setdefault((p[0], p[1]), []).append(p[2])
    dup_ok = all(sorted(v) == ["first", "second"] for v in doubled.values())
    dups = {r for r in used if used.count(r) > 1}
    c.check("WLC verses used exactly (split halves twice allowed)",
            set(used) == set(wlc) and dups == set(doubled) and dup_ok,
            f"used {len(used)} unique {len(set(used))} src {len(wlc)} dups {len(dups)}")
    exp_qere = {
        tuple(int(x) for x in k.split(":")): [tuple(p) for p in pairs]
        for k, pairs in book.get("qere", {}).items()
    }
    c.check("WLC ketiv/qere expectations", slot_qere == exp_qere,
            f"src {len(slot_qere)} cfg {len(exp_qere)}")
    exp_konly = {
        tuple(int(x) for x in k.split(":")): s
        for k, s in book.get("ketiv_only", {}).items()
    }
    c.check("WLC ketiv-only expectations", slot_ketiv == exp_konly, str(sorted(slot_ketiv.items())[:3]))
    if "qere_only_wlc" in book:
        c.check("WLC qere-only expectations",
                sorted(parsed["qere_only_seen"]) == sorted(tuple(x) for x in book["qere_only_wlc"]))


def verify_book_hebd_source(book: dict, cfg: dict, c: Checker, data: dict, hebd_path: str) -> None:
    try:
        heb_raw, _digest = eng.load_delitzsch(hebd_path, book, cfg)
    except eng.EngineError as e:
        c.check("Delitzsch source loads", False, str(e))
        return
    c.check("Delitzsch source loads", True)
    c.check("Delitzsch verse count", len(heb_raw) == book["he_verses"], str(len(heb_raw)))
    try:
        heb = eng.split_delitzsch_slots(book, heb_raw)
    except eng.EngineError as e:
        c.check("Delitzsch split", False, str(e))
        return
    omit = {tuple(x) for x in book["ko_omitted"]}
    all_slots = {
        (ch["chapter"], x["v"]) for ch in data["chapters"] for x in ch["verses"]
    }
    c.check("Delitzsch slots cover all data slots", set(heb) == all_slots,
            f"src {len(heb)} slots {len(all_slots)}")
    mism = 0
    for ch in data["chapters"]:
        i = ch["chapter"]
        for x in ch["verses"]:
            ref = (i, x["v"])
            if heb.get(ref) != x.get("he"):
                mism += 1
    c.check("Delitzsch text verbatim vs base.osis", mism == 0, str(mism))


def main() -> None:
    global _CFG
    ap = argparse.ArgumentParser(description="한·히 대조 성경 데이터 검증 (66권 통합)")
    ap.add_argument("--book", action="append", metavar="SLUG",
                    help="verify only this book (repeatable); default: all 66")
    ap.add_argument("--config", default=eng.CONFIG_PATH)
    ap.add_argument("--data-dir", default="data/books")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to one book's WLC XML (single --book)")
    ap.add_argument("--wlc-dir", default=None, help="optional directory of WLC XML files (all OT books)")
    ap.add_argument("--hebd", default=None, help="optional path to Delitzsch base.osis (NT)")
    ap.add_argument("-v", "--verbose", action="store_true",
                    help="print every failed check (default: up to 5 per book)")
    args = ap.parse_args()

    cfg = eng.load_config(args.config)
    _CFG = cfg
    if args.book:
        books = [eng.get_book(cfg, name) for name in args.book]
    else:
        books = cfg["books"]

    failures_total = 0
    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    index_by_code = {b.get("code"): b for b in index.get("books", []) if isinstance(b, dict)}

    if not args.book:
        gc = verify_index_global(cfg, index, args.data_dir)
        if gc.ok:
            print(f"PASS: index ({gc.count} checks)")
        else:
            failures_total += len(gc.fails)
            print(f"FAIL: index ({len(gc.fails)}/{gc.count} checks failed)")
            for name, detail in gc.fails[: (len(gc.fails) if args.verbose else 5)]:
                print(f"  FAIL {name} :: {detail}")

    # optional sources prepared once
    krv_all = None
    if args.krv:
        if not os.path.isfile(args.krv):
            print(f"ERROR: KRV sqlite not found: {args.krv}", file=sys.stderr)
            sys.exit(1)
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        try:
            meta = dict(con.execute("SELECT key, value FROM meta").fetchall())
            if meta.get("translation") != "성경전서 개역한글판(1961)":
                print(f"ERROR: unexpected KRV translation meta: {meta.get('translation')!r}",
                      file=sys.stderr)
                sys.exit(1)
            if meta.get("source_sha256") != cfg["sources"]["krv"]["candidate_source_sha256"]:
                print("ERROR: KRV sqlite source_sha256 does not match the pinned source",
                      file=sys.stderr)
                sys.exit(1)
            krv_all = {}
            for code in {b["code"] for b in books}:
                rows = con.execute(
                    "SELECT chapter, verse, text FROM verses WHERE book_code = ?", (code,)
                ).fetchall()
                krv_all[code] = {(int(c), int(v)): t for c, v, t in rows}
        finally:
            con.close()

    wlc_index = {}
    if args.wlc_dir:
        if not os.path.isdir(args.wlc_dir):
            print(f"ERROR: --wlc-dir is not a directory: {args.wlc_dir}", file=sys.stderr)
            sys.exit(1)
        for name in os.listdir(args.wlc_dir):
            path = os.path.join(args.wlc_dir, name)
            if os.path.isfile(path):
                wlc_index.setdefault(eng.sha256_file(path), path)

    if args.wlc and len(books) > 1:
        print("ERROR: --wlc takes a single book XML; use --wlc-dir for multiple books",
              file=sys.stderr)
        sys.exit(1)

    total_checks = 0
    passed = 0
    for book in books:
        slug = book["slug"]
        path = os.path.join(args.data_dir, f"{slug}.json")
        if not os.path.isfile(path):
            failures_total += 1
            print(f"FAIL: {slug} — data file missing: {path}")
            continue
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        c = verify_book_default(book, cfg, data, index_by_code.get(book["code"]))
        if args.krv:
            verify_book_krv(book, cfg, c, data, krv_all)
        if args.wlc and book["testament"] == "OT":
            verify_book_wlc_source(book, cfg, c, data, args.wlc)
        if args.wlc_dir and book["testament"] == "OT":
            wlc_path = wlc_index.get(book["wlc_sha256"])
            if not wlc_path:
                c.check("WLC file found in --wlc-dir", False, book["wlc_sha256"])
            else:
                verify_book_wlc_source(book, cfg, c, data, wlc_path)
        if args.hebd and book["testament"] == "NT":
            verify_book_hebd_source(book, cfg, c, data, args.hebd)

        total_checks += c.count
        if c.ok:
            passed += 1
            print(f"PASS: {slug} ({c.count} checks)")
        else:
            failures_total += len(c.fails)
            print(f"FAIL: {slug} ({len(c.fails)}/{c.count} checks failed)")
            shown = c.fails if args.verbose else c.fails[:5]
            for name, detail in shown:
                print(f"  FAIL {name} :: {detail}")

    n = len(books)
    if failures_total == 0:
        print(f"Summary: {passed}/{n} books passed ({total_checks} checks)")
        print("RESULT: PASS")
    else:
        print(f"Summary: {passed}/{n} books passed, failed books: {n - passed}")
        print("RESULT: FAIL")
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except eng.EngineError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
