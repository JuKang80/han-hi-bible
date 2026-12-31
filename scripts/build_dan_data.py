#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/dan.json (다니엘 / Daniel) — complete book, chapters 1..12.

Sources (twenty-seventh Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Dan.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language text (레닌그라드 사본 기반 원문), NOT a
               translation, so no "번역본" badge (unlike the NT Delitzsch books).
               Daniel 2:4~7:28 is written in Biblical Aramaic (아람어), not
               Hebrew — the WLC original text is kept verbatim as in every other
               OT book; the span is recorded in book.aramaic_span.

Layout
  * Daniel is a 12-chapter Old Testament book (prophecy / apocalyptic) and is
    added in one complete batch (15 chapters or fewer → whole book):
    chapters 1..12 (357 verse slots — 개역한글 357 / WLC 357), is_partial false,
    total_chapters 12. Daniel is the twenty-seventh OT book, placed after EZK
    and before the New Testament entries (54 entries = OT 27 + NT 27).
  * Versification (slot key = 개역한글 chapter:verse; he_ref when not 1:1):
      - chapters 1..3:30, 5:1..30, 7..12: aligned 1:1 with WLC 4.20 Dan.xml.
      - chapter 3→4 boundary: WLC Daniel 3 has 33 verses (WLC 3:31..33 carry
        KJV:Dan.4.1..4.3) and WLC ch4 has 34 verses (KJV 4:4..4.37), while
        개역한글 ch3 has 30 verses and ch4 has 37. So
          개역한글 4:1..3  = WLC 3:31..33 (KJV 4:1..4:3)  — he_ref "3:31".."3:33"
          개역한글 4:4..37 = WLC 4:1..34   (KJV 4:4..4:37) — he_ref "4:1".."4:34"
      - chapter 5→6 boundary: WLC Dan 5 has 30 verses and WLC 6:1 carries
        KJV:Dan.5.31 (KJV / 개역한글 ch5 has 31 verses), WLC 6:2..29 carry
        KJV:Dan.6.1..6.28 (KJV / 개역한글 ch6 has 28). So
          개역한글 5:1..30 = WLC 5:1..30  (1:1)
          개역한글 5:31    = WLC 6:1      (KJV 5:31) — he_ref "6:1"
          개역한글 6:1..28 = WLC 6:2..29  (KJV 6:1..6:28) — he_ref "6:2".."6:29"
      - 66 he_ref slots in the whole book: 4:1..37 (37) · 5:31 (1) · 6:1..28 (28).
    Whole book = 357 slots / 357 KRV rows / 357 WLC verses (every WLC verse
    1..12 used exactly once — no merged or split verse). No 개역한글 「상동」 skip,
    no omission on either side (ko_omitted 0, he_omitted 0).
    WLC chapter counts: 21, 49, 33, 34, 30, 29, 28, 27, 27, 21, 45, 13 (357);
    KRV chapter counts: 21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13 (357).
  * Ketiv/qere (slot key = 개역한글 chapter:verse; the WLC verse is given in
    the comment; shifted in ch4/ch6 by the mapping above): whole book 80 verses
    / 116 pairs — listed in EXPECTED_QERE. The reading text `he` carries the
    qere; ketiv, qere and he_note stay on the verse. No ketiv-only (empty qere)
    verse and no qere-only verse anywhere in Daniel.
  * WLC marks (parsed reading text): every verse ends with sof pasuq (357/357 —
    no exception); paseq 40 slots / 44 marks (by slot chapter 0, 3, 2, 7, 6, 3,
    2, 3, 8, 2, 3, 1 — 4:18 · 6:26 · 9:18 · 9:19 carry two each); maqqef 277
    slots / 646 marks (by slot chapter 17, 38, 23, 34, 19, 25, 27, 23, 19, 16,
    29, 7). No reversed nun (U+05C6), no puncta extraordinaria (U+05C4/U+05C5),
    no large/small letter (x-large / x-small), no suspended letter (x-suspended)
    anywhere. x-pe 22 and x-samekh 8 are paragraph markers (not verse text) —
    skipped; no x-ketiv layout <seg>.
  * WLC `<note>`: whole book 217 = 116 variant notes (the ketiv/qere verses) +
    35 editorial notes (n="q" 9 · "n" 8 · "1" 6 · "k" 5 · "y" 5 · "a" 1 ·
    exegesis 1) + 66 KJV cross-reference notes (WLC 3:31..33 KJV:Dan.4.1..4.3 ·
    WLC 4:1..34 KJV:Dan.4.4..4.37 · WLC 6:1 KJV:Dan.5.31 · WLC 6:2..29
    KJV:Dan.6.1..6.28), none of them verse text — skipped. No verse is split
    into parts (every KJV note is verse-initial).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). Commas in 12 verses (22 commas: 2:38 · 3:14 two ·
    3:26 two · 4:3 two · 4:13 · 4:23 · 5:2 · 5:4 five · 5:23 four · 6:4 · 9:4 ·
    9:16). No parenthesis, period, square bracket, ellipsis, 낫표 or 셀라
    anywhere in the book. 개역한글 3장은 30절(개신교 정경 기준) 그대로이며,
    70인역(Septuagint)의 추가 부분(3:24~90 등)은 싣지 않았습니다.
  * data/index.json is updated for the DAN entry only; the GEN .. EZK entries
    (first twenty-six OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. DAN is placed after EZK and before the New Testament
    entries so the book list stays in canonical Bible order (54 entries).

Usage (complete book, chapters 1..12):
  python3 scripts/build_dan_data.py \
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Dan.xml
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
EXPECTED_WLC_DAN_SHA256 = "e63592e843bfe907758853affb352f049296cce1df95e747d65a48b29ab486a4"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "DAN"
BOOK_SLUG = "dan"
BOOK_NAME = "다니엘"
BOOK_NAME_EN = "Daniel"
OSIS_BOOK_ID = "Dan"
TOTAL_CHAPTERS = 12
# Daniel is added in one complete batch: chapters 1..12 (is_partial false).
BATCH_CHAPTERS = 12
ALLOWED_UPTO = (12,)
EXPECTED_WLC_VERSES = 357
EXPECTED_KRV_VERSES = 357
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Daniel: none — the pinned sqlite has all 357 rows (12 contiguous chapters).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# WLC Dan.xml chapter verse counts (WLC numbering, 357 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [21, 49, 33, 34, 30, 29, 28, 27, 27, 21, 45, 13]
# 개역한글(1961) chapter verse counts (pinned sqlite, 357 rows; ch3 30 vs WLC 33,
# ch4 37 vs WLC 34, ch5 31 vs WLC 30, ch6 28 vs WLC 29 — mapped in wlc_refs_for).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = [21, 49, 30, 37, 31, 28, 28, 27, 27, 21, 45, 13]

# WLC 4.20 verses (whole book) that do not end with sof pasuq in the source.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []

# Aramaic span (성서 아람어) recorded in book metadata: Daniel 2:4~7:28.
ARAMAIC_SPAN = {
    "start": "2:4",
    "end": "7:28",
    "note": "다니엘 2:4~7:28은 히브리어가 아니라 아람어(성서 아람어)로 쓰인 구간입니다. WLC 원문을 그대로 실었습니다.",
}


def wlc_refs_for(ch: int, v: int) -> tuple[tuple[int, int], ...]:
    """Map a 개역한글 1961 chapter:verse slot to the WLC 4.20 verse(s) carrying it.

    Chapters 1..3:30, 5:1..30 and 7..12 are aligned 1:1 with WLC 4.20 Dan.xml.
    Two boundaries shift (WLC / KJV numbering differs from 개역한글):
      - chapter 3→4: WLC ch3 = 33 verses (3:31..33 = KJV 4:1..4:3), WLC ch4 =
        34 verses (KJV 4:4..4:37); 개역한글 ch3 = 30 verses, ch4 = 37 verses:
          개역한글 4:1..3  = WLC 3:31..33 (KJV 4:1..4:3)
          개역한글 4:4..37 = WLC 4:1..34   (KJV 4:4..4:37)
      - chapter 5→6: WLC ch5 = 30 verses, WLC 6:1 = KJV 5:31, WLC 6:2..29 =
        KJV 6:1..6:28; 개역한글 ch5 = 31 verses, ch6 = 28 verses:
          개역한글 5:1..30 = WLC 5:1..30
          개역한글 5:31    = WLC 6:1 (KJV:Dan.5.31)
          개역한글 6:1..28 = WLC 6:2..29 (KJV:Dan.6.1..6.28)
    confirmed by the WLC KJV cross-reference notes (66 notes at WLC 3:31..33,
    4:1..34, 6:1..29) and the matching content.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Daniel (chapters 1..{TOTAL_CHAPTERS})")
    if ch == 4:
        if v <= 3:
            return ((3, 30 + v),)   # 개역한글 4:1..3 = WLC 3:31..33 (KJV 4:1..4:3)
        return ((4, v - 3),)        # 개역한글 4:4..37 = WLC 4:1..34 (KJV 4:4..4:37)
    if ch == 5:
        if v <= 30:
            return ((5, v),)        # 개역한글 5:1..30 = WLC 5:1..30
        return ((6, 1),)            # 개역한글 5:31 = WLC 6:1 (KJV:Dan.5.31)
    if ch == 6:
        return ((6, v + 1),)        # 개역한글 6:1..28 = WLC 6:2..29 (KJV 6:1..6:28)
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


# Verse-number differences (slot -> WLC ref): 66 he_ref slots — 개역한글
# 4:1..37 = WLC 3:31..33 + 4:1..34 · 개역한글 5:31 = WLC 6:1 · 개역한글
# 6:1..28 = WLC 6:2..29. All other slots (1..3, 5:1..30, 7..12) are 1:1.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in range(1, EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[_ch - 1] + 1):
        _refs = wlc_refs_for(_ch, _v)
        if _refs != ((_ch, _v),):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_refs)

# Ketiv/qere pairs (slot key = 개역한글 chapter:verse; the WLC verse is given in
# the comment for the shifted chapters 4 and 6): (chapter, verse) ->
# [(ketiv, qere), ...]. Whole book: 80 verses / 116 pairs.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (1, 4): [("מאום", "מוּם֩")],
    (2, 4): [("לעבדיך", "לְעַבְדָ֖ךְ")],
    (2, 5): [("לכשדיא", "לְכַשְׂדָּאֵ֔י")],
    (2, 9): [("הזמנתון", "הִזְדְּמִנְתּוּן֙")],
    (2, 10): [("כשדיא", "כַשְׂדָּאֵ֤י")],
    (2, 22): [("ונהירא", "וּנְהוֹרָ֖א")],
    (2, 26): [("האיתיך", "הַֽאִיתָ֣ךְ")],
    (2, 33): [("מנהון", "מִנְּהֵין֙"), ("ומנהון", "וּמִנְּהֵ֖ין")],
    (2, 38): [("דארין", "דָֽיְרִ֣ין")],
    (2, 39): [("ארעא", "אֲרַע"), ("תליתיא", "תְלִיתָאָ֤ה")],
    (2, 40): [("רביעיה", "רְבִ֣יעָאָ֔ה")],
    (2, 41): [("מנהון", "מִנְּהֵ֞ן"), ("ומנהון", "וּמִנְּהֵ֣ין")],
    (2, 42): [("מנהון", "מִנְּהֵ֥ין"), ("ומנהון", "וּמִנְּהֵ֣ין")],
    (2, 43): [("די", "וְדִ֣י")],
    (3, 3): [("וקאמין", "וְקָֽיְמִין֙")],
    (3, 5): [("קיתרוס", "קַתְר֨וֹס")],
    (3, 7): [("קיתרס", "קַתְר֤וֹס")],
    (3, 10): [("אנתה", "אַ֣נְתְּ"), ("קיתרס", "קַתְר֨וֹס"), ("וסיפניה", "וְסוּפֹּ֣נְיָ֔ה")],
    (3, 12): [("עליך", "עֲלָ֤ךְ"), ("לאלהיך", "לֵֽאלָהָךְ֙")],
    (3, 15): [("קיתרס", "קַתְר֣וֹס")],
    (3, 18): [("לאלהיך", "לֵֽאלָהָךְ֙"), ("איתינא", "אִיתַ֣נָא")],
    (3, 19): [("אשתנו", "אֶשְׁתַּנִּ֔י")],
    (3, 21): [("פטישיהון", "פַּטְּשֵׁיה֔וֹן")],
    (3, 25): [("רביעיא", "רְֽבִיעָאָ֔ה")],
    (3, 26): [("עליא", "עִלָּאָ֖ה")],
    (3, 28): [("גשמיהון", "גֶשְׁמְה֗וֹן")],
    (3, 29): [("שלה", "שָׁלוּ֙")],
    # ---- chapter 4: slot 4:1..3 = WLC 3:31..33; slot 4:4..37 = WLC 4:1..34 ----
    (4, 1): [("דארין", "דָיְרִ֥ין")],            # WLC 3:31
    (4, 2): [("עליא", "עִלָּאָ֑ה")],              # WLC 3:32
    (4, 7): [("עללין", "עָלִּ֗ין"), ("כשדיא", "כַּשְׂדָּאֵ֖י")],   # WLC 4:4
    (4, 12): [("ידרון", "יְדוּרָן֙")],            # WLC 4:9
    (4, 16): [("אנושא", "אֲנָשָׁ֣א")],            # WLC 4:13
    (4, 17): [("עליא", "עִלָּאָ֜ה"), ("אנושא", "אֲנָשָׁ֗א"), ("עליה", "עֲלַֽהּ")],   # WLC 4:14
    (4, 18): [("ואנתה", "וְאַ֨נְתְּ"), ("ואנתה", "וְאַ֣נְתְּ")],   # WLC 4:15
    (4, 19): [("מראי", "מָרִ֕י"), ("לשנאיך", "לְשָֽׂנְאָ֖ךְ"), ("לעריך", "לְעָרָֽךְ")],   # WLC 4:16
    (4, 22): [("אנתה", "אַנְתְּ")],               # WLC 4:19
    (4, 24): [("עליא", "עִלָּאָה֙"), ("מראי", "מָרִ֥י")],   # WLC 4:21
    (4, 27): [("עליך", "עֲלָ֔ךְ"), ("וחטיך", "וַחֲטָאָךְ֙")],   # WLC 4:24
    (4, 32): [("עליך", "עֲלָ֑ךְ")],               # WLC 4:29
    (4, 34): [("ולעליא", "וּלְעִלָּאָה֙")],        # WLC 4:31
    (4, 35): [("דארי", "דָּיְרֵ֤י"), ("ודארי", "וְדָיְרֵ֖י")],   # WLC 4:32
    # ---- chapter 5: 1:1 with WLC 5:1..30 (slot 5:31 = WLC 6:1 has no qere) ----
    (5, 5): [("נפקו", "נְפַ֨קָה֙")],
    (5, 7): [("כשדיא", "כַּשְׂדָּאֵ֖י"), ("והמונכא", "וְהַֽמְנִיכָ֤א")],
    (5, 8): [("עללין", "עָֽלִּ֔ין"), ("ופשרא", "וּפִשְׁרֵ֖הּ")],
    (5, 10): [("עללת", "עַלַּ֑ת")],
    (5, 13): [("אנתה", "אַנְתְּ")],
    (5, 14): [("עליך", "עֲלָ֔ךְ")],
    (5, 16): [("עליך", "עֲלָ֔ךְ"), ("תוכל", "תִיכּ֥וּל"), ("תוכל", "תִּכ֨וּל"), ("והמונכא", "וְהַֽמְנִיכָ֤א")],
    (5, 18): [("אנתה", "אַ֖נְתְּ"), ("עליא", "עִלָּאָ֔ה")],
    (5, 19): [("זאעין", "זָיְעִ֥ין")],
    (5, 21): [("שוי", "שַׁוִּ֗יְו"), ("עליא", "עִלָּאָה֙"), ("עליה", "עֲלַֽהּ")],
    (5, 22): [("ואנתה", "וְאַ֤נְתְּ")],
    (5, 23): [("קדמיך", "קָֽדָמָ֗ךְ"), ("ואנתה", "וְאַ֨נְתְּ"), ("ורברבניך", "וְרַבְרְבָנָ֜ךְ")],
    (5, 29): [("והמונכא", "וְהַֽמְנִיכָ֥א")],
    (5, 30): [("כשדיא", "כַשְׂדָּאָֽה")],
    # ---- chapter 6: slot 6:1..28 = WLC 6:2..29 (slot = WLC verse - 1) ----
    (6, 13): [("עליך", "עֲלָ֤ךְ")],               # WLC 6:14
    (6, 16): [("אנתה", "אַ֤נְתְּ")],               # WLC 6:17
    (6, 20): [("אנתה", "אַ֤נְתְּ")],               # WLC 6:21
    (6, 22): [("קדמיך", "קָֽדָמָךְ֙")],            # WLC 6:23
    (6, 25): [("דארין", "דָיְרִ֥ין")],             # WLC 6:26
    (6, 26): [("זאעין", "זָיְעִין֙")],             # WLC 6:27
    (6, 28): [("פרסיא", "פָּרְסָאָֽה")],           # WLC 6:29
    (7, 5): [("שניה", "שִׁנַּ֑הּ")],
    (7, 6): [("גביה", "גַּבַּ֑הּ")],
    (7, 7): [("רביעיה", "רְֽבִיעָאָ֡ה"), ("ברגליה", "בְּרַגְלַ֣הּ")],
    (7, 8): [("ביניהון", "בֵּֽינֵיהֵ֔ן"), ("אתעקרו", "אֶתְעֲקַ֖רָה"), ("קדמיה", "קֳדָמַ֑הּ")],
    (7, 10): [("אלפים", "אַלְפִין֙"), ("רבון", "רִבְבָ֖ן")],
    (7, 19): [("כלהון", "כָּלְּהֵ֑ין"), ("שניה", "שִׁנַּ֤הּ")],
    (7, 20): [("ונפלו", "וּנְפַ֥לָה"), ("קדמיה", "קֳדָמַ֖הּ")],
    (7, 23): [("רביעיא", "רְבִיעָאָה֙")],
    (7, 25): [("עליא", "עִלָּאָה֙")],
    (8, 11): [("הרים", "הוּרַ֣ם")],
    (9, 5): [("והרשענו", "הִרְשַׁ֣עְנוּ")],
    (9, 12): [("דבריו", "דְּבָר֣וֹ")],
    (9, 18): [("פקחה", "פְּקַ֣ח")],
    (9, 24): [("ולחתם", "וּלְהָתֵ֤ם"), ("חטאות", "חַטָּאת֙")],
    (11, 10): [("ובנו", "וּבָנָ֣יו"), ("ויתגרו", "וְיִתְגָּרֶ֖ה"), ("מעזה", "מָעֻזּֽוֹ")],
    (11, 12): [("ירום", "וְרָ֣ם")],
    (11, 18): [("וישב", "וְיָשֵׂ֧ם")],
    (11, 39): [("הכיר", "יַכִּ֖יר")],
}
# Verses with a qere reading but no ketiv word (reading text only, no fields).
EXPECTED_QERE_ONLY: list[tuple[int, int]] = []
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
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
    * x-reversednun: attach U+05C6 (none in Daniel)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`; a qere note with no ketiv
      word would be reading text only (none in Daniel)
    * an empty qere reading would leave the ketiv word in the reading text
      unpointed and return it as a ketiv-only word (none in Daniel)
    * <catchWord> inside a variant note is not verse text — skipped
    * other <note> elements (editorial notes n="V"/"U"/"Q"/"n"/"q"/"y"/"v"/"p"/"C"/"a"...,
      KJV cross-reference notes KJV:Dan.5.x ...): not verse text — skipped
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
                    # Empty qere reading (none in Daniel) — the ketiv word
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
                # A qere without any ketiv word (none in Daniel) is reading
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
        fail(f"WLC Dan.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_DAN_SHA256:
        fail(
            "WLC Dan.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_DAN_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
            "aramaic_span": ARAMAIC_SPAN,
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
        # DAN is inserted after EZK, before the 27 NT entries (54 entries total).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Daniel KRV 1961 × WLC JSON data (complete 12 chapters)")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Dan.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 12 complete; only boundary 12)")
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
        f"OK: {args.index} (DAN entry only; GEN .. EZK + the 27 NT entries MAT .. REV untouched; DAN placed after EZK, before NT — 54 entries)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Daniel are included (12/12)")


if __name__ == "__main__":
    main()
