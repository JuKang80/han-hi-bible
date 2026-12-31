#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build data/books/isa.json (이사야 / Isaiah) — batches 1..3, chapters 1..66 of 66 (complete).

Sources (twenty-third Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Isa.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language text (레닌그라드 사본 기반 원문), NOT a
               translation, so no "번역본" badge (unlike the NT Delitzsch books).

Layout
  * Isaiah is a 66-chapter Old Testament book (16+ chapters → split into batches).
    Batch 1 = chapters 1..20 (380 slots — 개역한글 380 / WLC 381),
    batch 2 = chapters 1..40 (795 slots — 개역한글 795 / WLC 797),
    batch 3 = chapters 1..66 (1,289 slots — 개역한글 1,289 / WLC 1,291) —
    COMPLETE: is_partial false, total_chapters 66. `--upto N` accepts the batch
    boundaries ALLOWED_UPTO = (20, 40, 66); default --upto 66. Earlier chapters
    already in data/books/isa.json are rebuilt from the same pinned sources and
    must match exactly (check_existing_output aborts otherwise).
  * Versification: chapters 1..6, 8 (8:1..22), 10..29, 31..47, 49..62 and 65..66
    are aligned 1:1 with WLC 4.20 Isa.xml. The differences sit at chapter 7, the
    chapter 8→9 boundary, chapter 30, chapter 48 and the 63→64 boundary:
      - chapter 7: 개역한글 prints 7:9 as 「상동」 (the pinned sqlite has 24 rows
        for chapter 7: 1..8, 10..25) and KRV 7:8 carries KJV 7:8+7:9
        ("대저 아람의 머리는 다메섹이요 … 정녕히 굳게 서지 못하리라 하셨다 할찌니라")
        = WLC 7:8+7:9 → slot 7:8 = WLC 7:8+WLC 7:9 (he_ref "7:8+7:9"), slots
        7:10..25 = WLC 7:10..25 (1:1, same numbers).
      - chapter 8: slots 8:1..22 = WLC 8:1..22 (1:1). WLC 8:23 carries the KJV
        marker KJV:Isa.9.1 — it is KJV/개역한글 9:1.
      - chapter 9: 개역한글 9:1 = WLC 8:23 (he_ref "8:23"), and slots 9:2..21
        = WLC 9:1..20 (he_ref "9:1".."9:20"). WLC 9:1..9:20 carry the KJV
        markers KJV:Isa.9.2..KJV:Isa.9.21 — 21 KJV notes in 1..20
        (WLC 8:23 KJV:Isa.9.1 + WLC 9:1..9:20 KJV:Isa.9.2..9.21).
      - chapter 30 (batch 2): 개역한글 prints 30:2 as 「상동」 (the pinned sqlite
        has 32 rows for chapter 30: 1, 3..33; KLCCL prints 30:2 as
        "[1절과 같음]") and KRV 30:1 carries KJV 30:1+30:2 = WLC 30:1+30:2
        ("화 있을찐저 패역한 자식들이여 … 애굽으로 내려갔으되 나의 입에 묻지
        아니하였으니 죄에 죄를 더하도다") → slot 30:1 = WLC 30:1+WLC 30:2
        (he_ref "30:1+30:2"), slots 30:3..33 = WLC 30:3..33 (1:1, same numbers).
        WLC 30:1 has 2 maqqef, WLC 30:2 none; merged slot 30:1 carries 2 sof pasuq.
      - chapter 48 (batch 3): 개역한글 prints 48:2 as 「상동」 (the pinned sqlite
        has 21 rows for chapter 48: 1, 3..22; KLCCL prints 48:2 as
        "[1절과 같음]") and KRV 48:1 carries KJV 48:1+48:2 = WLC 48:1+48:2
        ("야곱 집이여 이스라엘의 이름으로 일컬음을 받으며 … 거룩한 성 백성이라
        칭하며 … 너희는 이를 들을지어다") → slot 48:1 = WLC 48:1+WLC 48:2
        (he_ref "48:1+48:2", 2 sof pasuq), slots 48:3..22 = WLC 48:3..22
        (1:1, same numbers).
      - chapters 63..64 (batch 3): WLC 63:19 carries the KJV marker
        KJV:Isa.64.1 mid-verse (after …עֲלֵיהֶ֑ם). 개역한글 63:19 = first half
        (ends with עֲלֵיהֶ֑ם, no sof pasuq), 개역한글 64:1 = second half (starts
        לוּא־קָרַ֤עְתָּ, ends with sof pasuq) — both he_ref "63:19" with the
        앞부분/뒷부분 split note — and 개역한글 64:2..12 = WLC 64:1..11 (he_ref
        "64:1".."64:11"). WLC 64:1..11 carry KJV:Isa.64.2..KJV:Isa.64.12
        (12 KJV notes in 41..66 = WLC 63:19 KJV:Isa.64.1 + those 11).
    Batch 1 (1..20) = 380 slots / 380 KRV rows / 381 WLC verses:
    WLC chapter counts 31, 22, 26, 6, 30, 13, 25, 23, 20, 34, 16, 6, 22, 32,
    9, 14, 14, 7, 25, 6 (381);
    KRV chapter counts 31, 22, 26, 6, 30, 13, 24, 22, 21, 34, 16, 6, 22, 32,
    9, 14, 14, 7, 25, 6 (380).
    Batch 2 (21..40) = 415 slots / 415 KRV rows / 416 WLC verses:
    WLC chapter counts 17, 25, 18, 23, 12, 21, 13, 29, 24, 33, 9, 20, 24, 17,
    10, 22, 38, 22, 8, 31 (416);
    KRV chapter counts 17, 25, 18, 23, 12, 21, 13, 29, 24, 32, 9, 20, 24, 17,
    10, 22, 38, 22, 8, 31 (415 — ch30 prints 30:2 as 「상동」).
    Batch 3 (41..66) = 494 slots / 494 KRV rows / 494 WLC verses:
    WLC chapter counts 29, 25, 28, 28, 25, 13, 15, 22, 26, 11, 23, 15, 12, 17,
    13, 12, 21, 14, 21, 22, 11, 12, 19, 11, 25, 24 (494);
    KRV chapter counts 29, 25, 28, 28, 25, 13, 15, 21, 26, 11, 23, 15, 12, 17,
    13, 12, 21, 14, 21, 22, 11, 12, 19, 12, 25, 24 (494 — ch48 prints 48:2 as
    「상동」 → 21; ch64 has 12 slots = second half of WLC 63:19 + WLC 64:1..11).
    Cumulative 1..66 = 1,289 slots / 1,289 KRV rows / 1,291 WLC verses.
    No ko_omitted slot (the 「상동」 7:9·30:2·48:2 are skipped printed numbers,
    not slots), no he_omitted.
    37 he_ref slots in 1..66: 7:8 (merged 7:8+7:9), 9:1 (WLC 8:23), 9:2..9:21
    (WLC 9:1..9:20), 30:1 (merged 30:1+30:2), 48:1 (merged 48:1+48:2), 63:19
    and 64:1 (split WLC 63:19 앞부분·뒷부분), 64:2..12 (WLC 64:1..11).
  * Ketiv/qere (slot key = 개역한글 chapter:verse; WLC verse in the comment):
    1..20 = 12 verses / 12 pairs — 3:15 מלכם→מַה־לָּכֶם֙ · 3:16 נטוות→נְטוּי֣וֹת ·
    5:29 ושאג→יִשְׁאַ֨ג · 9:3 (WLC 9:2) לא→ל֖וֹ · 9:7 (WLC 9:6, anomalous final
    mem ketiv) לםרבה→לְמַרְבֵּ֨ה · 10:6 · 10:13 · 10:32 · 12:5 · 13:16 · 16:3 ·
    18:4 — listed in EXPECTED_QERE.
    21..40 = 14 verses / 17 pairs — 23:12 כתיים→כִּתִּים֙ · 23:13 בחיניו→בַחוּנָ֗יו ·
    25:10 במי→בְּמ֥וֹ · 26:20 two pairs דלתיך→דְּלָתְךָ֖ · יעבור→יַעֲבָר ·
    28:15 two pairs שיט→שׁ֣וֹט · עבר→יַֽעֲבֹר֙ · 29:11 הספר→סֵ֛פֶר ·
    30:5 הבאיש→הֹבִ֔ישׁ · 30:32 בה→בָּֽם · 30:33 הוא→הִ֛יא ·
    32:7 ענוים→עֲנִיִּים֙ · 32:15 וכרמל→וְהַכַּרְמֶ֖ל ·
    36:12 two pairs חראיהם→צוֹאָתָ֗ם · שיניהם→מֵימֵ֥י רַגְלֵיהֶ֖ם ·
    37:30 ואכול→וְאִכְל֥וּ · 39:2 נכתה→נְכֹת֡וֹ — listed in EXPECTED_QERE.
    41..66 = 23 verses / 24 pairs — 41:23 ונרא→וְנִרְאֶ֥ה · 42:20 ראית→רָא֥וֹת ·
    42:24 למשוסה→לִמְשִׁסָּ֧ה · 44:17 יסגוד→יִסְגָּד · 44:24 מי אתי→מֵאִתִּֽי ·
    45:2 אושר→אֲיַשֵּׁ֑ר · 46:11 עצתו→עֲצָתִ֑י · 47:13 הברו→הֹבְרֵ֣י ·
    49:5 לא→ל֣וֹ · 49:6 ונצירי→וּנְצוּרֵ֥י · 49:13 יפצחו→וּפִצְח֥וּ ·
    52:2 התפתחו→הִֽתְפַּתְּחִי֙ · 52:5 two pairs מי לי→מַה־לִּי · משלו→מֹשְׁלָ֤יו ·
    54:16 הן→הִנֵּ֤ה · 55:13 תחת→וְתַ֥חַת · 56:10 צפו→צֹפָ֞יו · 57:19 נוב→נִ֣יב ·
    60:21 מטעו→מַטָּעַ֛י · 62:3 וצנוף→וּצְנִ֥יף · 63:9 לא→ל֣וֹ ·
    65:4 ופרק→וּמְרַ֥ק · 65:7 על→אֶל · 66:17 אחד→אַחַת֙ — listed in
    EXPECTED_QERE. Whole 1..66 = 49 verses / 53 pairs. The reading text `he`
    carries the qere; ketiv, qere and he_note stay on the verse. No ketiv-only
    (empty qere) and no qere-only verse in 1..66.
  * WLC marks (parsed reading text): every WLC verse ends with sof pasuq
    (1..66: 1,291/1,291 WLC verses — no exception in the whole book). Every
    slot ends with sof pasuq except slot 63:19 (the first half of the split
    WLC 63:19 carries no sof pasuq — 1,288/1,289 slots).
    1..20: paseq 25 slots / 27 marks; maqqef 261 slots / 515 marks.
    21..40: paseq 32 slots / 36 marks; maqqef 300 slots / 625 marks.
    41..66: paseq 30 slots / 32 marks; maqqef 343 slots / 693 marks
    (slot counts differ from WLC chapter counts at 48:1 merged and 63:19 split).
    1..66: paseq 87 slots / 95 marks; maqqef 904 slots / 1,833 marks.
    Special marks: puncta extraordinaria in one verse — WLC 44:9 ("הֵׄ֗מָּׄהׄ",
    3 upper dots U+05C4, no U+05C5) — and one small letter (x-small <seg>) at
    WLC 44:14 (the small nun ן in אֹ֖רֶן), both kept verbatim in the reading
    text. No reversed nun (U+05C6), no large letter, no suspended letter, no
    U+05C5 anywhere in 1..66.
    x-pe 1..40: 27, 41..66: 14 (41:16·41:20·41:29·42:4·42:9·42:25·44:5·44:23·
    45:13·45:17·48:16·49:21·50:11·65:12), 1..66: 41; x-samekh 1..40: 100,
    41..66: 68, 1..66: 168 — paragraph markers (not verse text) — skipped.
  * WLC `<note>` 1..66: 120 = 53 variant + 34 editorial (33 plain + 1 exegesis)
    + 33 KJV cross-reference notes (verse-number markers, not verse text).
    1..20: 43 = 12 variant + 10 editorial (5 `n="1"`, 2 `c`, 1 `a`, 1 `F`,
    1 exegesis) + 21 KJV.
    21..40: 27 = 17 variant + 10 editorial (8 `n="1"`, 1 `c`, 1 `p`) + 0 KJV.
    41..66: 50 = 24 variant + 14 editorial (6 `n="1"`, 2 `c`, 1 `k`, 1 `4`,
    1 `6`, 1 `p`, 1 `n`, 1 `q`) + 12 KJV (WLC 63:19 + 64:1..11).
    The only mid-verse KJV marker in the book is WLC 63:19 (split, batch 3).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). 1..20: commas in 19 verses (29 commas: 1:8·1:26·
    3:5·3:16·3:25·4:3·4:5·5:24·6:13·8:4·8:14·9:6·9:21·13:5·16:9·18:3·19:20·
    19:25·20:4; 1:8·1:26·4:3·4:5·8:4·8:14·13:5·18:3·19:20·19:25·20:4 are single
    commas, 3:5·3:16·3:25·5:24·6:13·9:6·9:21·16:9 have 2 each) — see
    EXPECTED_COMMA_VERSES.
    21..40: commas in 24 verses (33 commas: 21:1·21:7·22:2·23:18·28:2(2)·
    28:8·28:10·28:13·28:28·29:7·30:14·30:25·31:7·32:2·32:13·33:15(6)·34:1·
    35:4(2)·37:27(3)·38:14·40:4·40:12·40:17·40:28).
    41..66: commas in 47 verses (54 commas: 41:2·41:12·41:14·41:25·42:1·42:8·
    43:3·43:10·43:16·43:20·44:1·44:2·44:3·44:6·44:22·45:4·47:12·49:7·49:12·
    51:7·51:10·51:22·51:23·55:1·55:7·56:2·56:5·57:3·57:4·57:5·58:1·58:13·
    59:3·60:3·60:6·60:8·60:14·60:16·60:18·61:1·61:9·62:1·62:2·62:3·62:8·
    63:7·66:12); parenthesis in 47:4 ("(우리의 구속자는 그 이름이 만군의 …
    거룩한 자시니라)" — whole verse); `셀라` at 42:11 (the place name "셀라의
    거민들", not musical Selah).
    1..66: 90 comma verses / 116 commas (19+24+47 / 29+33+54); parenthesis only
    47:4; `셀라` in 2 verses (16:1 "셀라에서부터" · 42:11 "셀라의 거민들", both
    place names, not musical Selah); no period, square bracket, ellipsis or
    낫표 anywhere in 1..66.
  * data/index.json is updated for the ISA entry only; the GEN .. SNG entries
    (first twenty-two OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. ISA is placed after SNG and before the New Testament
    entries so the book list stays in canonical Bible order (50 entries).

Usage (batch 3 — chapters 1..66, is_partial false, complete):
  python3 scripts/build_isa_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Isa.xml --upto 66
(Batch 1 — --upto 20 — and batch 2 — --upto 40 — still build the same slots.)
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
EXPECTED_WLC_ISA_SHA256 = "0807678de609bdef284bed5400b94ddab570d101b593c7f59ae1939015572fa2"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "ISA"
BOOK_SLUG = "isa"
BOOK_NAME = "이사야"
BOOK_NAME_EN = "Isaiah"
OSIS_BOOK_ID = "Isa"
TOTAL_CHAPTERS = 66
# Isaiah is added in batches (16+ chapters): batch 1 = chapters 1..20, batch 2 = chapters 1..40,
# batch 3 = chapters 1..66 (complete, is_partial false).
BATCH_CHAPTERS = 66
ALLOWED_UPTO = (20, 40, 66)
EXPECTED_WLC_VERSES = 1291
EXPECTED_KRV_VERSES = 1289
# 개역한글(1961) verse numbers that are not slots: chapter 7 prints 7:9 as 「상동」
# (pinned sqlite has 24 rows for chapter 7: 1..8, 10..25) and chapter 30 prints
# 30:2 as 「상동」 (32 rows: 1, 3..33; KLCCL prints 30:2 as "[1절과 같음]").
# KRV 7:8 carries KJV 7:8+7:9 = WLC 7:8+7:9 and KRV 30:1 carries KJV 30:1+30:2
# = WLC 30:1+30:2 (MERGED_VERSE_SLOTS), so every other slot is 1:1.
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {7: (9,), 30: (2,), 48: (2,)}
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Isaiah 1..66: none — no verse is shown as ko_omitted (he_omitted 0 too).
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# WLC Isa.xml chapter verse counts (WLC numbering, all 66 chapters, 1291 verses).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    31, 22, 26, 6, 30, 13, 25, 23, 20, 34,
    16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
    17, 25, 18, 23, 12, 21, 13, 29, 24, 33,
    9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
    29, 25, 28, 28, 25, 13, 15, 22, 26, 11,
    23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
    11, 12, 19, 11, 25, 24,
]
# 개역한글(1961) chapter verse counts (pinned sqlite, all 66 chapters, 1289 rows;
# ch7 24 vs WLC 25 · ch8 22 vs WLC 23 · ch9 21 vs WLC 20 — mapped in wlc_parts_for).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    31, 22, 26, 6, 30, 13, 24, 22, 21, 34,
    16, 6, 22, 32, 9, 14, 14, 7, 25, 6,
    17, 25, 18, 23, 12, 21, 13, 29, 24, 32,
    9, 20, 24, 17, 10, 22, 38, 22, 8, 31,
    29, 25, 28, 28, 25, 13, 15, 21, 26, 11,
    23, 15, 12, 17, 13, 12, 21, 14, 21, 22,
    11, 12, 19, 12, 25, 24,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots).
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS

# WLC 4.20 Isa.xml verses (whole book) that do not end with sof pasuq in the
# source. Isaiah: none — all 1291 verses end with sof pasuq (1..20: 381/381).
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips 「상동」)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# ---------------------------------------------------------------------------
# Versification mapping (개역한글 slot -> WLC part)
#
#   chapters 1..6             1:1 with WLC (slot v = WLC v)
#   chapter 7                 개역한글 prints 7:9 as 「상동」 (no sqlite row; slots
#                             1..8, 10..25 = 24); slot 7:8 = WLC 7:8+7:9
#                             (he_ref "7:8+7:9"), slots 7:10..25 = WLC 7:10..25.
#   chapter 8                 8:1..22 = WLC 8:1..22 (1:1; WLC 8:23 = KJV 9:1)
#   chapter 9                 개역한글 9:1 = WLC 8:23 (KJV:Isa.9.1 — the KJV
#                             9:1 verse is numbered 8:23 in the Hebrew text),
#                             개역한글 9:2..21 = WLC 9:1..20 (he_ref "9:1".."9:20")
#   chapters 10..20           1:1 with WLC (slot v = WLC v)
#   chapters 21..29           1:1 with WLC (slot v = WLC v)
#   chapter 30                개역한글 prints 30:2 as 「상동」 (no sqlite row; slots
#                             1, 3..33 = 32); slot 30:1 = WLC 30:1+30:2
#                             (he_ref "30:1+30:2"), slots 30:3..33 = WLC 30:3..33.
#   chapters 31..40           1:1 with WLC (slot v = WLC v)
#   chapters 41..47           1:1 with WLC (slot v = WLC v)
#   chapter 48                개역한글 prints 48:2 as 「상동」 (no sqlite row; slots
#                             1, 3..22 = 21; KLCCL prints 48:2 as "[1절과 같음]")
#                             and KRV 48:1 carries KJV 48:1+48:2 = WLC 48:1+48:2
#                             → slot 48:1 = WLC 48:1+48:2 (he_ref "48:1+48:2"),
#                             slots 48:3..22 = WLC 48:3..22 (1:1).
#   chapters 49..62           1:1 with WLC (slot v = WLC v)
#   chapters 63..64           WLC 63:19 contains a mid-verse KJV marker
#                             (KJV:Isa.64.1): the first half is 개역한글 63:19 and
#                             the second half is 개역한글 64:1 (both he_ref
#                             "63:19"); slots 64:2..12 = WLC 64:1..11 (he_ref
#                             "64:1".."64:11"). WLC 64:1..11 carry KJV:Isa.64.2..
#                             KJV:Isa.64.12.
#   chapters 65..66           1:1 with WLC (slot v = WLC v)
#
# A part is (chapter, verse) for a whole WLC verse, or (chapter, verse,
# "first"/"second") for the two halves of WLC 63:19 (split over slots 63:19
# and 64:1). A merged slot carries several whole WLC verses joined in order.
# ---------------------------------------------------------------------------
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    # KRV 7:8 carries KJV 7:8+7:9 (= WLC 7:8+7:9); KRV 7:9 is 「상동」 (no row).
    (7, 8): ((7, 8), (7, 9)),
    # KRV 30:1 carries KJV 30:1+30:2 (= WLC 30:1+30:2); KRV 30:2 is 「상동」 (no row).
    (30, 1): ((30, 1), (30, 2)),
    # KRV 48:1 carries KJV 48:1+48:2 (= WLC 48:1+48:2); KRV 48:2 is 「상동」 (no row).
    (48, 1): ((48, 1), (48, 2)),
}
# Slot → (WLC chapter, WLC verse, which half) for the mid-verse KJV marker
# split of WLC 63:19 (KJV:Isa.64.1): slot 63:19 = first half (ends with
# עֲלֵיהֶם before the marker), slot 64:1 = second half (starts לוּא־קָרַעְתָּ).
SPLIT_SLOTS: dict[tuple[int, int], tuple[int, int, str]] = {
    (63, 19): (63, 19, "first"),
    (64, 1): (63, 19, "second"),
}
# Chapters whose slots after slot 1 sit N WLC verses earlier/later
# (slot v = WLC v + N): chapter 64 skips WLC 63:19's second half at slot 1,
# so slot 2 = WLC 64:1 … slot 12 = WLC 64:11 (N = -1). Slot 1 is SPLIT_SLOTS.
CHAPTER_SHIFT: dict[int, int] = {64: -1}
# 개역한글 9:1 = WLC 8:23, and the rest of chapter 9 moves one WLC verse back
# (slot v (2..21) = WLC 9:(v-1)). KJV note markers KJV:Isa.9.1 (WLC 8:23) and
# KJV:Isa.9.2..9.21 (WLC 9:1..9:20) confirm the mapping.
NINTH_CHAPTER_SHIFT = 1
SPLIT_PART_LABELS = {"first": "앞부분", "second": "뒷부분"}

# WLC KJV cross-reference notes (WLC 절 -> 주석 문자열) — 33개:
# 1..20 = 21 (WLC 8:23 KJV:Isa.9.1 + WLC 9:1..9:20 KJV:Isa.9.2..9.21),
# 21..40 = 0, 41..66 = 12 (WLC 63:19 KJV:Isa.64.1 + WLC 64:1..64:11
# KJV:Isa.64.2..64.12 — the #1..numbering shift across the 63→64 boundary).
EXPECTED_KJV_NOTES: dict[tuple[int, int], str] = {(8, 23): "KJV:Isa.9.1"}
for _n in range(1, 21):
    EXPECTED_KJV_NOTES[(9, _n)] = f"KJV:Isa.9.{_n + 1}"
EXPECTED_KJV_NOTES[(63, 19)] = "KJV:Isa.64.1"
for _n in range(1, 12):
    EXPECTED_KJV_NOTES[(64, _n)] = f"KJV:Isa.64.{_n + 1}"
# WLC <note> stats for the loaded batch (1..upto): total, variant, KJV, editorial, exegesis.
EXPECTED_NOTE_STATS = {
    20: (43, 12, 21, 10, 1),
    40: (70, 29, 21, 20, 1),
    66: (120, 53, 33, 34, 1),
}


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s).

    A part is (chapter, verse) for a whole WLC verse; a merged slot carries
    several whole WLC verses (slot 7:8 = WLC 7:8+7:9, slot 30:1 = WLC
    30:1+30:2). Chapters beyond the loaded batch are not mapped yet.
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Isaiah (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if (ch, v) in SPLIT_SLOTS:
        return (SPLIT_SLOTS[(ch, v)],)
    if (ch, v) in MERGED_VERSE_SLOTS:
        return MERGED_VERSE_SLOTS[(ch, v)]
    if ch == 9:
        if v == 1:
            return ((8, 23),)
        return ((9, v - NINTH_CHAPTER_SHIFT),)
    if ch in CHAPTER_SHIFT:
        return ((ch, v + CHAPTER_SHIFT[ch]),)
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:4' or '7:8+7:9' (joined)."""
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# WLC verse (2-tuple) → slots that use it.
WLC_TO_SLOTS: dict[tuple[int, int], list[tuple[int, int]]] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        for _p in wlc_parts_for(_ch, _v):
            _ref = (_p[0], _p[1])
            _slot = (_ch, _v)
            if _slot not in WLC_TO_SLOTS.setdefault(_ref, []):
                WLC_TO_SLOTS[_ref].append(_slot)

# Verse-number differences (slot -> WLC ref): 23 he_ref slots — 7:8 (WLC
# 7:8+7:9 merged), 9:1..21 (WLC 8:23, then WLC 9:1..9:20) and 30:1 (WLC
# 30:1+30:2 merged).
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere pairs in Isaiah 1..40 (slot key = 개역한글 chapter:verse; WLC key
# in the comment): 1..20 = 12 verses / 12 pairs — 3:15 (WLC 3:15) מלכם / מַה־לָּכֶם֙ ·
# 3:16 (WLC 3:16) נטוות / נְטוּי֣וֹת · 5:29 (WLC 5:29) ושאג / יִשְׁאַ֨ג ·
# 9:3 (WLC 9:2) לא / ל֖וֹ · 9:7 (WLC 9:6, anomalous final mem ketiv)
# לםרבה / לְמַרְבֵּ֨ה · 10:6 · 10:13 · 10:32 · 12:5 · 13:16 · 16:3 · 18:4.
# 21..40 = 14 verses / 17 pairs — 23:12 · 23:13 · 25:10 · 26:20 (two pairs) ·
# 28:15 (two pairs) · 29:11 · 30:5 · 30:32 · 30:33 · 32:7 · 32:15 · 36:12 (two
# pairs) · 37:30 · 39:2. Whole 1..40 = 26 verses / 29 pairs.
# No qere-only and no ketiv-only verse in 1..40.
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (3, 15): [("מלכם", "מַה־לָּכֶם֙")],
    (3, 16): [("נטוות", "נְטוּי֣וֹת")],
    (5, 29): [("ושאג", "יִשְׁאַ֨ג")],
    (9, 3): [("לא", "ל֖וֹ")],
    (9, 7): [("לםרבה", "לְמַרְבֵּ֨ה")],
    (10, 6): [("ולשימו", "וּלְשׂוּמ֥וֹ")],
    (10, 13): [("ועתידתיהם", "וַעֲתוּדֽוֹתֵיהֶם֙")],
    (10, 32): [("בית", "בַּת")],
    (12, 5): [("מידעת", "מוּדַ֥עַת")],
    (13, 16): [("תשגלנה", "תִּשָּׁכַֽבְנָה")],
    (16, 3): [("הביאו", "הָבִ֤יאִי")],
    (18, 4): [("אשקוטה", "אֶשְׁקֳטָ֖ה")],
    # --- batch 2 (21..40): 14 verses / 17 pairs ---
    (23, 12): [("כתיים", "כִּתִּים֙")],
    (23, 13): [("בחיניו", "בַחוּנָ֗יו")],
    (25, 10): [("במי", "בְּמ֥וֹ")],
    (26, 20): [("דלתיך", "דְּלָתְךָ֖"), ("יעבור", "יַעֲבָר")],
    (28, 15): [("שיט", "שׁ֣וֹט"), ("עבר", "יַֽעֲבֹר֙")],
    (29, 11): [("הספר", "סֵ֛פֶר")],
    (30, 5): [("הבאיש", "הֹבִ֔ישׁ")],
    (30, 32): [("בה", "בָּֽם")],
    (30, 33): [("הוא", "הִ֛יא")],
    (32, 7): [("ענוים", "עֲנִיִּים֙")],
    (32, 15): [("וכרמל", "וְהַכַּרְמֶ֖ל")],
    (36, 12): [("חראיהם", "צוֹאָתָ֗ם"), ("שיניהם", "מֵימֵ֥י רַגְלֵיהֶ֖ם")],
    (37, 30): [("ואכול", "וְאִכְל֥וּ")],
    (39, 2): [("נכתה", "נְכֹת֡וֹ")],
    # --- batch 3 (41..66): 23 verses / 24 pairs ---
    (41, 23): [("ונרא", "וְנִרְאֶ֥ה")],
    (42, 20): [("ראית", "רָא֥וֹת")],
    (42, 24): [("למשוסה", "לִמְשִׁסָּ֧ה")],
    (44, 17): [("יסגוד", "יִסְגָּד")],
    (44, 24): [("מי אתי", "מֵאִתִּֽי")],
    (45, 2): [("אושר", "אֲיַשֵּׁ֑ר")],
    (46, 11): [("עצתו", "עֲצָתִ֑י")],
    (47, 13): [("הברו", "הֹבְרֵ֣י")],
    (49, 5): [("לא", "ל֣וֹ")],
    (49, 6): [("ונצירי", "וּנְצוּרֵ֥י")],
    (49, 13): [("יפצחו", "וּפִצְח֥וּ")],
    (52, 2): [("התפתחו", "הִֽתְפַּתְּחִי֙")],
    (52, 5): [("מי לי", "מַה־לִּי"), ("משלו", "מֹשְׁלָ֤יו")],
    (54, 16): [("הן", "הִנֵּ֤ה")],
    (55, 13): [("תחת", "וְתַ֥חַת")],
    (56, 10): [("צפו", "צֹפָ֞יו")],
    (57, 19): [("נוב", "נִ֣יב")],
    (60, 21): [("מטעו", "מַטָּעַ֛י")],
    (62, 3): [("וצנוף", "וּצְנִ֥יף")],
    (63, 9): [("לא", "ל֣וֹ")],
    (65, 4): [("ופרק", "וּמְרַ֥ק")],
    (65, 7): [("על", "אֶל")],
    (66, 17): [("אחד", "אַחַת֙")],
}
# Verses with a qere reading but no ketiv word (reading text only, no fields).
EXPECTED_QERE_ONLY: list[tuple[int, int]] = []
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`).
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
SPLIT_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — WLC {wlc_ref} 한 절을 개역한글(1961)의 절 구분에 따라 두 절로 나누어 실었습니다({part})."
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


def parse_wlc_verse(v_el) -> tuple[str, list[tuple[str, str]], list[str], list[str]]:
    """Return (reading text, ketiv/qere pairs, ketiv-only words, parts) for one WLC verse element.

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6 (none in Isaiah 1..20)
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`; a qere note with no ketiv
      word would be reading text only (none in Isaiah 1..20)
    * a <seg subType="x-ketiv"> layout mark (the maqqef between ketiv words at
      WLC 52:5) belongs to the ketiv — skipped, not part of the qere reading
    * an empty qere reading would leave the ketiv word in the reading text
      unpointed and return it as a ketiv-only word (none in Isaiah 1..20)
    * <catchWord> inside a variant note is not verse text — skipped
    * a <note> starting with "KJV:" marks a KJV verse boundary: a marker after
      some text starts a new part (none mid-verse in Isaiah 1..20 — all 21
      KJV notes sit at the head of WLC 8:23 and WLC 9:1..9:20; the whole
      book's only mid-verse KJV marker is WLC 63:19, outside this batch)
    * other <note> elements (editorial notes n="1"/"c"/"a"/"F"..., exegesis
      notes ("A single word in the text has been divided for exegesis.")):
      not verse text — skipped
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
                # A layout mark that belongs to the ketiv word (e.g. the maqqef
                # between ketiv words of WLC 52:5) — not part of the qere reading.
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
            else:
                fail(f"unexpected WLC seg type {typ!r} in {ref}")
        elif tag == "note":
            if el.attrib.get("type") == "variant":
                rdg = el.find(f"{WLC_NS}rdg")
                if rdg is None or rdg.attrib.get("type") != "x-qere":
                    fail(f"unexpected variant note in {ref}")
                qt = "".join(rdg.itertext()).strip().replace("/", "")
                if not qt:
                    # Empty qere reading (none in Isaiah 1..20) — the ketiv
                    # word stays in the reading text as written and is
                    # recorded as a ketiv-only word (no `qere` field).
                    if pending_ketivs:
                        kw = " ".join(pending_ketivs)
                        append_word(out, kw, after_maqqef)
                        after_maqqef = False
                        ketiv_only.append(kw)
                        pending_ketivs = []
                    continue
                # A ketiv phrase written as several consecutive ketiv words
                # belongs to its single qere reading.
                # A qere without any ketiv word is reading text only — not a
                # ketiv/qere pair (none in Isaiah 1..20).
                if pending_ketivs:
                    pairs.append((" ".join(pending_ketivs), qt))
                    pending_ketivs = []
                append_word(out, qt, after_maqqef)
                after_maqqef = False
            else:
                # KJV verse marker: starts a new part when the current part has
                # text (none mid-verse in Isaiah 1..20 — all 21 are verse-initial).
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
                # editorial / exegesis notes are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    flush_part()
    if not parts:
        fail(f"empty WLC verse text in {ref}")
    text = " ".join(parts)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only, parts


def split_wlc_7_1(text: str) -> list[str]:
    """Split WLC 7:1 into its two halves at SPLIT_7_1_BOUNDARY.

    KRV 6:13 = first half (ends with בָּ֑ךְ, no sof pasuq),
    KRV 6:14 = second half (starts with מַֽה־תֶּחֱזוּ֙, ends with sof pasuq).
    """
    first_end, second_start = SPLIT_7_1_BOUNDARY
    idx = text.find(" " + second_start)
    if idx < 0:
        fail(f"WLC 7:1 split boundary not found (second half start {second_start!r})")
    first, second = text[:idx], text[idx + 1:]
    if not first.startswith("שׁ֤וּבִי") or not first.endswith(first_end):
        fail(f"WLC 7:1 first half unexpected: {first!r}")
    if not second.startswith(second_start) or not second.endswith(SOF_PASUQ):
        fail(f"WLC 7:1 second half unexpected: {second!r}")
    if SOF_PASUQ in first or "  " in first or "  " in second:
        fail("WLC 7:1 halves malformed")
    if first + " " + second != text:
        fail("WLC 7:1 split does not rejoin to the source text")
    return [first, second]


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Isa.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_ISA_SHA256:
        fail(
            "WLC Isa.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_ISA_SHA256} (commit {EXPECTED_WLC_COMMIT})"
        )
    root = ET.parse(wlc_path).getroot()
    div = root.find(f'.//o:div[@osisID="{OSIS_BOOK_ID}"]', OSIS_NS)
    if div is None:
        fail(f'book div osisID="{OSIS_BOOK_ID}" not found in OSIS XML')
    verses: dict[tuple[int, int], str] = {}
    split_parts: dict[tuple[int, int], list[str]] = {}
    qere_seen: dict[tuple[int, int], list[tuple[str, str]]] = {}
    qere_only_seen: list[tuple[int, int]] = []
    ketiv_only_seen: dict[tuple[int, int], str] = {}
    kjv_seen: dict[tuple[int, int], str] = {}
    notes_total = 0
    kjv_notes = 0
    variant_notes = 0
    editorial_notes = 0
    exegesis_notes = 0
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
            if (ch_num, verse_num) in EXPECTED_NO_SOF_PASUQ_FULL:
                if ends_with_sof_pasuq(text):
                    fail(f"WLC {ch_num}:{verse_num} unexpectedly ends with sof pasuq (exception list)")
            elif not ends_with_sof_pasuq(text):
                fail(f"WLC {ch_num}:{verse_num} does not end with sof pasuq")
            verses[(ch_num, verse_num)] = text
            # A mid-verse KJV marker splits a WLC verse into parts — only the
            # loaded batch matters (WLC 63:19, outside 1..20, has such a marker).
            if len(parts) > 1 and ch_num <= upto:
                split_parts[(ch_num, verse_num)] = parts
            for n in list(v_el):
                if ch_num <= upto and n.tag.split("}")[-1] == "note":
                    notes_total += 1
                    ntyp = n.attrib.get("type")
                    ntext = "".join(n.itertext()).strip()
                    if ntyp == "variant":
                        variant_notes += 1
                    elif ntyp == "exegesis":
                        exegesis_notes += 1
                        editorial_notes += 1
                    elif ntext.startswith("KJV:"):
                        kjv_notes += 1
                        kjv_seen[(ch_num, verse_num)] = ntext
                    else:
                        editorial_notes += 1
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    # The only WLC verse in Isaiah split into parts by a mid-verse KJV marker
    # is WLC 63:19 (KJV:Isa.64.1, split over slots 63:19 and 64:1); all other
    # KJV notes sit at the head of their verse (WLC 8:23, 9:1..9:20, 64:1..11).
    expected_split = {(63, 19)} if upto >= 64 else set()
    if set(split_parts) != expected_split:
        fail(f"unexpected KJV-marker split verses in 1..{upto}: {sorted(split_parts)} (expected {sorted(expected_split)})")
    if (63, 19) in split_parts:
        p6319 = split_parts[(63, 19)]
        if len(p6319) != 2 or p6319[0] + " " + p6319[1] != verses[(63, 19)]:
            fail("WLC 63:19 must split into exactly two parts rejoining to the source text")
        if not p6319[0].endswith("עֲלֵיהֶ֑ם") or not p6319[1].startswith("לוּא־קָרַ֤עְתָּ") or SOF_PASUQ in p6319[0]:
            fail(f"WLC 63:19 split boundary unexpected: {p6319[0][-30:]!r} / {p6319[1][:30]!r}")
    # KJV note positions: WLC 8:23 KJV:Isa.9.1 and WLC 9:1..9:20 KJV:Isa.9.2..9.21.
    if kjv_seen != EXPECTED_KJV_NOTES:
        fail(f"unexpected KJV notes: {sorted(kjv_seen.items())[:5]} (expected {sorted(EXPECTED_KJV_NOTES.items())[:5]})")
    exp_total, exp_variant, exp_kjv, exp_ed, exp_ex = EXPECTED_NOTE_STATS[upto]
    if (notes_total, variant_notes, kjv_notes, editorial_notes, exegesis_notes) != (
        exp_total, exp_variant, exp_kjv, exp_ed, exp_ex
    ):
        fail(
            f"unexpected WLC note stats: total {notes_total} ({exp_total}), variant {variant_notes} ({exp_variant}), "
            f"KJV {kjv_notes} ({exp_kjv}), editorial {editorial_notes} ({exp_ed}, exegesis {exegesis_notes} ({exp_ex}))"
        )
    # ketiv/qere and ketiv-only are collected by WLC verse key; compare by slot key.
    qere_by_slot: dict[tuple[int, int], list[tuple[str, str]]] = {}
    for k, v in qere_seen.items():
        if k[0] > upto:
            continue
        slots = WLC_TO_SLOTS.get(k, [])
        if len(slots) != 1:
            fail(f"qere in a split/unmapped WLC verse {k}: {slots}")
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
            fail(f"ketiv-only in a split/unmapped WLC verse {k}: {slots}")
        ketiv_only_by_slot[slots[0]] = v
    expected_loaded_ketiv_only = {k: v for k, v in EXPECTED_KETIV_ONLY.items() if k[0] <= upto}
    if ketiv_only_by_slot != expected_loaded_ketiv_only:
        fail(f"unexpected ketiv-only verses: {ketiv_only_by_slot} (expected {expected_loaded_ketiv_only})")
    note_stats = {
        "notes_total": notes_total, "kjv_notes": kjv_notes,
        "variant_notes": variant_notes, "editorial_notes": editorial_notes,
        "exegesis_notes": exegesis_notes,
    }
    return verses, digest, qere_seen, ketiv_only_seen, split_parts, note_stats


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
    dup = sorted({k for k in set(used) if used.count(k) > 1})
    expected_dup = [(63, 19)] if (63, 19) in wlc_batch else []
    if dup != expected_dup:
        fail(f"WLC verse mapped to more than one slot: {dup} (expected only the split WLC 63:19)")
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


def build_he(parts: tuple, wlc: dict, split_parts: dict) -> str:
    """Hebrew reading text for a slot (whole WLC verses joined; merged slot 7:8 = 7:8+7:9;
    a 3-tuple part takes the first/second half of a KJV-marker split WLC verse)."""
    out: list[str] = []
    for p in parts:
        if len(p) == 3:
            c, vv, which = p
            pieces = split_parts.get((c, vv))
            if not pieces or len(pieces) != 2:
                fail(f"WLC {c}:{vv} is not split into two KJV-marked parts")
            out.append(pieces[0] if which == "first" else pieces[1])
            continue
        if p not in wlc:
            fail(f"missing WLC verse {p[0]}:{p[1]}")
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
                   split_parts: dict, ketiv_only_seen: dict | None = None) -> list[dict]:
    ketiv_only_seen = ketiv_only_seen or {}
    krv_by_ch = verses_by_chapter(krv)
    chapters = []
    used_wlc: set[tuple[int, int]] = set()
    for ch in range(1, upto + 1):
        slot_n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
        slots = slot_verse_numbers(ch)
        if len(slots) != slot_n:
            fail(f"chapter {ch} slot numbers {len(slots)} != {slot_n}")
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in slots if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in slots:
            parts = wlc_parts_for(ch, v)
            for p in parts:
                r = (p[0], p[1])
                if r not in wlc:
                    fail(f"slot {ch}:{v} maps to missing WLC verse {r[0]}:{r[1]}")
                used_wlc.add(r)
            he = build_he(parts, wlc, split_parts)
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
            f"{sorted(expected_wlc - set(used_wlc))[:5]} extra {sorted(set(used_wlc) - expected_wlc)[:5]}"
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
    wlc, wlc_sha, qere_seen, ketiv_only_seen, split_parts, note_stats = load_wlc(wlc_path, upto)

    if krv_book[4] != TOTAL_CHAPTERS:
        fail(f"KRV chapter_count {krv_book[4]} != {TOTAL_CHAPTERS}")
    check_source_counts(krv, wlc, upto)

    chapters = build_chapters(wlc, krv, qere_seen, upto, split_parts, ketiv_only_seen)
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
        # ISA is inserted after SNG, before the 27 NT entries (50 entries total).
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build Isaiah KRV 1961 × WLC JSON data (batch 3: chapters 1..66 of 66 — complete)")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Isa.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 66 — batch 3 complete; allowed: 20, 40, 66)")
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
    print(f"OK: WLC notes {note_stats}")
    print(
        f"OK: {args.index} (ISA entry only; GEN .. SNG + the 27 NT entries MAT .. REV untouched; ISA placed after SNG, before NT — 50 entries)"
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Isaiah are included (66/66)")


if __name__ == "__main__":
    main()
