#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Ezekiel data (data/books/ezk.json) — full book 1..48.

Loaded state: chapters 1..48 — the COMPLETE Ezekiel (is_partial false,
total_chapters 48 — 1,271 slots = 1,271 KRV rows = 1,271 he slot texts over
1,273 WLC verses: WLC 1..48 = 1,273 verses, every one used once; two merged
slots 24:4 and 25:2 take two WLC verses each). This file audits the loaded
1..N state (N = 48, batch 3 complete; the earlier 20- and 40-chapter batch
states are also supported). BATCH_BOUNDARIES = (20, 40, 48).

Versification (slot key = 개역한글 chapter:verse):
  * chapters 1..19 are 1:1 with WLC 4.20 Ezek.xml.
  * chapter 20→21 boundary — WLC has 44 verses in ch20 and 37 in ch21:
    개역한글 20:1..44 = WLC 20:1..44 (1:1) ·
    개역한글 20:45..49 = WLC 21:1..5 (WLC 21:1..5 carry KJV:Ezek.20.45..20.49;
    he_ref "21:1".."21:5") ·
    개역한글 21:1..32 = WLC 21:6..37 (WLC 21:6..37 carry KJV:Ezek.21.1..
    KJV:Ezek.21.32; he_ref "21:6".."21:37").
  * chapters 22..23 are 1:1 with WLC.
  * chapter 24 — 개역한글 prints 24:5 as 「상동」 (pinned sqlite has 26 rows:
    1..4, 6..27; KLCCL prints 24:5 as "[4절과 같음]"); KRV 24:4 carries
    KJV 24:4+24:5 = WLC 24:4+24:5 → slot 24:4 = WLC 24:4+24:5 (he_ref
    "24:4+24:5", two sof pasuq); 24:5 is not a slot; 24:1..3 and 24:6..27 are 1:1.
  * chapter 25 — 개역한글 prints 25:3 as 「상동」 (pinned sqlite has 16 rows:
    1, 2, 4..17; KLCCL prints KJV 25:2 and 25:3 as two verses whose joined text
    is 개역한글 25:2); KRV 25:2 carries KJV 25:2+25:3 = WLC 25:2+25:3 → slot
    25:2 = WLC 25:2+25:3 (he_ref "25:2+25:3", two sof pasuq); 25:3 is not a
    slot; 25:1 and 25:4..17 are 1:1.
  * chapters 26..48 are 1:1 with WLC.
  → 39 he_ref slots in 1..48: 20:45..49 (5) · 21:1..32 (32) · 24:4 · 25:2.
    Batch 3 (41..48) adds no he_ref (211/211 verses are 1:1).
  * No ko_omitted slot and no he_omitted verse in 1..48.
  * WLC chapter counts (whole book): 28, 10, 27, 17, 17, 14, 27, 18, 11, 22,
    25, 28, 23, 23, 8, 63, 24, 32, 14, 44, 37, 31, 49, 27, 17, 21, 36, 26, 21,
    26, 18, 32, 33, 31, 15, 38, 28, 23, 29, 49, 26, 20, 27, 31, 25, 24, 23, 35
    (1,273). KRV chapter counts (whole book, pinned sqlite): the same except
    ch20 49 (WLC 44) · ch21 32 (WLC 37) · ch24 26 (WLC 27) · ch25 16 (WLC 17)
    (1,271 rows).

Batch 3 (41..48) and full-book specifics:
  * 1,271 slots = KRV 1,271 rows = he 1,271 slot texts over 1,273 WLC verses
    used (24:4 and 25:2 each take 2 WLC verses). Batch 1 (1..20): 480 slots
    over 480 WLC verses (WLC 1..20 475 + 21:1..5 5). Batch 2 (1..40): 1,060
    slots over 1,062 WLC verses. Batch 3 (41..48): 211 slots over 211 WLC
    verses (all 1:1; 장별 26, 20, 27, 31, 25, 24, 23, 35).
  * ketiv/qere 1..48: 98 verses / 133 pairs = 1..20 31/38 + 21..40 44/69 +
    41..48 23/26 (41:8 · 41:15 · 42:9 two · 42:14 · 42:16 · 43:11 two ·
    43:16 · 43:26 · 44:5 · 44:24 two · 45:3 · 45:5 · 46:9 · 46:15 · 46:19 ·
    47:8 · 47:10 · 47:11 · 47:12 · 48:14 · 48:15 · 48:18 · 48:21).
    One ketiv-only verse: WLC 48:16 (empty qere reading <rdg type="x-qere"/> —
    ketiv חמש stays in `he` unpointed; `ketiv` + `he_note` only, no `qere`).
    No qere-only verse anywhere in 1..48.
  * WLC marks 1..48: every slot ends with sof pasuq except slot 33:20 (WLC
    33:20 — the whole book's only verse without sof pasuq in the source;
    1,270/1,271 slots) · paseq 121 slots / 136 marks (1..20: 38/41; 21..40:
    47/54; 41..48: 36/41, by chapter 10, 4, 2, 0, 1, 0, 4, 15; 41:16 · 42:13 ·
    47:12 carry two each and 48:21 carries three) · maqqef 1,039 slots / 2,352
    marks (1..20: 398/916; 21..40: 472/1,016; 41..48: 169/420, by chapter 18,
    16, 21, 28, 19, 17, 21, 29) · no reversed nun (U+05C6) · puncta
    extraordinaria (U+05C4/U+05C5) at 41:20 (5 × U+05C4) and 46:22
    (7 × U+05C4) — the book's only two, both U+05C4 (no U+05C5) · no large
    letter · no small letter · no suspended letter · no x-ketiv layout <seg>.
    x-pe 71 and x-samekh 113 over the used WLC verses 1..48 (41..48: x-pe 4,
    x-samekh 11) are paragraph markers (not verse text, skipped).
  * WLC `<note>` over the used WLC verses 1..48: 211 = 134 variant + 40
    editorial (n="1" 13 · "c" 6 · "q" 8 · "v" 3 · "a" 3 · "k" 2 · "n" 2 ·
    "4" 2 · "p" 1) + 37 KJV markers (WLC 21:1..5 KJV:Ezek.20.45..20.49 = slots
    20:45..49 · WLC 21:6..37 KJV:Ezek.21.1..21.32 = slots 21:1..32). 1..20: 56
    = 38 variant + 13 editorial + 5 KJV; 21..40: 119 = 69 variant + 18
    editorial + 32 KJV; 41..48: 36 = 27 variant + 9 editorial (n="q" 3 ·
    "4" 2 · "n" 2 · "k" 1 · "1" 1) + 0 KJV. No mid-verse KJV marker split.
  * 개역한글(1961) punctuation 1..48: commas in 26 verses (38 commas: 1..20 ten
    verses 19 commas; 21..40 fifteen verses 17 commas — 25:2 · 35:8 carry two
    each; 41..48 one verse 43:7 carrying two); parenthesis verses 4 — 20:29
    ("(그것을 오늘날까지 바마라 일컫느니라)") · 41:16 ("(창은 이미
    닫히었더라)") · 43:13 ("(한 자는 팔꿈치에서부터 손가락에 이르고 한 손바닥
    넓이가 더한 것이라)") · 45:14 ("(십 밧은 한 호멜이라)"); no square
    bracket, period, ellipsis, 낫표 or `셀라`.

Checks (exit non-zero on any failure):
  1. index.json EZK entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, chapters 48, total_chapters 48, is_partial false,
     verse_slots 1271) + ezk.json structure, chapters 1..48, slot verse numbers
     (ch24 skips 5, ch25 skips 3); GEN .. LAM (first twenty-five OT books)
     unchanged and LAM still twenty-fifth; EZK twenty-sixth (index 25, after
     LAM, before the New Testament); the 27 NT entries (MAT .. REV) present,
     in order and untouched; index has 53 book entries (26 OT + 27 NT) and no
     partial book.
  2. No "undefined"/"null"/"empty-string leaks"; no ko_omitted and no
     he_omitted verse anywhere in Ezekiel 1..48.
  3. Every verse carries Hebrew letters and niqqud/cantillation marks;
     every slot ends with sof pasuq except 33:20; paseq/maqqef slot counts by
     chapter; no reversed nun / large / small / suspended letter; puncta
     extraordinaria at 41:20 and 46:22 only.
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has 1,271 Ezekiel rows (whole book; all 1,271 in 1..48).
  5. Hebrew text is verbatim identical to the reading text parsed from the
     pinned WLC Ezek.xml (openscriptures/morphhb, when --wlc is given) under
     the versification-aware slot → WLC mapping. The 1,273 WLC verses are each
     used once over 1,271 slots (24:4 = WLC 24:4+24:5, 25:2 = WLC 25:2+25:3).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language
     text).
  7. Totals match the pinned source (1,271 slots = KRV 1,271 rows = he 1,271
     slot texts over WLC 1,273 verses; 48 of 48 chapters, complete); he_ref 39
     slots (20:45..49 · 21:1..32 · 24:4 · 25:2); paseq 121 slots / 136 marks;
     maqqef 1,039 slots / 2,352 marks; ketiv/qere 98 verses / 133 pairs;
     ketiv-only 1 (48:16); qere-only 0.
  8. Punctuation printed in the 1961 text is kept verbatim: comma in 26
     verses (38 commas); parenthesis in 20:29 · 41:16 · 43:13 · 45:14; no
     square bracket, period, 낫표, ellipsis or `셀라`.
  9. Ketiv/qere: 98 slots carry 133 ketiv/qere pairs; `he` carries the qere
     reading and the verse keeps ketiv, qere and he_note fields. 48:16 is
     ketiv-only (ketiv חמש in `he`, ketiv + he_note fields, no qere).
 10. Versification: 39 slots carry a he_ref verse-number note — 20:45..49 =
     WLC 21:1..5, 21:1..32 = WLC 21:6..37, 24:4 = WLC 24:4+24:5, 25:2 = WLC
     25:2+25:3. Everything else in 1..48 is 1:1 with WLC.
 11. Complete state: 48/48 chapters, is_partial false, total_chapters 48 in
     data and index (all 53 books complete — no partial book in the index).

Usage:
  python3 scripts/verify_ezk_data.py \\
      --data data/books/ezk.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Ezek.xml
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import unicodedata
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
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

EXPECTED_WLC_COMMIT = "2408955b1f3a1ea8acfdf5f51155674917e491b0"
EXPECTED_WLC_EZK_SHA256 = "90bf8adfa66b2f6695c702263fe668755c99c6afc386202c12de4f704f5d4e46"
EXPECTED_KRV_SOURCE_SHA256 = "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_HE_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 1273      # whole book (Ezek.xml)
EXPECTED_KRV_VERSES = 1271      # whole book (pinned sqlite)
TOTAL_CHAPTERS = 48
BATCH_CHAPTERS = 48
BATCH_BOUNDARIES = (20, 40, 48)
# WLC Ezek.xml chapter verse counts (WLC numbering, all 48 chapters, 1,273 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    28, 10, 27, 17, 17, 14, 27, 18, 11, 22,
    25, 28, 23, 23, 8, 63, 24, 32, 14, 44,
    37, 31, 49, 27, 17, 21, 36, 26, 21, 26,
    18, 32, 33, 31, 15, 38, 28, 23, 29, 49,
    26, 20, 27, 31, 25, 24, 23, 35,
]
# KRV 1961 chapter verse counts (pinned sqlite, 1,271 rows; ch20 49 vs WLC 44 ·
# ch21 32 vs WLC 37 — the 20→21 and 21:1→21:6 shifts; ch24 26 vs WLC 27 (prints
# 24:5 「상동」) and ch25 16 vs WLC 17 (prints 25:3 「상동」)).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    28, 10, 27, 17, 17, 14, 27, 18, 11, 22,
    25, 28, 23, 23, 8, 63, 24, 32, 14, 49,
    32, 31, 49, 26, 16, 21, 36, 26, 21, 26,
    18, 32, 33, 31, 15, 38, 28, 23, 29, 49,
    26, 20, 27, 31, 25, 24, 23, 35,
]
# 개역한글(1961) printed verse numbers that are not slots: 24:5 and 25:3 are
# 「상동」 (pinned sqlite has 26 rows for ch24: 1..4, 6..27; 16 rows for ch25:
# 1, 2, 4..17). KRV 24:4 carries KJV 24:4+24:5 = WLC 24:4+24:5 and KRV 25:2
# carries KJV 25:2+25:3 = WLC 25:2+25:3 (MERGED_VERSE_SLOTS).
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {24: (5,), 25: (3,)}
# Slot counts by 개역한글 chapter·verse number (KRV rows + ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips 「상동」)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# Slots that do NOT end with sof pasuq: 33:20 only — the whole book's only
# WLC verse without sof pasuq in the source (batch 2; none in 1..20).
EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = [(33, 20)]

# WLC verses outside chapters 1..upto that the slot mapping still uses:
# 개역한글 20:45..49 = WLC 21:1..5 (WLC 21:1..5 carry KJV:Ezek.20.45..20.49).
# For upto >= 21 they are inside chapters 1..upto, so nothing extra is needed.
def expected_wlc_extra_used(upto: int) -> set[tuple[int, int]]:
    if upto < 21:
        return {(21, n) for n in range(1, 6)}
    return set()


KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
MAQQEF = "\u05BE"
PASEQ = "\u05C0"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Merged slots (slot = WLC part list): 개역한글 carries two KJV verses in one
# printed verse (the next printed number is 「상동」).
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    (24, 4): ((24, 4), (24, 5)),
    (25, 2): ((25, 2), (25, 3)),
}


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s)."""
    if ch <= 19:
        return ((ch, v),)
    if ch == 20:
        if v <= 44:
            return ((20, v),)
        return ((21, v - 44),)
    if ch == 21:
        return ((21, v + 5),)
    if (ch, v) in MERGED_VERSE_SLOTS:
        return MERGED_VERSE_SLOTS[(ch, v)]
    if ch <= TOTAL_CHAPTERS:
        return ((ch, v),)
    raise SystemExit(f"chapter {ch} is not mapped (chapters 1..{TOTAL_CHAPTERS} only)")


def wlc_ref_label(parts: tuple) -> str:
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# Versification: 39 he_ref slots in 1..48 — 20:45..49 = WLC 21:1..5 · 21:1..32 =
# WLC 21:6..37 · 24:4 = WLC 24:4+24:5 · 25:2 = WLC 25:2+25:3. Batch 3
# (41..48) adds none: all 211 verses there are 1:1 with WLC.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _p = wlc_parts_for(_ch, _v)
        if _p != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_p)

# WLC KJV notes over the used WLC verses (all 37 are in WLC 21):
# WLC 21:1..5 KJV:Ezek.20.45..20.49 (= slots 20:45..49) and WLC 21:6..37
# KJV:Ezek.21.1..21.32 (= slots 21:1..32).
EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {
    (21, n): f"KJV:Ezek.20.{n + 44}" for n in range(1, 6)
}
for _n in range(1, 33):
    EXPECTED_KJV_NOTES[(21, _n + 5)] = f"KJV:Ezek.21.{_n}"
# WLC <note> stats over the used WLC verses by loaded chapters:
# loaded -> (total, KJV, variant, editorial, exegesis).
EXPECTED_NOTE_STATS: dict[int, tuple[int, int, int, int, int]] = {
    20: (56, 5, 38, 13, 0),
    40: (175, 37, 107, 31, 0),
    48: (211, 37, 134, 40, 0),
}
# WLC ketiv/qere over the used WLC verses by loaded chapters: verses / pairs.
# 41..48: 23 verses / 26 pairs (42:9 · 43:11 · 44:24 have two pairs each).
# (The ketiv-only verse 48:16 has a variant note with an empty qere reading and
# is not counted in the pair list.)
EXPECTED_QERE_COUNTS: dict[int, tuple[int, int]] = {20: (31, 38), 40: (75, 107), 48: (98, 133)}
# WLC paragraph markers x-pe / x-samekh over the used WLC verses by loaded chapters.
# 41..48: x-pe 4 · x-samekh 11 (footer of the whole book: 71 / 113).
EXPECTED_PE_SAMEKH: dict[int, tuple[int, int]] = {20: (37, 38), 40: (67, 102), 48: (71, 113)}
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 8): [("וידו", "וִידֵ֣י")],
    (3, 15): [("ואשר", "וָֽאֵשֵׁ֔ב")],
    (4, 6): [("הימיני", "הַיְמָנִי֙")],
    (4, 15): [("צפועי", "צְפִיעֵ֣י")],
    (6, 3): [("ולגאית", "וְלַגֵּאָי֗וֹת")],
    (7, 2): [("ארבעת", "אַרְבַּ֖ע")],
    (7, 21): [("וחללה", "וְחִלְּלֽוּהוּ")],
    (8, 6): [("מהם", "מָ֣ה הֵ֣ם")],
    (9, 4): [("אלו", "אֵלָ֔יו")],
    (9, 5): [("על", "אַל"), ("עיניכם", "עֵינְכֶ֖ם")],
    (9, 11): [("כאשר", "כְּכֹ֖ל אֲשֶׁ֥ר")],
    (12, 14): [("עזרה", "עֶזְר֛וֹ")],
    (14, 4): [("בה", "בָ֖א")],
    (14, 14): [("דנאל", "דָּנִיֵּ֣אל")],
    (14, 20): [("דנאל", "דָּנִיֵּ֣אל")],
    (16, 13): [("ששי", "שֵׁ֤שׁ"), ("אכלתי", "אָכָ֑לְתְּ")],
    (16, 18): [("נתתי", "נָתַ֖תְּ")],
    (16, 20): [("מתזנתך", "מִתַּזְנוּתָֽיִךְ")],
    (16, 22): [("זכרתי", "זָכַ֖רְתְּ")],
    (16, 25): [("תזנתך", "תַּזְנוּתָֽיִךְ")],
    (16, 31): [("עשיתי", "עָשִׂ֖ית"), ("הייתי", "הָיִ֥ית")],
    (16, 43): [("זכרתי", "זָכַרְתְּ֙"), ("עשיתי", "עָשִׂית֙")],
    (16, 47): [("עשיתי", "עָשִׂ֑ית")],
    (16, 51): [("אחותך", "אֲחוֹתַ֔יִךְ"), ("עשיתי", "עָשִֽׂית")],
    (16, 53): [("שבית", "שְׁב֤וּת"), ("שבית", "שְׁב֥וּת"), ("ושבית", "וּשְׁב֥וּת")],
    (16, 59): [("ועשית", "וְעָשִׂ֥יתִי")],
    (17, 21): [("מברחו", "מִבְרָחָ֤יו")],
    (18, 20): [("רשע", "הָרָשָׁ֖ע")],
    (18, 21): [("חטאתו", "חַטֹּאתָיו֙")],
    (18, 24): [("צדקתו", "צִדְקֹתָ֤יו")],
    (18, 28): [("וישוב", "וַיָּ֔שָׁב")],
    # ---- batch 2: 21..40 (44 verses / 69 pairs) ----
    (21, 23): [("כקסום", "כִּקְסָם")],
    (22, 18): [("לסוג", "לְסִ֑יג")],
    (23, 14): [("כשדיים", "כַשְׂדִּ֔ים")],
    (23, 16): [("ותעגב", "וַתַּעְגְּבָ֥ה")],
    (23, 42): [("סובאים", "סָבָאִ֖ים")],
    (23, 43): [("עת", "עַתָּ֛ה"), ("יזנה", "יִזְנ֥וּ")],
    (24, 2): [("כתוב", "כְּתָב")],
    (25, 7): [("לבג", "לְבַז֙")],
    (25, 9): [("וקריתמה", "וְקִרְיָתָֽיְמָה")],
    (27, 3): [("הישבתי", "הַיֹּשֶׁ֨בֶת֙")],
    (27, 6): [("כתים", "כִּתִּיִּֽים")],
    (27, 15): [("והובנים", "וְהָבְנִ֔ים")],
    (28, 3): [("מדנאל", "מִדָּֽנִיֵּ֑אל")],
    (29, 4): [("חחיים", "חַחִים֙")],
    (29, 7): [("בכפך", "בַכַּף֙")],
    (30, 16): [("תחיל", "תָּחוּל֙")],
    (31, 5): [("פארתו", "פֹארֹתָ֛יו")],
    (32, 31): [("המונה", "הֲמוֹנ֑וֹ")],
    (32, 32): [("חתיתו", "חִתִּיתִ֖י")],
    (33, 13): [("צדקתו", "צִדְקֹתָיו֙")],
    (33, 16): [("חטאתו", "חַטֹּאתָיו֙")],
    (35, 9): [("תישבנה", "תָשֹׁ֑בְנָה")],
    (35, 12): [("שממה", "שָׁמֵ֑מוּ")],
    (36, 13): [("אתי", "אָ֑תְּ"), ("גויך", "גּוֹיַ֖יִךְ")],
    (36, 14): [("וגויך", "וְגוֹיַ֖יִךְ"), ("תכשלי", "תְשַׁכְּלִי")],
    (36, 15): [("וגויך", "וְגוֹיַ֨יִךְ֙")],
    (37, 16): [("חברו", "חֲבֵרָ֑יו"), ("חברו", "חֲבֵרָֽיו")],
    (37, 19): [("חברו", "חֲבֵרָ֑יו")],
    (37, 22): [("יהיה", "יִֽהְיוּ")],
    (39, 25): [("שבית", "שְׁב֣וּת")],
    (40, 6): [("במעלותו", "בְּמַֽעֲלוֹתָ֑יו")],
    (40, 9): [("ואילו", "וְאֵילָ֖יו")],
    (40, 15): [("היאתון", "הָֽאִית֔וֹן")],
    (40, 21): [("ותאו", "וְתָאָ֗יו"), ("ואילו", "וְאֵילָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙")],
    (40, 22): [("וחלונו", "וְחַלּוֹנָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ותמרו", "וְתִ֣מֹרָ֔יו"), ("ואילמו", "וְאֵֽילַמָּ֖יו")],
    (40, 24): [("אילו", "אֵילָיו֙"), ("ואילמו", "וְאֵ֣ילַמָּ֔יו")],
    (40, 25): [("ולאילמו", "וּלְאֵֽילַמָּיו֙")],
    (40, 26): [("עלותו", "עֹֽלוֹתָ֔יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("אילו", "אֵילָֽיו")],
    (40, 29): [("ותאו", "וְתָאָ֞יו"), ("ואילו", "וְאֵילָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ולאלמו", "וּלְאֵלַמָּ֖יו")],
    (40, 31): [("אילו", "אֵילָ֑יו"), ("מעלו", "מַעֲלָֽיו")],
    (40, 33): [("ותאו", "וְתָאָ֞יו"), ("ואלו", "וְאֵלָ֤יו"), ("ואלמו", "וְאֵֽלַמָּיו֙"), ("ולאלמו", "וּלְאֵלַמָּ֖יו")],
    (40, 34): [("ואלמו", "וְאֵלַמָּ֗יו"), ("אלו", "אֵלָ֖יו"), ("מעלו", "מַעֲלָֽיו")],
    (40, 36): [("תאו", "תָּאָיו֙"), ("אלו", "אֵלָ֣יו"), ("ואלמו", "וְאֵֽלַמָּ֔יו")],
    (40, 37): [("ואילו", "וְאֵילָ֗יו"), ("אילו", "אֵילָ֖יו"), ("מעלו", "מַעֲלָֽיו")],
    # ---- batch 3: 41..48 (23 verses / 26 pairs) ----
    (41, 8): [("מיסדות", "מוּסְד֤וֹת")],
    (41, 15): [("ואתוקיהא", "וְאַתִּיקֶ֛יהָא")],
    (42, 9): [("ומתחתה לשכות", "וּמִתַּ֖חַת הַלְּשָׁכ֣וֹת"), ("המבוא", "הַמֵּבִיא֙")],
    (42, 14): [("ילבשו", "וְלָבְשׁוּ֙")],
    (42, 16): [("אמות", "מֵא֥וֹת")],
    (43, 11): [("צורתי", "צ֨וּרֹתָ֤יו"), ("תורתו", "תּוֹרֹתָיו֙")],
    (43, 16): [("והאראיל", "וְהָאֲרִיאֵ֗ל")],
    (43, 26): [("ידו", "יָדָֽיו")],
    (44, 5): [("תורתו", "תּֽוֹרֹתָ֑יו")],
    (44, 24): [("לשפט", "לְמִשְׁפָּ֔ט"), ("ושפטהו", "יִשְׁפְּט֑וּהוּ")],
    (45, 3): [("חמש", "חֲמִשָּׁ֤ה")],
    (45, 5): [("יהיה", "וְֽהָיָ֡ה")],
    (46, 9): [("יצאו", "יֵצֵֽא")],
    (46, 15): [("ועשו", "יַעֲשׂ֨וּ")],
    (46, 19): [("בירכתם", "בַּיַּרְכָתַ֖יִם")],
    (47, 8): [("ונרפאו", "וְנִרְפּ֥וּ")],
    (47, 10): [("יעמדו", "עָמְד֨וּ")],
    (47, 11): [("בצאתו", "בִּצֹּאתָ֧יו")],
    (47, 12): [("והיו", "וְהָיָ֤ה")],
    (48, 14): [("יעבור", "יַעֲבִ֖יר")],
    (48, 15): [("בתוכה", "בְּתוֹכֽוֹ")],
    (48, 18): [("תבואתה", "תְבֽוּאָתוֹ֙")],
    (48, 21): [("בתוכה", "בְּתוֹכֽוֹ")],
}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
# Ketiv-only verse: WLC 48:16 — <rdg type="x-qere"/> is empty, so the ketiv
# word חמש stays in `he` unpointed and the verse has ketiv + he_note, no qere.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {
    (48, 16): "חמש",
}
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [(20, 29), (41, 16), (43, 13), (45, 14)]
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (2, 3), (6, 13), (7, 5), (7, 6), (7, 11), (14, 14), (14, 20), (16, 13),
    (16, 17), (19, 13),
    (21, 30), (23, 6), (23, 23), (24, 6), (24, 23), (25, 2), (27, 21), (28, 4),
    (33, 30), (35, 8), (37, 7), (40, 22), (40, 26), (40, 34), (40, 37),
    (43, 7),
]
EXPECTED_COMMA_MARKS = 38
# Comma count per verse (slot) — 26 verses: 25:2 · 35:8 · 43:7 carry two each,
# the rest one (6:13 five, 14:14 three, 7:6 · 7:11 · 14:20 two).
EXPECTED_COMMA_PER_VERSE: dict[tuple[int, int], int] = {
    (2, 3): 1, (6, 13): 5, (7, 5): 1, (7, 6): 2, (7, 11): 2, (14, 14): 3,
    (14, 20): 2, (16, 13): 1, (16, 17): 1, (19, 13): 1,
    (21, 30): 1, (23, 6): 1, (23, 23): 1, (24, 6): 1, (24, 23): 1, (25, 2): 2,
    (27, 21): 1, (28, 4): 1, (33, 30): 1, (35, 8): 2, (37, 7): 1, (40, 22): 1,
    (40, 26): 1, (40, 34): 1, (40, 37): 1, (43, 7): 2,
}
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = []
EXPECTED_SELA_VERSES: list[tuple[int, int]] = []

# Per-chapter slot counts carrying paseq / maqqef (slot chapters 1..48, data).
EXPECTED_PASEQ_BY_CHAPTER = [
    2, 0, 3, 1, 2, 1, 1, 4, 3, 1, 0, 1, 3, 3, 0, 3, 3, 1, 0, 6,
    3, 1, 0, 3, 0, 2, 0, 2, 2, 1, 0, 1, 2, 2, 1, 3, 2, 6, 3, 13,
    10, 4, 2, 0, 1, 0, 4, 15,
]
EXPECTED_MAQQEF_BY_CHAPTER = [
    16, 9, 25, 15, 14, 10, 22, 17, 9, 17, 21, 25, 20, 20, 7, 48, 22, 27, 8, 46,
    28, 24, 33, 24, 14, 11, 22, 22, 20, 24, 16, 31, 26, 25, 14, 31, 26, 20, 25, 36,
    18, 16, 21, 28, 19, 17, 21, 29,
]
EXPECTED_PASEQ_MARKS: dict[int, int] = {20: 41, 40: 95, 48: 136}
EXPECTED_MAQQEF_MARKS: dict[int, int] = {20: 916, 40: 1932, 48: 2352}
# paseq slots 1..48 (121: 38 in 1..20 + 47 in 21..40 + 36 in 41..48).
EXPECTED_PASEQ_SLOTS: list[tuple[int, int]] = [
    (1, 1), (1, 27), (3, 6), (3, 13), (3, 27), (4, 9), (5, 1), (5, 7), (6, 13), (7, 11),
    (8, 1), (8, 3), (8, 6), (8, 10), (9, 2), (9, 3), (9, 11), (10, 2), (12, 25), (13, 11),
    (13, 18), (13, 20), (14, 4), (14, 6), (14, 21), (16, 14), (16, 43), (16, 52), (17, 3), (17, 9),
    (17, 24), (18, 20), (20, 1), (20, 30), (20, 32), (20, 39), (20, 40), (20, 47),
    (21, 15), (21, 19), (21, 22), (22, 11), (24, 6), (24, 17), (24, 21), (26, 15), (26, 16), (28, 2),
    (28, 25), (29, 3), (29, 12), (30, 22), (32, 24), (33, 11), (33, 25), (34, 2), (34, 8), (35, 12),
    (36, 5), (36, 6), (36, 36), (37, 2), (37, 9), (38, 8), (38, 10), (38, 13), (38, 14), (38, 18),
    (38, 19), (39, 9), (39, 11), (39, 17), (40, 1), (40, 5), (40, 6), (40, 14), (40, 16), (40, 17),
    (40, 25), (40, 29), (40, 30), (40, 33), (40, 36), (40, 43), (40, 47),
    (41, 5), (41, 6), (41, 7), (41, 8), (41, 10), (41, 11), (41, 12), (41, 16), (41, 17), (41, 19),
    (42, 10), (42, 13), (42, 15), (42, 20), (43, 8), (43, 12), (45, 1),
    (47, 9), (47, 12), (47, 16), (47, 17),
    (48, 1), (48, 2), (48, 3), (48, 4), (48, 5), (48, 6), (48, 7), (48, 18), (48, 21), (48, 22),
    (48, 24), (48, 25), (48, 26), (48, 27), (48, 35),
]

EXPECTED_OT_ENTRIES = [
    {"code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT", "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533, "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT", "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213, "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT", "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859, "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT", "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288, "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT", "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959, "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT", "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658, "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JDG", "slug": "jdg", "name": "사사기", "name_en": "Judges", "testament": "OT", "chapters": 21, "total_chapters": 21, "is_partial": False, "verse_slots": 618, "ko_verses": 618, "he_verses": 618, "path": "data/books/jdg.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "RUT", "slug": "rut", "name": "룻기", "name_en": "Ruth", "testament": "OT", "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 85, "ko_verses": 85, "he_verses": 85, "path": "data/books/rut.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1SA", "slug": "1sa", "name": "사무엘상", "name_en": "1 Samuel", "testament": "OT", "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 809, "ko_verses": 809, "he_verses": 809, "path": "data/books/1sa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2SA", "slug": "2sa", "name": "사무엘하", "name_en": "2 Samuel", "testament": "OT", "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 695, "ko_verses": 695, "he_verses": 695, "path": "data/books/2sa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1KI", "slug": "1ki", "name": "열왕기상", "name_en": "1 Kings", "testament": "OT", "chapters": 22, "total_chapters": 22, "is_partial": False, "verse_slots": 816, "ko_verses": 816, "he_verses": 816, "path": "data/books/1ki.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT", "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719, "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1CH", "slug": "1ch", "name": "역대상", "name_en": "1 Chronicles", "testament": "OT", "chapters": 29, "total_chapters": 29, "is_partial": False, "verse_slots": 942, "ko_verses": 941, "he_verses": 942, "path": "data/books/1ch.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT", "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822, "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT", "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280, "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT", "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406, "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT", "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167, "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOB", "slug": "job", "name": "욥기", "name_en": "Job", "testament": "OT", "chapters": 42, "total_chapters": 42, "is_partial": False, "verse_slots": 1068, "ko_verses": 1068, "he_verses": 1068, "path": "data/books/job.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "PSA", "slug": "psa", "name": "시편", "name_en": "Psalms", "testament": "OT", "chapters": 150, "total_chapters": 150, "is_partial": False, "verse_slots": 2457, "ko_verses": 2457, "he_verses": 2457, "path": "data/books/psa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "PRO", "slug": "pro", "name": "잠언", "name_en": "Proverbs", "testament": "OT", "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 915, "ko_verses": 915, "he_verses": 915, "path": "data/books/pro.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "ECC", "slug": "ecc", "name": "전도서", "name_en": "Ecclesiastes", "testament": "OT", "chapters": 12, "total_chapters": 12, "is_partial": False, "verse_slots": 222, "ko_verses": 222, "he_verses": 222, "path": "data/books/ecc.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "SNG", "slug": "sng", "name": "아가", "name_en": "Song of Songs", "testament": "OT", "chapters": 8, "total_chapters": 8, "is_partial": False, "verse_slots": 118, "ko_verses": 118, "he_verses": 118, "path": "data/books/sng.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "ISA", "slug": "isa", "name": "이사야", "name_en": "Isaiah", "testament": "OT", "chapters": 66, "total_chapters": 66, "is_partial": False, "verse_slots": 1289, "ko_verses": 1289, "he_verses": 1289, "path": "data/books/isa.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JER", "slug": "jer", "name": "예레미야", "name_en": "Jeremiah", "testament": "OT", "chapters": 52, "total_chapters": 52, "is_partial": False, "verse_slots": 1360, "ko_verses": 1360, "he_verses": 1360, "path": "data/books/jer.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LAM", "slug": "lam", "name": "예레미야애가", "name_en": "Lamentations", "testament": "OT", "chapters": 5, "total_chapters": 5, "is_partial": False, "verse_slots": 154, "ko_verses": 154, "he_verses": 154, "path": "data/books/lam.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]

EXPECTED_EZK_ENTRY = {"code": "EZK", "slug": "ezk", "name": "에스겔", "name_en": "Ezekiel", "testament": "OT", "chapters": 48, "total_chapters": 48, "is_partial": False, "verse_slots": 1271, "ko_verses": 1271, "he_verses": 1271, "path": "data/books/ezk.json", "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False}

EXPECTED_NT_ENTRIES = [
    ("MAT", "mat", "마태복음", "Gospel of Matthew", 28, 1071, 1068, 1071),
    ("MRK", "mrk", "마가복음", "Gospel of Mark", 16, 678, 674, 678),
    ("LUK", "luk", "누가복음", "Gospel of Luke", 24, 1151, 1149, 1151),
    ("JHN", "jhn", "요한복음", "Gospel of John", 21, 879, 879, 879),
    ("ACT", "act", "사도행전", "Acts of the Apostles", 28, 1007, 1003, 1007),
    ("ROM", "rom", "로마서", "Epistle to the Romans", 16, 433, 431, 433),
    ("1CO", "1co", "고린도전서", "First Epistle to the Corinthians", 16, 437, 437, 437),
    ("2CO", "2co", "고린도후서", "Second Epistle to the Corinthians", 13, 256, 256, 256),
    ("GAL", "gal", "갈라디아서", "Epistle to the Galatians", 6, 149, 149, 149),
    ("EPH", "eph", "에베소서", "Epistle to the Ephesians", 6, 155, 155, 155),
    ("PHP", "php", "빌립보서", "Epistle to the Philippians", 4, 104, 104, 104),
    ("COL", "col", "골로새서", "Epistle to the Colossians", 4, 95, 95, 95),
    ("1TH", "1th", "데살로니가전서", "First Epistle to the Thessalonians", 5, 89, 89, 89),
    ("2TH", "2th", "데살로니가후서", "Second Epistle to the Thessalonians", 3, 47, 47, 47),
    ("1TI", "1ti", "디모데전서", "First Epistle to Timothy", 6, 113, 113, 113),
    ("2TI", "2ti", "디모데후서", "Second Epistle to Timothy", 4, 83, 83, 83),
    ("TIT", "tit", "디도서", "Epistle to Titus", 3, 46, 46, 46),
    ("PHM", "phm", "빌레몬서", "Epistle to Philemon", 1, 25, 25, 25),
    ("HEB", "heb", "히브리서", "Epistle to the Hebrews", 13, 303, 303, 303),
    ("JAS", "jas", "야고보서", "Epistle of James", 5, 108, 108, 108),
    ("1PE", "1pe", "베드로전서", "First Epistle of Peter", 5, 105, 105, 105),
    ("2PE", "2pe", "베드로후서", "Second Epistle of Peter", 3, 61, 61, 61),
    ("1JN", "1jn", "요한일서", "First Epistle of John", 5, 105, 105, 105),
    ("2JN", "2jn", "요한이서", "Second Epistle of John", 1, 13, 13, 13),
    ("3JN", "3jn", "요한삼서", "Third Epistle of John", 1, 15, 15, 15),
    ("JUD", "jud", "유다서", "Epistle of Jude", 1, 25, 25, 25),
    ("REV", "rev", "요한계시록", "Book of Revelation", 22, 404, 404, 404),
]

checks = []


def check(name: str, cond: bool, detail: str = "") -> bool:
    checks.append((name, bool(cond), detail))
    if not cond:
        print(f"FAIL {name}" + (f" :: {detail}" if detail else ""))
    return bool(cond)


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def append_word(out: list[str], word: str, after_maqqef: bool) -> None:
    if out and not after_maqqef and out[-1] != " " and not out[-1].endswith(" "):
        out.append(" ")
    out.append(word)


def ends_with_sof_pasuq(text: str) -> bool:
    if text.endswith(REVERSED_NUN):
        text = text[:-1]
    return text.endswith(SOF_PASUQ)


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def vmap_find(data: dict, ch_num: int, v_num: int) -> dict:
    for c in data.get("chapters", []):
        if c.get("chapter") == ch_num:
            for x in c.get("verses", []):
                if x.get("v") == v_num:
                    return x
    return {}


def parse_wlc_verse(v_el):
    """Reading text (+ ketiv/qere pairs, ketiv-only, KJV-marked parts).

    Same rules as build_ezk_data.py: qere at the ketiv slot, "/" dropped,
    notes not verse text; a KJV marker after text would start a new part
    (Ezek.xml: none — all KJV notes are verse-initial, WLC 21:1..5 KJV:Ezek.20.45..
    KJV:Ezek.20.49 in batch 1).
    """
    out: list[str] = []
    after_maqqef = False
    pending_ketivs: list[str] = []
    pairs: list[tuple[str, str]] = []
    ketiv_only: list[str] = []
    parts: list[str] = []

    def flush_part() -> None:
        s = "".join(out)
        if s:
            parts.append(s)
        out.clear()

    for el in list(v_el):
        tag = el.tag.split("}")[-1]
        if tag == "w":
            wtxt = (el.text or "") + "".join(
                (chd.text or "") + (chd.tail or "") for chd in list(el)
            )
            wtxt = wtxt.strip().replace("/", "")
            if el.attrib.get("type") == "x-ketiv":
                pending_ketivs.append(wtxt)
                continue
            append_word(out, wtxt, after_maqqef)
            after_maqqef = False
        elif tag == "seg":
            if el.attrib.get("subType") == "x-ketiv":
                continue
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
        elif tag == "note":
            if el.attrib.get("type") == "variant":
                rdg = el.find(f"{WLC_NS}rdg")
                if rdg is not None:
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
    flush_part()
    if pending_ketivs:
        raise SystemExit(f"ketiv without qere ({pending_ketivs}) in {v_el.attrib.get('osisID', '?')}")
    return " ".join(parts), pairs, ketiv_only, parts




def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/ezk.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Ezek.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_puncta: list[tuple[int, int]] = [(41, 20), (46, 22)] if loaded_n >= 46 else []  # the book's two puncta (U+05C4), 41:20 and 46:22
    expected_reversed: list[tuple[int, int]] = []  # none anywhere in Ezekiel
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]
    expected_qere = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    ezk_entries = [b for b in entries if b.get("code") == "EZK" or b.get("slug") == "ezk"]
    check("index has exactly one EZK entry", len(ezk_entries) == 1, str(len(ezk_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged)".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("LAM is the twenty-fifth entry (after JER, before EZK) and unchanged",
          len(entries) > 24 and entries[24] == EXPECTED_OT_ENTRIES[24],
          str(entries[24]) if len(entries) > 24 else None)
    check("EZK is the twenty-sixth entry (after LAM, before NT)",
          len(entries) > 25 and entries[25] == EXPECTED_EZK_ENTRY,
          str(entries[25]) if len(entries) > 25 else None)
    check("the 27 NT entries follow the Old Testament entries in the same order", len(nt_entries) == len(EXPECTED_NT_ENTRIES) and all(
        nt_entries[i].get("code") == exp[0] and nt_entries[i].get("slug") == exp[1]
        for i, exp in enumerate(EXPECTED_NT_ENTRIES)
    ), str([b.get("code") for b in nt_entries]))
    for i, (code, slug, name, name_en, chapters, slots, ko, he) in enumerate(EXPECTED_NT_ENTRIES):
        if i >= len(nt_entries):
            break
        e = nt_entries[i]
        check(f"index {code} entry untouched (chapters {chapters}, verse_slots {slots})",
              e.get("code") == code and e.get("slug") == slug and e.get("name") == name
              and e.get("name_en") == name_en and e.get("testament") == "NT"
              and e.get("chapters") == chapters and e.get("verse_slots") == slots
              and e.get("ko_verses") == ko and e.get("he_verses") == he
              and e.get("path") == f"data/books/{slug}.json"
              and e.get("editions") == {"ko": "krv1961", "he": "delitzsch"}
              and e.get("he_is_translation") is True,
              str(e))
    if ezk_entries:
        entry = ezk_entries[0]
        check("index EZK path", entry.get("path") == "data/books/ezk.json")
        check("index EZK slug", entry.get("slug") == "ezk")
        check("index EZK name", entry.get("name") == "에스겔")
        check("index EZK name_en", entry.get("name_en") == "Ezekiel")
        check("index EZK testament OT", entry.get("testament") == "OT")
        check("index EZK chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index EZK total_chapters == 48", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index EZK is_partial matches loaded chapters", entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index EZK editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index EZK he_is_translation = false", entry.get("he_is_translation") is False)
        check("index EZK verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index EZK ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index EZK he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])
        check("index EZK entry equals expected (complete 48/48 chapters, 1,271 slots, 1,271 he slots, is_partial false)", entry == EXPECTED_EZK_ENTRY, str(entry))

    check("book code EZK", data["book"]["code"] == "EZK")
    check("book slug ezk", data["book"]["slug"] == "ezk")
    check("book name 에스겔", data["book"]["name"] == "에스겔")
    check("book name_en Ezekiel", data["book"].get("name_en") == "Ezekiel")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 48", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a batch boundary {BATCH_BOUNDARIES}", loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a batch boundary (20, 40, 48): is_partial matches loaded chapters (48 = complete, false)",
          loaded_n in (20, 40, 48) and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")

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
        if kind == "NULL" and (path.endswith(".ko") or path.endswith(".he")):
            continue
        bad_leaks.append((path, kind))
    check("no null/undefined/empty string leaks", len(bad_leaks) == 0, str(bad_leaks[:5]))

    # 3-5. per-chapter audit
    print()
    print(f"{'장':>3} | {'KRV':>4} | {'WLC':>5} | {'상태':<8} | 비고")
    print("----+------+-------+----------+-------------------------------------")
    total_ko = 0
    total_he = 0
    total_slots = 0
    omitted_found = []
    missing_hebrew = 0
    niqqud_missing = 0
    sof_pasuq_missing = 0
    ko_mismatch = 0
    he_mismatch = 0
    paseq_verses = 0
    maqqef_verses = 0
    he_ref_found: list[tuple[int, int]] = []
    wlc_used: list[tuple[int, int]] = []
    no_sof_expected_found: list[tuple[int, int]] = []
    reversed_found: list[tuple[int, int]] = []
    puncta_found: list[tuple[int, int]] = []

    krv_src = None
    if args.krv:
        con = sqlite3.connect(f"file:{args.krv}?mode=ro", uri=True)
        krv_src = {}
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='EZK'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    used_wlc_keys = {
        (p[0], p[1])
        for c in range(1, loaded_n + 1)
        for v in slot_verse_numbers(c)
        for p in wlc_parts_for(c, v)
    }
    wlc_src = None
    split_wlc_verses: list[tuple[int, int]] = []
    large_letters: list[tuple[int, int, str]] = []
    small_letters: list[tuple[int, int, str]] = []
    suspended_wlc: list[tuple[int, int]] = []
    ketiv_maqqef_segs: list[tuple[int, int]] = []
    pe_count = 0
    samekh_count = 0
    wlc_notes_total = 0
    wlc_kjv = 0
    wlc_variant = 0
    wlc_editorial = 0
    wlc_exegesis = 0
    kjv_seen: dict[tuple[int, int], str] = {}
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Ezek.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_EZK_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Ezek"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                if len(parts) > 1:
                    split_wlc_verses.append((cn, vn))
                if pairs and (cn, vn) in used_wlc_keys:
                    qere_wlc_verses += 1
                    qere_wlc_pairs += len(pairs)
                if (cn, vn) in used_wlc_keys:
                    for el in v_el.iter():
                        if el.tag.endswith("seg"):
                            st = el.attrib.get("type")
                            if el.attrib.get("subType") == "x-ketiv":
                                ketiv_maqqef_segs.append((cn, vn))
                            if st in ("x-large", "x-small"):
                                (large_letters if st == "x-large" else small_letters).append((cn, vn, el.text or ""))
                            if st == "x-suspended":
                                suspended_wlc.append((cn, vn))
                            if st == "x-pe":
                                pe_count += 1
                            if st == "x-samekh":
                                samekh_count += 1
                    for n in list(v_el):
                        if n.tag.split("}")[-1] == "note":
                            wlc_notes_total += 1
                            ntyp = n.attrib.get("type")
                            ntext = "".join(n.itertext()).strip()
                            if ntyp == "variant":
                                wlc_variant += 1
                            elif ntyp == "exegesis":
                                wlc_exegesis += 1
                                wlc_editorial += 1
                            elif ntext.startswith("KJV:"):
                                wlc_kjv += 1
                                kjv_seen[(cn, vn)] = ntext
                            else:
                                wlc_editorial += 1

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        contiguous = vs == slot_verse_numbers(i)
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
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")
        if i <= BATCH_CHAPTERS and he_count != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} Hebrew slots")

        for x in verses:
            ref = (i, x.get("v"))
            he = x.get("he")
            if not isinstance(he, str) or not HEBREW_LETTER_RE.search(he):
                missing_hebrew += 1
                notes.append(f"no Hebrew letters at {ref}")
            if isinstance(he, str):
                if not NIQQUD_RE.search(he):
                    niqqud_missing += 1
                if not ends_with_sof_pasuq(he):
                    if ref in expected_no_sof:
                        no_sof_expected_found.append(ref)
                    else:
                        sof_pasuq_missing += 1
                        notes.append(f"no sof pasuq at {ref}")
                elif ref in expected_no_sof:
                    notes.append(f"unexpected sof pasuq at {ref} (exception list)")
                if REVERSED_NUN in he:
                    reversed_found.append(ref)
                    if ref not in expected_reversed:
                        notes.append(f"unexpected reversed nun at {ref}")
                if PUNCTUM in he or "\u05C5" in he:
                    puncta_found.append(ref)
                    if ref not in expected_puncta:
                        notes.append(f"unexpected punctum at {ref}")
                if PASEQ in he:
                    paseq_verses += 1
                if MAQQEF in he:
                    maqqef_verses += 1
                stripped = NIQQUD_RE.sub("", he)
                if stripped and not HEBREW_LETTER_RE.search(stripped):
                    notes.append(f"strip check failed at {ref}")
            if "he_omitted" in x:
                notes.append(f"unexpected he_omitted at {ref}")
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
            # versification: KRV slot (i, v) maps to WLC part(s); 20:45..49 = WLC 21:1..5
            parts = wlc_parts_for(i, x.get("v"))
            whole_refs = [(p[0], p[1]) for p in parts]
            wlc_used.extend(whole_refs)
            expected_ref_str = None if is_plain_1to1(i, x.get("v"), parts) else wlc_ref_label(parts)
            he_ref = x.get("he_ref")
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
                if "+" in expected_ref_str and "이어 실었습니다" not in (note or ""):
                    notes.append(f"merged he_note missing at {ref}")
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                expected_he = " ".join(wlc_src.get(p, "") for p in whole_refs)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(parts)})")
            # ketiv/qere fields (a verse may carry several pairs)
            expected_q = expected_qere.get(ref)
            expected_ko = EXPECTED_KETIV_ONLY.get(ref)
            if expected_q is not None:
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                if isinstance(he, str):
                    for k_i, q_i in expected_q:
                        if q_i not in he or k_i in he.replace(q_i, ""):
                            notes.append(f"he does not carry qere reading at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif expected_ko is not None:
                if x.get("ketiv") != expected_ko or "qere" in x:
                    notes.append(f"ketiv-only fields mismatch at {ref}")
                if expected_ko not in (he or ""):
                    notes.append(f"he does not carry ketiv at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at ketiv-only {ref}")
            elif ref in EXPECTED_QERE_ONLY:
                q_word = EXPECTED_QERE_ONLY[ref]
                if "ketiv" in x or "qere" in x or "he_note" in x:
                    notes.append(f"unexpected ketiv/qere/he_note fields at qere-only {ref}")
                if q_word not in (he or ""):
                    notes.append(f"he does not carry qere-only reading at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            elif "he_note" in x and expected_ref_str is None:
                notes.append(f"unexpected he_note at {ref}")

        status = "OK" if not notes else "CHECK"
        print(f"{i:>3} | {ko_count:>4} | {he_count:>5} | {status:<8} | {'; '.join(notes) if notes else '-'}")
        total_ko += ko_count
        total_he += he_count
        total_slots += len(verses)

    print("----+------+-------+----------+-------------------------------------")
    print(f"합계 | {total_ko:>4} | {total_he:>5} |          | {total_slots} verse slots, 개역한글 미수록 {len(omitted_found)}절")
    print()

    expected_slots = sum(EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n])
    expected_wlc_total = sum(EXPECTED_CHAPTER_VERSE_COUNTS[:loaded_n])
    extra_used = expected_wlc_extra_used(loaded_n)
    expected_wlc_used_total = expected_wlc_total + len(extra_used)
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    merged_refs = sorted(ref for ref, lab in EXPECTED_HE_REF.items() if ref[0] <= loaded_n and "+" in lab)
    check(f"total verse slots matches pinned 개역한글 slot counts ({expected_slots} at 1..{loaded_n})", total_slots == expected_slots,
          f"{total_slots} vs {expected_slots}")
    check(f"total KRV rows matches pinned KRV chapter counts ({expected_krv_total} at 1..{loaded_n})", total_ko == expected_krv_total,
          f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    check(f"verse-number difference verses (he_ref + he_note) match expected ({len(expected_refs)} slots: 20:45..49 · 21:1..32 · 24:4 · 25:2 — as loaded)",
          sorted(he_ref_found) == expected_refs and len(expected_refs) == (5 if loaded_n == 20 else 39),
          f"{sorted(he_ref_found)} vs {expected_refs}")
    if loaded_n == 20:
        check("verse-number differences only at 20:45..20:49; all other loaded verses are 1:1 with WLC (no he_ref)",
              sorted(he_ref_found) == [(20, 45), (20, 46), (20, 47), (20, 48), (20, 49)],
              str(sorted(he_ref_found)))
    else:
        check("verse-number differences only at 20:45..49 · 21:1..32 · 24:4 · 25:2; all other loaded verses are 1:1 with WLC (no he_ref)",
              sorted(he_ref_found) == [(20, 45), (20, 46), (20, 47), (20, 48), (20, 49)]
              + [(21, n) for n in range(1, 33)] + [(24, 4), (25, 2)]
              and not any("he_ref" in x for ch in data["chapters"] if ch.get("chapter") not in (20, 21, 24, 25) for x in ch["verses"]),
              str(sorted(he_ref_found)))
    check("chapter 20 slots are 1..49 with he_ref ['21:1'..'21:5'] at 20:45..20:49 and none at 20:1..20:44",
          [x["v"] for x in data["chapters"][19]["verses"]] == list(range(1, 50))
          and [x.get("he_ref") for x in data["chapters"][19]["verses"]]
          == [None] * 44 + [f"21:{n}" for n in range(1, 6)],
          str([x.get("he_ref") for x in data["chapters"][19]["verses"]][40:]))
    check(f"WLC verses used cover {expected_wlc_used_total} WLC verses over {expected_slots} slots (1..{loaded_n}: WLC {expected_wlc_total} + extra {len(extra_used)}; merged slots {len(merged_refs)} take 2 WLC verses each)",
          total_he == total_slots and expected_wlc_used_total == total_slots + len(merged_refs),
          f"{total_he} vs {total_slots} (WLC {expected_wlc_total} + extra {len(extra_used)} + merged {len(merged_refs)})")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check("omitted verses match expected subset for loaded chapters (Ezekiel 1..40: none)", omitted_found == expected_omitted,
          f"{omitted_found} vs {expected_omitted}")
    check(f"no he_omitted anywhere in Ezekiel 1..{loaded_n}", not any("he_omitted" in x for ch in data["chapters"] for x in ch["verses"]))
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check(f"every verse has Hebrew letters ({total_slots}, no he_omitted)", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check(f"every slot ends with sof pasuq except the source exception list ({total_slots - len(expected_no_sof)}/{total_slots} in 1..{loaded_n})", sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq slots match source exception (33:20 only — the whole book's only WLC verse without sof pasuq; none at 1..20)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    check(f"no reversed nun (U+05C6) anywhere in Ezekiel 1..{loaded_n}", reversed_found == [],
          str(reversed_found))
    check(f"puncta extraordinaria match expected (41:20 and 46:22 only once loaded; loaded 1..{loaded_n})",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS[loaded_n]}", paseq_marks == EXPECTED_PASEQ_MARKS[loaded_n], str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS[loaded_n]}", maqqef_marks == EXPECTED_MAQQEF_MARKS[loaded_n], str(maqqef_marks))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] and small_letters == [] if wlc_src is not None
          else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters) + " / " + str(small_letters))
    if wlc_src is not None:
        check("WLC x-suspended <seg> (suspended letter inside a word): none in Ezekiel",
              suspended_wlc == [], str(suspended_wlc))
        check("WLC x-ketiv layout <seg>: none in Ezek.xml (no ketiv maqqef/byword seg)",
              ketiv_maqqef_segs == [], str(ketiv_maqqef_segs))
        check(f"WLC x-pe {EXPECTED_PE_SAMEKH[loaded_n][0]} and x-samekh {EXPECTED_PE_SAMEKH[loaded_n][1]} over the used WLC verses (1..{loaded_n}) paragraph markers skipped (not verse text)",
              (pe_count, samekh_count) == EXPECTED_PE_SAMEKH[loaded_n], f"{pe_count} / {samekh_count}")
        check("WLC reading text has no x-pe/x-samekh letters mixed in (no lone ס/פ word)",
              not any(tok in ("ס", "פ") for t in wlc_src.values() for tok in t.split(" ")))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite EZK rows == 1271 (whole book; 1,060 in 1..40)", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
        check(f"sqlite has all {expected_krv_total} EZK 1..{loaded_n} rows (slot numbers; ch24 skips 5, ch25 skips 3)",
              len([k for k in krv_src if k[0] <= loaded_n]) == expected_krv_total,
              str(len([k for k in krv_src if k[0] <= loaded_n])))
    if wlc_src is not None:
        check("WLC text verbatim vs Ezek.xml (reading text, qere at the ketiv slot, 20:45..49 = WLC 21:1..5, 21:1..32 = WLC 21:6..37, 24:4 · 25:2 merged)", he_mismatch == 0, str(he_mismatch))
        check("Ezek.xml WLC verses == 1273 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (p[0], p[1])
            for c in range(1, loaded_n + 1)
            for v in slot_verse_numbers(c)
            for p in wlc_parts_for(c, v)
        ]
        check(f"every WLC verse is used once over {expected_slots} slots ({expected_wlc_total} in 1..{loaded_n} + extra {len(extra_used)} = {expected_wlc_used_total}; merged slots {len(merged_refs)})",
              wlc_used == exp_used and len(set(wlc_used)) == expected_wlc_used_total,
              f"used {len(wlc_used)} expected {len(exp_used)}")
        check(f"mapped WLC refs cover WLC Ezekiel 1..{loaded_n} + extra source exactly",
              set(wlc_used) == ({k for k in wlc_src if k[0] <= loaded_n} | extra_used),
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n]) + len(extra_used)}")
        check("no WLC verse has a mid-verse KJV marker split (all KJV notes are verse-initial: WLC 21:1..5 and 21:6..37)",
              split_wlc_verses == [], str(split_wlc_verses))
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Ezekiel 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses (+ extra {len(extra_used)} = {expected_wlc_used_total} used)",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check(f"source WLC chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source KRV chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            nosof_src = sorted(k for k, t in wlc_src.items() if k[0] <= loaded_n and not ends_with_sof_pasuq(t))
            check(f"source WLC verses 1..{loaded_n} end with sof pasuq except the expected exception (found {nosof_src})",
                  nosof_src == ([(33, 20)] if loaded_n >= 33 else []),
                  str(nosof_src))
            nosof_used = sorted(k for k in used_wlc_keys if not ends_with_sof_pasuq(wlc_src[k]))
            check(f"used WLC verses end with sof pasuq except {nosof_used} (expected 33:20 only at 1..40; none at 1..20)",
                  nosof_used == ([(33, 20)] if loaded_n >= 33 else []),
                  str(nosof_used))
            check("whole Ezek.xml: 1,273 WLC verses, 1,272 end with sof pasuq (only 33:20 has none in the source — batch 2)",
                  len(wlc_src) == EXPECTED_WLC_VERSES
                  and sum(1 for t in wlc_src.values() if ends_with_sof_pasuq(t)) == 1272
                  and not ends_with_sof_pasuq(wlc_src[(33, 20)]),
                  f"{sum(1 for t in wlc_src.values() if ends_with_sof_pasuq(t))} / {len(wlc_src)}")
            ns = EXPECTED_NOTE_STATS[loaded_n]
            check(f"WLC notes over the used verses (1..{loaded_n}): {ns[0]} total = {ns[1]} KJV markers + {ns[2]} variant + {ns[3]} editorial ({ns[4]} exegesis)",
                  (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial, wlc_exegesis) == ns,
                  f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial} (exegesis {wlc_exegesis})")
            exp_kjv = {k: v for k, v in EXPECTED_KJV_NOTES.items() if k in used_wlc_keys}
            check(f"WLC KJV note map ({len(exp_kjv)} notes at 1..{loaded_n}: WLC 21:1..5 KJV:Ezek.20.45..20.49 · WLC 21:6..37 KJV:Ezek.21.1..21.32 — 5 at 1..20)",
                  kjv_seen == exp_kjv,
                  str(sorted(kjv_seen.items())[:6]))
            check(f"WLC ketiv/qere over the used verses (1..{loaded_n}): {EXPECTED_QERE_COUNTS[loaded_n][0]} verses / {EXPECTED_QERE_COUNTS[loaded_n][1]} pairs",
                  (qere_wlc_verses, qere_wlc_pairs) == EXPECTED_QERE_COUNTS[loaded_n],
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")

    # forbidden strings anywhere in raw JSON text
    raw = json.dumps(data, ensure_ascii=False) + json.dumps(index, ensure_ascii=False)
    hits = [s for s in FORBIDDEN_STRINGS if s in raw]
    check("zero prohibited edition strings in data", len(hits) == 0, str(hits))
    raw_ezk = json.dumps(data, ensure_ascii=False)
    check("ezk.json has no Delitzsch and no 번역본 badge", "Delitzsch" not in raw_ezk and '"badge":"번역본"' not in raw_ezk)

    # edition metadata
    check("ko edition attribution", data["editions"]["ko"]["attribution"] == "대한성서공회 / 개역한글판(1961)")
    check("ko edition id krv1961", data["editions"]["ko"]["id"] == "krv1961")
    he_ed = data["editions"]["he"]
    check("he edition id wlc", he_ed.get("id") == "wlc")
    check("he edition is NOT a translation (is_translation false)", he_ed.get("is_translation") is False)
    check("he edition badge is 원문 (not 번역본)", he_ed.get("badge") == "원문")
    check("he edition WLC name", "Westminster Leningrad Codex" in he_ed.get("name", ""))
    check("he edition source commit pinned", he_ed.get("source_commit") == EXPECTED_WLC_COMMIT)
    check("he edition source sha256 pinned", he_ed.get("source_sha256") == EXPECTED_WLC_EZK_SHA256)
    check("he edition niqqud + cantillation flags",
          he_ed.get("niqqud") is True and he_ed.get("cantillation") is True)
    check("same KRV edition source as Matthew (krv sha)",
          data["editions"]["ko"]["source_sha256"] == "fd40780326e24efe9e16efb775db39ddf6f5d0980a97344de618533d5a6663c1")
    check("ezk.json mention of WLC public-domain original",
          "Public Domain" in he_ed.get("rights", "") and "WLC" in he_ed.get("rights", ""))

    # spot checks
    print("\n[스팟 체크]")
    vmap = {}
    for ch in data["chapters"]:
        for x in ch["verses"]:
            vmap[(ch["chapter"], x["v"])] = x
    spot = [
        (1, 1), (1, 8), (1, 27), (3, 15), (3, 27), (4, 6), (6, 13), (7, 5),
        (9, 2), (9, 5), (9, 11), (13, 18), (14, 14), (16, 13), (16, 43),
        (16, 53), (16, 59), (18, 28), (19, 13), (20, 1), (20, 29), (20, 44),
        (20, 45), (20, 47), (20, 49),
    ]
    if loaded_n >= 40:
        spot += [
            (21, 1), (21, 23), (21, 30), (24, 4), (25, 2), (33, 20), (40, 37),
        ]
    for ref in spot:
        x = vmap.get(ref)
        check(f"spot exists {ref[0]}:{ref[1]}", x is not None)
        if x:
            print(f"  {ref[0]}:{ref[1]} KO: {x['ko']}")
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
    quote_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and ("「" in x["ko"] or "」" in x["ko"])
    )
    period_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and "." in x["ko"]
    )
    sela_found = sorted(
        ref for ref, x in vmap.items()
        if isinstance(x.get("ko"), str) and "셀라" in x["ko"]
    )
    expected_brackets = [(c, v) for (c, v) in EXPECTED_BRACKET_VERSES if c <= loaded_n]
    expected_parens = [(c, v) for (c, v) in EXPECTED_PAREN_VERSES if c <= loaded_n]
    expected_commas = [(c, v) for (c, v) in EXPECTED_COMMA_VERSES if c <= loaded_n]
    expected_ellipses = [(c, v) for (c, v) in EXPECTED_ELLIPSIS_VERSES if c <= loaded_n]
    expected_quotes = [(c, v) for (c, v) in EXPECTED_QUOTE_VERSES if c <= loaded_n]
    expected_sela = [(c, v) for (c, v) in EXPECTED_SELA_VERSES if c <= loaded_n]
    check("bracketed verses in loaded Ezekiel chapters (1961): none, matches expected", bracket_found == expected_brackets,
          f"{bracket_found} vs {expected_brackets}")
    check("parenthesis verses in loaded Ezekiel chapters (1961): 20:29 · 41:16 · 43:13 · 45:14 (as loaded), matches expected", paren_found == expected_parens,
          f"{paren_found} vs {expected_parens}")
    check("parenthesis count per verse: every paren verse has one pair (total pairs = paren verses)",
          all(vmap.get(r, {}).get("ko", "").count("(") == 1 and vmap.get(r, {}).get("ko", "").count(")") == 1 for r in expected_parens)
          and sum(x.get("ko", "").count("(") for x in vmap.values()) == len(expected_parens)
          and sum(x.get("ko", "").count(")") for x in vmap.values()) == len(expected_parens),
          str([r for r, x in vmap.items() if "(" in x.get("ko", "")]))
    exp_comma_per = {r: n for r, n in EXPECTED_COMMA_PER_VERSE.items() if r[0] <= loaded_n}
    check(f"comma verses match expected ({len(exp_comma_per)} verses in 1..{loaded_n})",
          comma_found == sorted(exp_comma_per), f"{comma_found} vs {sorted(exp_comma_per)}")
    exp_comma_marks = sum(exp_comma_per.values())
    check(f"comma count total == {exp_comma_marks} (6:13 has five · 14:14 three · 7:6·7:11·14:20·25:2·35:8·43:7 two · the rest one)",
          sum(x.get("ko", "").count(",") for x in vmap.values()) == exp_comma_marks,
          str(sum(x.get("ko", "").count(",") for x in vmap.values())))
    check(f"comma counts per verse match ({len(exp_comma_per)} verses)",
          {r: x.get("ko", "").count(",") for r, x in vmap.items() if "," in x.get("ko", "")} == exp_comma_per
          and sum(1 for x in vmap.values() if x.get("ko", "").count(",") > 1) == sum(1 for n in exp_comma_per.values() if n > 1),
          str({r: x.get("ko", "").count(",") for r, x in vmap.items() if "," in x.get("ko", "")}))
    check("ellipsis verses in loaded Ezekiel chapters (1961): none, matches expected", ellipsis_found == expected_ellipses,
          f"{ellipsis_found} vs {expected_ellipses}")
    check("quote (낫표 「」) verses in loaded Ezekiel chapters (1961): none, matches expected", quote_found == expected_quotes,
          f"{quote_found} vs {expected_quotes}")
    check("period verses in loaded Ezekiel chapters (1961): none, matches expected", period_found == EXPECTED_PERIOD_VERSES,
          str(period_found))
    check(f"셀라 appears nowhere in Ezekiel 1..{loaded_n}", sela_found == expected_sela,
          f"{sela_found} vs {expected_sela}")

    check("1:1 Korean text (제 삼십년 사월 오일에 내가 그발강 가 사로잡힌 자 중에 있더니 … 하나님의 이상을 내게 보이시니)",
          vmap.get((1, 1), {}).get("ko") == '제 삼십년 사월 오일에 내가 그발강 가 사로잡힌 자 중에 있더니 하늘이 열리며 하나님의 이상을 내게 보이시니',
          str(vmap.get((1, 1), {}).get("ko")))
    check("1:1 WLC Hebrew text (וַיְהִ֣י ׀ בִּשְׁלֹשִׁ֣ים שָׁנָ֗ה … וָאֶרְאֶ֖ה מַרְא֥וֹת אֱלֹהִֽים׃ — paseq kept)",
          vmap.get((1, 1), {}).get("he") == 'וַיְהִ֣י ׀ בִּשְׁלֹשִׁ֣ים שָׁנָ֗ה בָּֽרְבִיעִי֙ בַּחֲמִשָּׁ֣ה לַחֹ֔דֶשׁ וַאֲנִ֥י בְתֽוֹךְ־הַגּוֹלָ֖ה עַל־נְהַר־כְּבָ֑ר נִפְתְּחוּ֙ הַשָּׁמַ֔יִם וָאֶרְאֶ֖ה מַרְא֥וֹת אֱלֹהִֽים׃'
          and PASEQ in vmap.get((1, 1), {}).get("he", ""),
          str(vmap.get((1, 1), {}).get("he")))
    check("chapter 1 has 28 verses, aligned 1:1 (no he_ref), no omission",
          data["chapters"][0]["verse_count"] == 28 and data["chapters"][0]["ko_count"] == 28
          and data["chapters"][0]["he_count"] == 28
          and data["chapters"][0]["omitted_ko_verses"] == [],
          str({k: data["chapters"][0][k] for k in ("verse_count", "ko_count", "he_count", "omitted_ko_verses")}))
    x18 = vmap.get((1, 8), {})
    check("1:8 ketiv/qere וידו → וִידֵ֣י (he carries qere, ketiv/qere/he_note fields, no he_ref)",
          x18.get("ketiv") == "וידו" and x18.get("qere") == "וִידֵ֣י"
          and "וִידֵ֣י" in x18.get("he", "") and "וידו" not in x18.get("he", "").replace("וִידֵ֣י", "")
          and "케티브" in x18.get("he_note", "") and "he_ref" not in x18
          and x18.get("he", "").startswith("וִידֵ֣י אָדָ֗ם"),
          str(x18)[:300])
    x95 = vmap.get((9, 5), {})
    check("9:5 ketiv/qere two pairs (על→אַל · עיניכם→עֵינְכֶ֖ם), he carries both qere readings (אַל־תָּחֹ֥ס עֵינְכֶ֖ם)",
          x95.get("ketiv") == "על עיניכם" and x95.get("qere") == "אַל עֵינְכֶ֖ם"
          and "אַל־תָּחֹ֥ס עֵינְכֶ֖ם" in x95.get("he", "")
          and "עיניכם" not in x95.get("he", "") and "케티브" in x95.get("he_note", ""),
          str(x95)[:300])
    x1613 = vmap.get((16, 13), {})
    check("16:13 ketiv/qere two pairs (ששי→שֵׁ֤שׁ · אכלתי→אָכָ֑לְתְּ) and one comma kept (금, 은으로 장식하고)",
          x1613.get("ketiv") == "ששי אכלתי" and x1613.get("qere") == "שֵׁ֤שׁ אָכָ֑לְתְּ"
          and "שֵׁ֤שׁ" in x1613.get("he", "") and "אָכָ֑לְתְּ" in x1613.get("he", "")
          and "ששי" not in x1613.get("he", "") and "אכלתי" not in x1613.get("he", "")
          and x1613.get("ko", "").count(",") == 1 and "금, 은으로 장식하고" in x1613.get("ko", ""),
          str(x1613)[:300])
    x1643 = vmap.get((16, 43), {})
    check("16:43 ketiv/qere two pairs (זכרתי→זָכַרְתְּ֙ · עשיתי→עָשִׂית֙), he carries both qere readings",
          x1643.get("ketiv") == "זכרתי עשיתי" and x1643.get("qere") == 'זָכַרְתְּ֙ עָשִׂית֙'
          and 'זָכַרְתְּ֙' in x1643.get("he", "") and 'עָשִׂית֙' in x1643.get("he", "")
          and "זכרתי" not in x1643.get("he", "") and "עשיתי" not in x1643.get("he", ""),
          str(x1643)[:300])
    x1653 = vmap.get((16, 53), {})
    check("16:53 ketiv/qere three pairs (שבית→שְׁב֤וּת · שבית→שְׁב֥וּת · ושבית→וּשְׁב֥וּת), he carries all three qere readings",
          x1653.get("ketiv") == "שבית שבית ושבית" and x1653.get("qere") == "שְׁב֤וּת שְׁב֥וּת וּשְׁב֥וּת"
          and x1653.get("he", "").count("שְׁב֤וּת") == 1 and x1653.get("he", "").count("שְׁב֥וּת") == 2
          and "שבית" not in x1653.get("he", "") and "ושבית" not in x1653.get("he", ""),
          str(x1653)[:300])
    for ref, ket, qer in [((3, 15), "ואשר", "וָֽאֵשֵׁ֔ב"), ((4, 6), "הימיני", "הַיְמָנִי֙"),
                          ((8, 6), "מהם", "מָ֣ה הֵ֣ם"), ((14, 14), "דנאל", "דָּנִיֵּ֣אל"),
                          ((16, 59), "ועשית", 'וְעָשִׂ֥יתִי'), ((18, 28), "וישוב", "וַיָּ֔שָׁב")]:
        xq = vmap.get(ref, {})
        check(f"{ref[0]}:{ref[1]} ketiv/qere: ketiv {ket} → qere {qer}, he carries qere",
              xq.get("ketiv") == ket and xq.get("qere") == qer and qer in xq.get("he", "")
              and "케티브" in xq.get("he_note", ""), str(xq)[:240])
    check("3:27 · 9:2 · 13:18 carry two paseq marks each (paseq 41 marks over 38 slots)",
          vmap.get((3, 27), {}).get("he", "").count(PASEQ) == 2
          and vmap.get((9, 2), {}).get("he", "").count(PASEQ) == 2
          and vmap.get((13, 18), {}).get("he", "").count(PASEQ) == 2,
          str([vmap.get(r, {}).get("he", "").count(PASEQ) for r in [(3, 27), (9, 2), (13, 18)]]))
    check("6:13 keeps all five commas (그 우상 사이에, 제단 사방에, 각 높은 고개에, 모든 산꼭대기에, 모든 푸른나무 아래에)",
          vmap.get((6, 13), {}).get("ko", "").count(",") == 5
          and "그 우상 사이에, 제단 사방에, 각 높은 고개에, 모든 산꼭대기에, 모든 푸른나무 아래에" in vmap.get((6, 13), {}).get("ko", ""),
          str(vmap.get((6, 13), {}).get("ko")))
    check("20:29 keeps its parenthesis (그것을 오늘날까지 바마라 일컫느니라)",
          vmap.get((20, 29), {}).get("ko") == '이에 내가 그들에게 이르기를 너희가 다니는 산당이 무엇이냐 하였노라 (그것을 오늘날까지 바마라 일컫느니라)'
          and vmap.get((20, 29), {}).get("ko", "").count("(") == 1,
          str(vmap.get((20, 29), {}).get("ko")))
    x2044 = vmap.get((20, 44), {})
    check("20:44 is the last 1:1 verse of batch 1 (no he_ref, 이스라엘 족속아 … 하셨다 하라)",
          "he_ref" not in x2044 and x2044.get("he", "").endswith(SOF_PASUQ)
          and x2044.get("ko", "").startswith("이스라엘 족속아"),
          str(x2044)[:240])
    x2045 = vmap.get((20, 45), {})
    check("20:45 = WLC 21:1 (he_ref '21:1', KJV:Ezek.20.45) — he is WLC 21:1 וַיְהִ֥י דְבַר־יְהוָ֖ה אֵלַ֥י לֵאמֹֽר׃",
          x2045.get("he_ref") == "21:1"
          and x2045.get("he") == 'וַיְהִ֥י דְבַר־יְהוָ֖ה אֵלַ֥י לֵאמֹֽר׃'
          and "절 번호 차이: 개역한글 20:45 = 히브리어 WLC 21:1" in x2045.get("he_note", "")
          and x2045.get("ko") == "여호와의 말씀이 또 내게 임하여 가라사대",
          str(x2045)[:300])
    x2047 = vmap.get((20, 47), {})
    check("20:47 = WLC 21:3 (he_ref '21:3') carries the WLC 21:3 paseq (slot 20:47 is a paseq slot)",
          x2047.get("he_ref") == "21:3" and PASEQ in x2047.get("he", "")
          and "절 번호 차이: 개역한글 20:47 = 히브리어 WLC 21:3" in x2047.get("he_note", ""),
          str(x2047)[:240])
    x2049 = vmap.get((20, 49), {})
    check("20:49 = WLC 21:5 (he_ref '21:5', KJV:Ezek.20.49) closes batch 1 — 내가 가로되 오호라 주 여호와여 …",
          x2049.get("he_ref") == "21:5"
          and x2049.get("he") == 'וָאֹמַ֕ר אֲהָ֖הּ אֲדֹנָ֣י יְהוִ֑ה הֵ֚מָּה אֹמְרִ֣ים לִ֔י הֲלֹ֛א מְמַשֵּׁ֥ל מְשָׁלִ֖ים הֽוּא׃'
          and x2049.get("he", "").endswith(SOF_PASUQ)
          and "절 번호 차이: 개역한글 20:49 = 히브리어 WLC 21:5" in x2049.get("he_note", "")
          and x2049.get("ko") == "내가 가로되 오호라 주 여호와여 그들이 나를 가리켜 말하기를 그는 비유로 말하는 자가 아니냐 하나이다 하니라",
          str(x2049)[:300])
    check(f"loaded state: {loaded_n}/48 chapters, is_partial {'false (complete)' if loaded_n == 48 else 'true'}, total_chapters 48 in data and index",
          loaded_n in (20, 40, 48) and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS)
          and data["book"]["chapters"] == loaded_n and data["book"]["total_chapters"] == 48
          and bool(ezk_entries) and ezk_entries[0].get("is_partial") is (loaded_n < TOTAL_CHAPTERS)
          and ezk_entries[0].get("chapters") == loaded_n and ezk_entries[0].get("total_chapters") == 48,
          f"{loaded_n} / {data['book']}")
    exp_counts = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[:loaded_n]
    check(f"chapters 1..{loaded_n}: slot counts = {exp_counts} (total {expected_slots}; KRV {expected_krv_total})",
          [c["verse_count"] for c in data["chapters"]] == exp_counts
          and [c["ko_count"] for c in data["chapters"]] == exp_counts
          and sum(c["verse_count"] for c in data["chapters"]) == expected_slots
          and sum(c["ko_count"] for c in data["chapters"]) == expected_krv_total,
          f"{[c['verse_count'] for c in data['chapters']]} / total {total_slots}, ko {total_ko}")
    check(f"chapters 1..{loaded_n}: he_count equals the same slot counts ({total_slots} he slots over {expected_wlc_used_total} WLC verses)",
          [c["he_count"] for c in data["chapters"]] == exp_counts
          and sum(c["he_count"] for c in data["chapters"]) == expected_slots,
          f"{[c['he_count'] for c in data['chapters']]} / total {total_he}")
    all_he = [x["he"] for c in data["chapters"] for x in c["verses"]]
    check(f"chapters 1..{loaded_n}: {total_slots - len(expected_no_sof)}/{total_slots} Hebrew slots end with sof pasuq (exception {expected_no_sof}) · paseq {exp_paseq} slots ({EXPECTED_PASEQ_MARKS[loaded_n]} marks) · maqqef {exp_maqqef} slots ({EXPECTED_MAQQEF_MARKS[loaded_n]} marks)",
          sum(1 for h in all_he if ends_with_sof_pasuq(h)) == total_slots - len(expected_no_sof)
          and sum(1 for h in all_he if PASEQ in h) == exp_paseq
          and sum(h.count(PASEQ) for h in all_he) == EXPECTED_PASEQ_MARKS[loaded_n]
          and sum(1 for h in all_he if MAQQEF in h) == exp_maqqef
          and sum(h.count(MAQQEF) for h in all_he) == EXPECTED_MAQQEF_MARKS[loaded_n],
          f"sof {sum(1 for h in all_he if ends_with_sof_pasuq(h))} · paseq {sum(1 for h in all_he if PASEQ in h)} · maqqef {sum(1 for h in all_he if MAQQEF in h)}")
    check(f"paseq by chapter 1..{loaded_n} matches expected · maqqef by chapter matches expected",
          [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]] == EXPECTED_PASEQ_BY_CHAPTER[:loaded_n]
          and [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]] == EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n],
          f"{[sum(1 for x in c['verses'] if PASEQ in x['he']) for c in data['chapters']]} / {[sum(1 for x in c['verses'] if MAQQEF in x['he']) for c in data['chapters']]}")
    exp_paseq_slots = [r for r in EXPECTED_PASEQ_SLOTS if r[0] <= loaded_n]
    check(f"paseq slots are {len(exp_paseq_slots)} (1..{loaded_n})",
          sorted(ref for ref, x in vmap.items() if PASEQ in x["he"]) == exp_paseq_slots,
          str(sorted(ref for ref, x in vmap.items() if PASEQ in x["he"])))
    check(f"totals: {expected_slots} slots · {expected_krv_total} KRV · {total_he} he slots (WLC {expected_wlc_total} + extra {len(extra_used)} = {expected_wlc_used_total} WLC verses) · ko_omitted 0 · he_omitted 0",
          total_slots == expected_slots and total_ko == expected_krv_total and total_he == expected_slots
          and omitted_found == [] and sof_pasuq_missing == 0
          and expected_wlc_used_total == total_slots + len(merged_refs),
          f"{total_slots} / {total_ko} / {total_he}")
    exp_qere_loaded = {k: v for k, v in EXPECTED_QERE.items() if k[0] <= loaded_n}
    exp_qere_pairs = sum(len(v) for v in exp_qere_loaded.values())
    check(f"ketiv/qere verses in Ezekiel 1..{loaded_n} = {len(exp_qere_loaded)} verses / {exp_qere_pairs} pairs (expected {EXPECTED_QERE_COUNTS[loaded_n]})",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)
          == sorted(exp_qere_loaded)
          and exp_qere_pairs == EXPECTED_QERE_COUNTS[loaded_n][1],
          str(sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" in x)))
    check(f"loaded state: {loaded_n}/48 chapters".format(loaded_n),
          loaded_n in (20, 40, 48) and data["book"]["chapters"] == loaded_n,
          f"{loaded_n}")
    if loaded_n == 48:
        check("complete state: no partial book in the index (no entry is_partial true; all 26 OT entries is_partial false; EZK 48/48)",
              not any(b.get("is_partial") is True for b in entries)
              and all(b.get("is_partial") is False for b in entries if b.get("testament") == "OT")
              and data["book"]["is_partial"] is False and data["book"]["chapters"] == 48,
              str([b["code"] for b in entries if b.get("is_partial") is True]))
    check(f"qere-only verses in Ezekiel 1..{loaded_n}: none", EXPECTED_QERE_ONLY == {}
          and not any("ketiv" not in x and "qere" in x for x in vmap.values()),
          str([r for r, x in vmap.items() if "ketiv" not in x and "qere" in x]))
    exp_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= loaded_n}
    check(f"ketiv-only verses in Ezekiel 1..{loaded_n}: {sorted(exp_ketiv_only)} (48:16 — ketiv חמש stays in he unpointed, ketiv + he_note only, no qere)",
          sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x) == sorted(exp_ketiv_only)
          and all(vmap[r].get("ketiv") == v and v in vmap[r].get("he", "") and "qere" not in vmap[r]
                  and "케티브" in vmap[r].get("he_note", "") for r, v in exp_ketiv_only.items()),
          str([r for r, x in vmap.items() if "ketiv" in x and "qere" not in x]))
    exp_note_refs = sorted(set(list(exp_qere_loaded.keys()) + [r for r in EXPECTED_HE_REF if r[0] <= loaded_n]
                               + [r for r in EXPECTED_KETIV_ONLY if r[0] <= loaded_n]))
    check(f"he_note present at the {len(exp_qere_loaded)} ketiv/qere verses + the {len(expected_refs)} he_ref verses (21:23 carries both) + the {len(exp_ketiv_only)} ketiv-only verse (48:16) = {len(exp_note_refs)} slots, none elsewhere",
          sorted(ref for ref, x in vmap.items() if "he_note" in x) == exp_note_refs,
          str(sorted(set(ref for ref, x in vmap.items() if "he_note" in x) ^ set(exp_note_refs))[:5]))
    check(f"he_ref present only at the {len(expected_refs)} expected slots (20:45..49 · 21:1..32 · 24:4 · 25:2 as loaded)",
          sorted(ref for ref, x in vmap.items() if "he_ref" in x) == expected_refs,
          str(sorted(ref for ref, x in vmap.items() if "he_ref" in x)))
    if loaded_n >= 40:
        x211 = vmap.get((21, 1), {})
        check("21:1 = WLC 21:6 (he_ref '21:6', KJV:Ezek.21.1) — he is WLC 21:6 וַיְהִ֥י דְבַר־יְהוָ֖ה אֵלַ֥י לֵאמֹֽר׃",
              x211.get("he_ref") == "21:6"
              and x211.get("he") == 'וַיְהִ֥י דְבַר־יְהוָ֖ה אֵלַ֥י לֵאמֹֽר׃'
              and "절 번호 차이: 개역한글 21:1 = 히브리어 WLC 21:6" in x211.get("he_note", "")
              and x211.get("ko") == "여호와의 말씀이 또 내게 임하여 가라사대",
              str(x211)[:300])
        x2123 = vmap.get((21, 23), {})
        check("21:23 = WLC 21:28 (he_ref '21:28') ketiv/qere כקסום → כִּקְסָם; he carries qere, both ref and qere notes",
              x2123.get("he_ref") == "21:28"
              and x2123.get("ketiv") == "כקסום" and x2123.get("qere") == "כִּקְסָם"
              and "כִּקְסָם" in x2123.get("he", "") and "כקסום" not in x2123.get("he", "")
              and "케티브" in x2123.get("he_note", "") and "WLC 21:28" in x2123.get("he_note", ""),
              str(x2123)[:300])
        x2130 = vmap.get((21, 30), {})
        check("21:30 = WLC 21:35 (he_ref '21:35') keeps its comma (지음을 받은 곳에서, 너의 생장한 땅에서)",
              x2130.get("he_ref") == "21:35" and x2130.get("ko", "").count(",") == 1
              and "지음을 받은 곳에서, 너의 생장한 땅에서" in x2130.get("ko", ""),
              str(x2130)[:260])
        x244 = vmap.get((24, 4), {})
        check("24:4 = WLC 24:4+24:5 (merged, he_ref '24:4+24:5', two sof pasuq, 이어 실었습니다 note) and 24:5 is not a slot",
              x244.get("he_ref") == "24:4+24:5"
              and x244.get("he", "").count(SOF_PASUQ) == 2
              and "이어 실었습니다" in x244.get("he_note", "")
              and "개역한글 24:4 = 히브리어 WLC 24:4+24:5" in x244.get("he_note", "")
              and x244.get("ko", "").startswith("건 후에 물을 붓고")
              and (24, 5) not in vmap
              and [x["v"] for x in data["chapters"][23]["verses"]] == [1, 2, 3, 4] + list(range(6, 28)),
              str(x244)[:300])
        x252 = vmap.get((25, 2), {})
        check("25:2 = WLC 25:2+25:3 (merged, he_ref '25:2+25:3', two sof pasuq, 이어 실었습니다 note, two commas) and 25:3 is not a slot",
              x252.get("he_ref") == "25:2+25:3"
              and x252.get("he", "").count(SOF_PASUQ) == 2
              and "이어 실었습니다" in x252.get("he_note", "")
              and "개역한글 25:2 = 히브리어 WLC 25:2+25:3" in x252.get("he_note", "")
              and x252.get("ko", "").count(",") == 2
              and x252.get("ko", "").startswith("인자야 암몬 족속을 향하여")
              and (25, 3) not in vmap
              and [x["v"] for x in data["chapters"][24]["verses"]] == [1, 2] + list(range(4, 18)),
              str(x252)[:300])
        x3320 = vmap.get((33, 20), {})
        check("33:20 is the whole book's only verse without sof pasuq in the source (he does not end with ׃; KO/HE exact)",
              not ends_with_sof_pasuq(x3320.get("he", ""))
              and x3320.get("he") == 'וַאֲמַרְתֶּ֕ם לֹ֥א יִתָּכֵ֖ן דֶּ֣רֶךְ אֲדֹנָ֑י אִ֧ישׁ כִּדְרָכָ֛יו אֶשְׁפּ֥וֹט אֶתְכֶ֖ם בֵּ֥ית יִשְׂרָאֵֽל'
              and x3320.get("ko", "").startswith("그러나 너희가 이르기를"),
              str(x3320)[:260])
        x4037 = vmap.get((40, 37), {})
        check("40:37 ketiv/qere three pairs (ואילו · אילו · מעלו → וְאֵילָ֗יו · אֵילָ֖יו · מַעֲלָֽיו) + one comma, he carries qere",
              x4037.get("ketiv") == "ואילו אילו מעלו"
              and x4037.get("qere") == "וְאֵילָ֗יו אֵילָ֖יו מַעֲלָֽיו"
              and "וְאֵילָ֗יו" in x4037.get("he", "") and "מעלו" not in x4037.get("he", "")
              and x4037.get("ko", "").count(",") == 1 and "이편, 저편" in x4037.get("ko", "")
              and "he_ref" not in x4037,
              str(x4037)[:300])
        check("40:37: chapter 40 has 49 slots, 49 KO; is_partial matches loaded chapters (true at 40, false at 48)",
              data["chapters"][39]["verse_count"] == 49 and data["chapters"][39]["ko_count"] == 49
              and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
              str(data["chapters"][39]["verse_count"]))

    if loaded_n >= 48:
        x411 = vmap.get((41, 1), {})
        check("41:1 begins batch 3 (1:1 with WLC — no he_ref, he ends with sof pasuq; KO/HE exact)",
              "he_ref" not in x411
              and x411.get("he") == 'וַיְבִיאֵ֖נִי אֶל־הַהֵיכָ֑ל וַיָּ֣מָד אֶת־הָאֵילִ֗ים שֵׁשׁ־אַמּ֨וֹת רֹ֧חַב־מִפּ֛וֹ וְשֵׁשׁ־אַמּֽוֹת־רֹ֥חַב מִפּ֖וֹ רֹ֥חַב הָאֹֽהֶל׃'
              and x411.get("ko") == "그가 나를 데리고 성소에 이르러 그 문벽을 척량하니 이편 두께도 육척이요 저편 두께도 육척이라 두께가 이와 같으며",
              str(x411)[:300])
        x4120 = vmap.get((41, 20), {})
        check("41:20 keeps its puncta extraordinaria — 5 × U+05C4 (no U+05C5) inside וְקִ֖יר הַׄהֵׄיׄכָֽׄלׄ׃; he is WLC 41:20 verbatim, no he_ref",
              x4120.get("he") == 'מֵהָאָ֨רֶץ֙ עַד־מֵעַ֣ל הַפֶּ֔תַח הַכְּרוּבִ֥ים וְהַתִּֽמֹרִ֖ים עֲשׂוּיִ֑ם וְקִ֖יר הַׄהֵׄיׄכָֽׄלׄ׃'
              and x4120.get("he", "").count("\u05C4") == 5 and "\u05C5" not in x4120.get("he", "")
              and "he_ref" not in x4120,
              str(x4120)[:300])
        x4622 = vmap.get((46, 22), {})
        check("46:22 keeps its puncta extraordinaria — 7 × U+05C4 (no U+05C5) inside מְׄהֻׄקְׄצָׄעֽׄוֹׄתׄ׃; he is WLC 46:22 verbatim, no he_ref",
              x4622.get("he") == 'בְּאַרְבַּ֜עַת מִקְצֹע֤וֹת הֶֽחָצֵר֙ חֲצֵר֣וֹת קְטֻר֔וֹת אַרְבָּעִ֣ים אֹ֔רֶךְ וּשְׁלֹשִׁ֖ים רֹ֑חַב מִדָּ֣ה אַחַ֔ת לְאַרְבַּעְתָּ֖ם מְׄהֻׄקְׄצָׄעֽׄוֹׄתׄ׃'
              and x4622.get("he", "").count("\u05C4") == 7 and "\u05C5" not in x4622.get("he", "")
              and "he_ref" not in x4622,
              str(x4622)[:300])
        check("puncta in Ezekiel total 12 marks over 2 verses (41:20 five · 46:22 seven; U+05C5 zero anywhere)",
              sum(x.get("he", "").count("\u05C4") + x.get("he", "").count("\u05C5") for x in vmap.values()) == 12
              and not any("\u05C5" in x.get("he", "") for x in vmap.values()),
              str(sum(x.get("he", "").count("\u05C4") for x in vmap.values())))
        x4816 = vmap.get((48, 16), {})
        check("48:16 is the book's only ketiv-only verse — ketiv חמש stays in he unpointed (… חֲמֵ֥שׁ חמש מֵא֖וֹת …), ketiv + he_note only, no qere, no he_ref",
              x4816.get("ketiv") == "חמש" and "qere" not in x4816
              and "חֲמֵ֥שׁ חמש מֵא֖וֹת" in x4816.get("he", "")
              and "he_ref" not in x4816,
              str(x4816)[:300])
        check("48:16: ketiv word is unpointed in he (the pointed חֲמֵ֥שׁ continues to stand before it) and he_note carries the ketiv-only notice",
              x4816.get("he", "").count("חמש") == 1 and "חֲמֵ֥שׁ חמש" in x4816.get("he", "")
              and "읽는 말(케레) 표기 없음" in x4816.get("he_note", "")
              and "he_ref" not in x4816,
              str(x4816)[:300])
        x4313 = vmap.get((43, 13), {})
        check("43:13 keeps its parenthesis (한 자는 팔꿈치에서부터 손가락에 이르고 한 손바닥 넓이가 더한 것이라) verbatim",
              "(한 자는 팔꿈치에서부터 손가락에 이르고 한 손바닥 넓이가 더한 것이라)" in x4313.get("ko", "")
              and x4313.get("ko", "").count("(") == 1 and x4313.get("ko", "").count(")") == 1,
              str(x4313)[:300])
        x4116 = vmap.get((41, 16), {})
        check("41:16 keeps its parenthesis (창은 이미 닫히었더라) and its two paseq marks (41:16 is a 2-paseq slot)",
              x4116.get("ko", "").endswith("(창은 이미 닫히었더라)")
              and x4116.get("he", "").count(PASEQ) == 2 and "he_ref" not in x4116,
              str(x4116)[:300])
        x4514 = vmap.get((45, 14), {})
        check("45:14 keeps its parenthesis (십 밧은 한 호멜이라) verbatim",
              x4514.get("ko", "").endswith("(십 밧은 한 호멜이라)")
              and x4514.get("ko", "").count("(") == 1 and x4514.get("ko", "").count(")") == 1,
              str(x4514)[:300])
        x437 = vmap.get((43, 7), {})
        check("43:7 keeps its two commas (내 보좌의 처소, 내 발을 두는 처소) — the only comma verse of 41..48",
              x437.get("ko", "").count(",") == 2 and "내 보좌의 처소, 내 발을 두는 처소" in x437.get("ko", "")
              and "he_ref" not in x437,
              str(x437)[:300])
        x4216 = vmap.get((42, 16), {})
        check("42:16 ketiv/qere (אמות → מֵא֥וֹת) — he carries qere, ketiv/qere/he_note fields, no he_ref",
              x4216.get("ketiv") == "אמות" and x4216.get("qere") == "מֵא֥וֹת"
              and "מֵא֥וֹת" in x4216.get("he", "") and "אמות" not in x4216.get("he", "")
              and "케티브" in x4216.get("he_note", "") and "he_ref" not in x4216,
              str(x4216)[:300])
        x4220 = vmap.get((42, 20), {})
        check("42:20 is a paseq slot and closes chapter 42 (20 slots, no he_ref)",
              x4220.get("he", "").count(PASEQ) == 1
              and data["chapters"][41]["verse_count"] == 20 and "he_ref" not in x4220,
              str(x4220)[:300])
        x4213 = vmap.get((42, 13), {})
        check("42:13 is a 2-paseq slot; 48:21 is the book's only 3-paseq slot (47:12 two, 41:16 two)",
              x4213.get("he", "").count(PASEQ) == 2
              and vmap.get((48, 21), {}).get("he", "").count(PASEQ) == 3
              and vmap.get((47, 12), {}).get("he", "").count(PASEQ) == 2,
              str([vmap.get(r, {}).get("he", "").count(PASEQ) for r in [(42, 13), (47, 12), (48, 21)]]))
        x4815 = vmap.get((48, 15), {})
        check("48:15 ketiv/qere (בתוכה → בְּתוֹכֽוֹ) and 48:21 ketiv/qere (בתוכה → בְּתוֹכֽוֹ)",
              x4815.get("ketiv") == "בתוכה" and x4815.get("qere") == "בְּתוֹכֽוֹ"
              and vmap.get((48, 21), {}).get("ketiv") == "בתוכה" and vmap.get((48, 21), {}).get("qere") == "בְּתוֹכֽוֹ",
              str(x4815)[:240])
        x4835 = vmap.get((48, 35), {})
        check("48:35 closes the book (35 slots in ch48, ends with sof pasuq; 여호와삼마라 하리라)",
              x4835.get("ko") == "그 사면의 도합이 일만 팔천척이라 그 날 후로는 그 성읍의 이름을 여호와삼마라 하리라"
              and x4835.get("he", "").endswith(SOF_PASUQ)
              and data["chapters"][47]["verse_count"] == 35 and data["chapters"][47]["ko_count"] == 35
              and "he_ref" not in x4835,
              str(x4835)[:300])
        check("batch 3 (41..48): 211 slots = 211 KO = 211 he over 211 WLC verses; 23 ketiv/qere verses 26 pairs + 1 ketiv-only (48:16); he_ref 0",
              sum(c["verse_count"] for c in data["chapters"][40:]) == 211
              and sum(c["ko_count"] for c in data["chapters"][40:]) == 211
              and sum(c["he_count"] for c in data["chapters"][40:]) == 211
              and [c["verse_count"] for c in data["chapters"][40:]] == [26, 20, 27, 31, 25, 24, 23, 35]
              and sum(1 for r, x in vmap.items() if r[0] >= 41 and "ketiv" in x and "qere" in x) == 23
              and sum(len(EXPECTED_QERE[k]) for k in EXPECTED_QERE if k[0] >= 41) == 26
              and not any("he_ref" in x for r, x in vmap.items() if r[0] >= 41),
              str([c["verse_count"] for c in data["chapters"][40:]]))
        check("full book: 48 chapters, 1,271 slots = 1,271 KO = 1,271 he; is_partial false; index EZK entry complete",
              loaded_n == 48 and data["counts"] == {"chapters": 48, "verse_slots": 1271, "ko_verses": 1271, "he_verses": 1271, "ko_omitted": []}
              and data["book"]["chapters"] == 48 and data["book"]["total_chapters"] == 48 and data["book"]["is_partial"] is False
              and bool(ezk_entries) and ezk_entries[0]["chapters"] == 48 and ezk_entries[0]["is_partial"] is False
              and ezk_entries[0]["verse_slots"] == 1271,
              str(data["counts"]))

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
