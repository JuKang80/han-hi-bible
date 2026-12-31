#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build or extend data/books/psa.json (시편 / Psalms) chapter by chapter.

Sources (nineteenth Old Testament book; both verified by hash):
  * Korean   : 성경전서 개역한글판 (1961) — SQLite dataset `krv1961.sqlite`
               (meta.source = crizin/bible-db data/krv/krv_holybible.jsonl)
  * Hebrew   : Westminster Leningrad Codex (WLC 4.20) — Open Scriptures Hebrew Bible
               `openscriptures/morphhb` wlc/Ps.xml (OSIS XML, niqqud + cantillation)
               NOTE: original-language Hebrew text (레닌그라드 사본 기반 원문), NOT a
               translation — so no "번역본" badge (unlike the NT Delitzsch books).

Sequential layout
  * Psalms is a 150-chapter Old Testament book (poetry) added in batches:
    batch 1 = chapters 1..20 (is_partial true), batch 2 = 1..40 (is_partial
    true), batch 3 = 1..60 (is_partial true), batch 4 = 1..80 (is_partial
    true), batch 5 = 1..100 (is_partial true), batch 6 = 1..120 (is_partial
    true), batch 7 = 1..140 (is_partial true), batch 8 = 1..150 (is_partial
    false — Psalms complete, this default). `--upto N` writes chapters 1..N
    into data/books/psa.json and sets book.chapters = N, book.total_chapters =
    150 and book.is_partial = (N < 150). Batch boundaries are defined by
    ALLOWED_UPTO = (20, 40, 60, 80, 100, 120, 140, 150); default --upto 150.
    Earlier chapters already in data/books/psa.json are rebuilt from the same
    pinned sources and must match exactly in JSON content; a mismatch aborts
    the build instead of silently rewriting history. `--upto N` may not shrink
    an existing file (N must be >= existing chapters).
  * Batch 1 (chapters 1..20): 20 chapters, 252 slots (one slot per printed
    개역한글 1961 chapter·verse number; every chapter is contiguous 1..N — no
    「상동」 skips in 1..20), 252 KRV rows and 263 WLC verses mapped onto those
    252 slots.
  * Batch 2 (chapters 21..40, this build): the pinned 개역한글(1961) sqlite has
    351 rows (chapter counts 13, 31, 6, 10, 22, 12, 14, 9, 11, 12, 24, 11, 22,
    22, 28, 12, 40, 22, 13, 17) and WLC Ps.xml has 360 verses (14, 32, 6, 10,
    22, 12, 14, 9, 11, 13, 25, 11, 22, 23, 28, 13, 40, 23, 14, 18). The 351
    slots cover all 360 WLC verses exactly once: 9 chapters have a
    superscription-only WLC verse 1 (21, 22, 30, 31, 34, 36, 38, 39, 40 — slot
    1 = WLC N:1+2, slot v = WLC N:(v+1), 166 he_ref slots), 10 chapters keep
    the superscription inside WLC verse 1 (23, 24, 25, 26, 27, 28, 29, 32, 35,
    37 — 1:1), and chapter 33 has no superscription (1:1). No split WLC verse
    in 21..40. Cumulative 1..40 = 603 slots / 603 KRV rows / 623 WLC verses
    (337 he_ref slots: 171 in 1..20 + 166 in 21..40).
  * Batch 3 (chapters 41..60, this build): the pinned 개역한글(1961) sqlite has
    277 rows (chapter counts 13, 11, 5, 26, 17, 11, 9, 14, 20, 23, 19, 9, 6,
    7, 23, 13, 11, 11, 17, 12) and WLC Ps.xml has 299 verses (14, 12, 5, 27,
    18, 12, 10, 15, 21, 23, 21, 11, 7, 9, 24, 14, 12, 12, 18, 14). The 277
    slots cover all 299 WLC verses exactly once: 14 chapters have a
    superscription-only WLC verse 1 (41, 42, 44, 45, 46, 47, 48, 49, 53, 55,
    56, 57, 58, 59 — slot 1 = WLC N:1+2, slot v = WLC N:(v+1), 202 he_ref
    slots), 4 chapters have the superscription spanning TWO WLC verses (51, 52,
    54, 60 — WLC N:1+N:2 are the title and `KJV:Ps.N.1` starts WLC verse 3;
    slot 1 = WLC N:1+N:2+N:3, slot v (2..N) = WLC N:(v+2), 47 he_ref slots —
    the 3-part merged slot), 1 chapter keeps the superscription inside WLC
    verse 1 (50 — `KJV:Ps.50.1` mid-verse, 1:1), and chapter 43 has no
    superscription (1:1). No split WLC verse in 41..60. Cumulative 1..60 =
    880 slots / 880 KRV rows / 922 WLC verses (586 he_ref slots: 171 in 1..20
    + 166 in 21..40 + 249 in 41..60).
  * Batch 4 (chapters 61..80, this build): the pinned 개역한글(1961) sqlite has
    397 rows (chapter counts 8, 12, 11, 10, 13, 20, 7, 35, 36, 5, 24, 19, 28,
    23, 10, 12, 20, 72, 13, 19) and WLC Ps.xml has 411 verses (9, 13, 12, 11,
    14, 20, 8, 36, 37, 6, 24, 20, 28, 23, 11, 13, 21, 72, 13, 20). The 397
    slots cover all 411 WLC verses exactly once: 13 chapters have a
    superscription-only WLC verse 1 (61, 62, 63, 64, 65, 67, 68, 69, 70, 75,
    76, 77, 80 — slot 1 = WLC N:1+2, slot v = WLC N:(v+1), 198 he_ref slots),
    6 chapters keep the superscription inside WLC verse 1 (66, 72, 73, 74, 78,
    79 — `KJV:Ps.N.1` mid-verse, 1:1), and chapter 71 has no superscription
    (1:1). New pattern: KRV 72:19 prints WLC 72:19 and 72:20 (the closing
    doxology "כָּלּ֥וּ תְפִלּ֑וֹת דָּ֝וִ֗ד בֶּן־יִשָֽׁי׃") as ONE verse (KRV
    72:19 carries the period "." between them) → slot 72:19 = WLC 72:19+72:20
    (`he_ref` "72:19+72:20", MERGED_VERSE_SLOTS), 1 he_ref slot (the other
    slots of ch72 are 1:1). Cumulative 1..80 = 1,277 slots / 1,277 KRV rows /
    1,333 WLC verses (785 he_ref slots: 171 in 1..20 + 166 in 21..40 + 249 in
    41..60 + 199 in 61..80).
  * Batch 5 (chapters 81..100, this build): the pinned 개역한글(1961) sqlite has
    294 rows (chapter counts 16, 8, 18, 12, 13, 17, 7, 18, 52, 17, 16, 13, 5,
    23, 11, 13, 12, 9, 9, 5) and WLC Ps.xml has 303 verses (17, 8, 19, 13, 14,
    17, 7, 19, 53, 17, 16, 16, 5, 23, 11, 13, 12, 9, 9, 5). The 294 slots cover
    all 303 WLC verses exactly once: 6 chapters have a superscription-only WLC
    verse 1 (81, 83, 84, 85, 88, 89 — slot 1 = WLC N:1+2, slot v = WLC
    N:(v+1), 129 he_ref slots), 6 chapters keep the superscription inside WLC
    verse 1 (82, 86, 87, 90, 98, 100 — `KJV:Ps.N.1` mid-verse, 1:1), and 7
    chapters have no superscription or KJV marker (91, 93, 94, 95, 96, 97, 99 —
    1:1). New pattern — Psalm 92: the 개역한글 prints 92:2·92:3 as 「상동」 (no
    sqlite rows; slots are 1, 4..15 = 13) and KRV 92:1 carries KJV 92:1~3 =
    WLC 92:2+92:3+92:4 (WLC 92:1 is the title) → slot 92:1 = WLC
    92:1+92:2+92:3+92:4 (`he_ref` "92:1+92:2+92:3+92:4", 4 sof pasuq,
    MERGED_VERSE_SLOTS, KRV_SKIPPED_VERSE_NUMBERS = {92: (2, 3)}) and slots
    92:4..15 = WLC 92:5..16 (slot v = WLC v+1, LATE_SHIFT_AFTER_SLOT_ONE),
    13 he_ref slots. Cumulative 1..100 = 1,571 slots / 1,571 KRV rows / 1,636
    WLC verses (927 he_ref slots: 171 + 166 + 249 + 199 + 142).
  * Batch 6 (chapters 101..120): the pinned 개역한글(1961) sqlite
    has 567 rows (chapter counts 8, 28, 22, 35, 44, 48, 43, 13, 31, 7, 10, 10,
    9, 8, 18, 19, 2, 29, 176, 7) and WLC Ps.xml has 570 verses (8, 29, 22, 35,
    45, 48, 43, 14, 31, 7, 10, 10, 9, 8, 18, 19, 2, 29, 176, 7). The 567 slots
    cover all 570 WLC verses exactly once: 2 chapters have a superscription-only
    WLC verse 1 (102, 108 — slot 1 = WLC N:1+2, slot v = WLC N:(v+1), 41 he_ref
    slots: 102 = 28, 108 = 13), 5 chapters keep the superscription inside WLC
    verse 1 (101, 103, 109, 110, 120 — `KJV:Ps.N.1` mid-verse, 1:1), and 13
    chapters have no superscription or KJV marker (104, 105, 106, 107, 111,
    112, 113, 114, 115, 116, 117, 118, 119 — 1:1). New pattern — Psalm 105: the
    개역한글 prints 105:6 as 「상동」 (no sqlite row; slots 1..5, 7..45 = 44) and
    KRV 105:5 carries KJV 105:5+6 (the Korean prints the KJV 105:6 clause ahead
    of the KJV 105:5 clause) = WLC 105:5+105:6 → slot 105:5 = WLC 105:5+105:6
    (`he_ref` "105:5+105:6", 2 sof pasuq, MERGED_VERSE_SLOTS,
    KRV_SKIPPED_VERSE_NUMBERS = {105: (6,)}); every other slot of ch105 is 1:1
    with WLC (slot v = WLC v). New marks — reversed nun (U+05C6 ׆,
    x-reversednun <seg>) in WLC 107:20-25 and 107:39 = slots 107:20-25, 107:39
    (7 slots, kept verbatim after the sof pasuq: "׃׆"). No ketiv-only or
    qere-only verse; 8 ketiv/qere verses / 8 pairs (101:5, 102:23 = WLC 102:24,
    105:18, 105:28, 106:45, 119:79, 119:147, 119:161). No selah and no
    parentheses in 101..120 (0 Korean "(셀라)", 0 WLC סֶלָה); 10 comma verses
    (13 commas: 102:21, 103:7, 105:13, 108:2, 111:1, 112:1, 113:1, 116:8,
    116:19, 118:15 — 108:2, 116:8, 116:19 two each); no period, square bracket,
    ellipsis or 낫표. Cumulative 1..120 = 2,138 slots / 2,138 KRV rows / 2,206
    WLC verses (969 he_ref slots: 927 + 42).
  * Batch 7 (chapters 121..140, this build): the pinned 개역한글(1961) sqlite
    has 195 rows (chapter counts 8, 9, 4, 8, 5, 6, 5, 6, 8, 8, 3, 18, 3, 3, 21,
    26, 9, 8, 24, 13) and WLC Ps.xml has 196 verses (8, 9, 4, 8, 5, 6, 5, 6, 8,
    8, 3, 18, 3, 3, 21, 26, 9, 8, 24, 14). The 195 slots cover all 196 WLC verses
    exactly once: 1 chapter has a superscription-only WLC verse 1 (140 — slot 1
    = WLC 140:1+140:2, slot v = WLC 140:(v+1), 13 he_ref slots), 16 chapters
    keep the superscription inside WLC verse 1 (121, 122, 123, 124, 125, 126,
    127, 128, 129, 130, 131, 132, 133, 134, 138, 139 — `KJV:Ps.N.1` mid-verse,
    1:1), and 3 chapters have no superscription or KJV marker (135, 136, 137 —
    1:1). No 「상동」 skip, no split WLC verse, no ketiv-only or qere-only
    verse; 7 ketiv/qere verses / 7 pairs (126:4, 129:3, 139:6, 139:16, 140:9 =
    WLC 140:10, 140:10 = WLC 140:11, 140:12 = WLC 140:13). Selah: 3 Korean "(셀라)" verses = 3 WLC סֶלָה verses (140:3
    = WLC 140:4, 140:5 = WLC 140:6, 140:8 = WLC 140:9 — all parentheses in
    121..140 are "(셀라)"); 1 comma verse (123:2); no period, square bracket,
    ellipsis or 낫표. No reversed nun, puncta, suspended or large/small letter
    in 121..140. Cumulative 1..140 = 2,333 slots / 2,333 KRV rows / 2,402 WLC
    verses (982 he_ref slots: 969 + 13).
  * Batch 8 (chapters 141..150, this build — Psalms complete): the pinned
    개역한글(1961) sqlite has 124 rows (chapter counts 10, 7, 12, 15, 21, 10,
    20, 14, 9, 6) and WLC Ps.xml has 125 verses (10, 8, 12, 15, 21, 10, 20, 14,
    9, 6). The 124 slots cover all 125 WLC verses exactly once: 1 chapter has a
    superscription-only WLC verse 1 (142 — slot 1 = WLC 142:1+142:2, slot v
    (2..7) = WLC 142:(v+1), 7 he_ref slots: 142:1 = "142:1+142:2" … 142:7 =
    "142:8"), 4 chapters keep the superscription inside WLC verse 1 (141, 143,
    144, 145 — `KJV:Ps.N.1` mid-verse, 1:1), and 5 chapters have no
    superscription or KJV marker (146, 147, 148, 149, 150 — 1:1). No 「상동」
    skip, no split WLC verse, no ketiv-only or qere-only verse; 3 ketiv/qere
    verses / 3 pairs (145:6 `וגדולתיך`→`וּגְדוּלָּתְךָ֥`, 147:19
    `דברו`→`דְּבָרָ֣יו`, 148:2 `צבאו`→`צְבָאָֽיו`). Selah: 1 Korean "(셀라)"
    verse = 1 WLC סֶלָה verse (143:6, also the only parenthesis verse in
    141..150); 1 comma verse (149:8); no period, square bracket, ellipsis or
    낫표. No reversed nun, puncta, suspended or large/small letter in
    141..150. Cumulative 1..150 = 2,457 slots / 2,457 KRV rows / 2,527 WLC
    verses (989 he_ref slots: 982 + 7).
  * data/index.json is updated for the PSA entry only; the GEN .. JOB entries
    (first eighteen OT books) and the 27 NT entries (MAT .. REV) are kept
    exactly as they are. PSA is placed after JOB and before the New Testament
    entries so the book list stays in canonical Bible order (46 entries).

Verse alignment (개역한글 1961 chapter·verse numbers are the slot numbers)
  * Psalms has superscriptions (표제 — titles such as "다윗의 시") and WLC
    numbers them differently from 개역한글(1961)/KJV. The 개역한글(1961) sqlite
    carries only the numbered verse text (no title line), so the Korean text
    starts at the first content verse. morphhb marks the KJV/개역한글 verse
    numbering with `<note>KJV:Ps.N.M</note>` markers:
      - 12 chapters (3, 4, 5, 6, 7, 8, 9, 12, 13, 18, 19, 20): WLC verse 1 is the
        superscription alone and the KJV/개역한글 first verse starts at WLC 2
        (the `KJV:Ps.N.1` marker sits at the start of WLC verse 2).
        Korean slot 1 therefore carries WLC N:1 (표제) + WLC N:2 (본문 1절)
        joined with one space (`he_ref` "N:1+N:2"), and slot v (2..N) = WLC
        N:(v+1) (`he_ref` "N:(v+1)"). Every slot of these 12 chapters carries
        he_ref/he_note (171 slots in all).
      - 5 chapters (11, 14, 15, 16, 17): the superscription is attached to WLC
        verse 1 ahead of the KJV verse-1 marker (`KJV:Ps.N.1` mid-verse) — WLC
        verse 1 already contains 표제 + 1절 in one verse, so slot v = WLC v
        (1:1, no he_ref). The 표제 is part of the Hebrew verse text.
      - 3 chapters (1, 2, 10): no superscription — 1:1 (no he_ref).
      - Psalm 13: WLC 13:6 contains KJV 13:5 and KJV 13:6 in one Hebrew verse
        (`KJV:Ps.13.5` at the start of v6, `KJV:Ps.13.6` mid-verse). 개역한글(1961)
        has 6 verses (KJV numbering), so WLC 13:6 is split at the `KJV:Ps.13.6`
        marker: slot 13:5 = first half (no sof pasuq — ends with a word before
        the marker), slot 13:6 = second half (ends with sof pasuq). Both carry
        `he_ref` "13:6" and a split he_note; WLC 13:6 is therefore used by two
        slots (the only such WLC verse in 1..20).
  * Whole-batch source counts: WLC Ps.xml chapters 1..20 = 263 verses, the
    pinned 개역한글(1961) sqlite has 252 rows; the 252 slots cover the 263 WLC
    verses exactly once (11 superscription verses merged into slot 1 of their
    chapter + WLC 13:6 split over slots 13:5/13:6; the remaining 250 slots are
    1:1 whole WLC verses). No 개역한글 omission (ko_omitted none) and no WLC
    omission (he_omitted none).
  * WLC verse texts are kept verbatim (niqqud + cantillation + maqqef U+05BE,
    paseq U+05C0, sof pasuq U+05C3). The OSHB morphological word dividers ("/")
    are removed. There are no paragraph marks (x-pe / x-samekh) in Psalms 1..40,
    no x-suspended / x-large / x-small <seg>, and no reversed nun (U+05C6) in
    1..100 (the whole book has reversed nun in Psalm 107:20-25,39 — batch 6:
    WLC 107:20-25 and 107:39 = slots 107:20-25, 107:39, kept verbatim via
    x-reversednun <seg> as U+05C6 after the sof pasuq "׃׆"). Puncta
    extraordinaria (U+05C4/U+05C5) occur in exactly one verse
    of 1..40: WLC 27:13 = slot 27:13 ("לׅׄוּלֵׅׄ֗אׅׄ" — 3 upper U+05C4 + 3
    lower U+05C5 dots), kept verbatim as in the source.
  * WLC 4.20 Psalms: every verse of chapters 1..20 has an x-sof-pasuq element
    (parsed reading text ends with sof pasuq) — 263/263, no exception. In the
    252 slots the only slot not ending with sof pasuq is 13:5 (first half of
    WLC 13:6, by design).
  * Selah (סֶלָה): WLC has the word in 9 verses of 1..20 — WLC 3:3, 3:5, 3:9,
    4:3, 4:5, 7:6, 9:17, 9:21, 20:4 = slots 3:2, 3:4, 3:8, 4:2, 4:4, 7:5, 9:16,
    9:20, 20:3 — exactly the 9 개역한글(1961) verses that end with "(셀라)".
    Kept verbatim on both sides (no change to the source wording).
  * Ketiv/qere (slot key = 개역한글 chapter:verse; WLC key in parentheses):
    11 verses / 12 pairs — 5:8 (WLC 5:9) הושר→הַיְשַׁ֖ר · 6:3 (WLC 6:4)
    ואת→וְאַתָּ֥ה · 9:12 (WLC 9:13) עניים→עֲנָוִֽים · 9:18 (WLC 9:19)
    ענוים→עֲ֝נִיִּ֗ים · 10:5 דרכו→דְרָכָ֨יו · 10:10 two pairs
    ודכה→יִדְכֶּ֥ה · חלכאים→חֵ֣יל כָּאִֽים · 10:12 עניים→עֲנָוִֽים ·
    11:1 נודו→נ֝֗וּדִי · 17:11 סבבוני→סְבָב֑וּנוּ · 17:14
    וצפינך→וּֽצְפוּנְךָ֮ · 18:50 (WLC 18:51) מגדל→מַגְדִּיל֮.
    The reading text `he` carries the qere; ketiv, qere and he_note stay on the
    verse. No ketiv-only (empty qere) verse and no qere-only verse in 1..20.
  * Ketiv/qere in 21..40 (slot key = 개역한글 chapter:verse; WLC key in
    parentheses): 6 verses / 6 pairs — 21:1 (WLC 21:2, merged title slot)
    יגיל→יָּ֥גֶל · 24:6 דרשו→דֹּרְשָׁ֑יו · 26:2 צרופה→צָרְפָ֖ה ·
    30:3 (WLC 30:4) מיורדי→מִיָּֽרְדִי · 38:20 (WLC 38:21) רדופי→רָֽדְפִי ·
    39:1 (inside the superscription-only WLC 39:1, merged title slot)
    לידיתון→לִֽידוּת֗וּן. Cumulative 1..40: 17 verses / 18 pairs.
  * Selah (סֶלָה) in 21..40: 8 slots — 21:2 (WLC 21:3) · 24:6 · 24:10 ·
    32:4 · 32:5 · 32:7 · 39:5 (WLC 39:6) · 39:11 (WLC 39:12) — exactly the 8
    개역한글(1961) "(셀라)" verses. Cumulative 1..40: 17 verses.
  * <note> elements in WLC 1..20: 195 in all — 176 KJV verse markers
    (`KJV:Ps.N.M`), 12 variant notes (11 ketiv/qere verses, 10:10 two pairs),
    7 editorial notes (n="c" 4 = 1:1 · 4:7 · 5:4 · 11:2, n="1" 2 = 18:38 · 19:7,
    n="v" 1 = 16:10). None of them is verse text (skipped; variant qere goes
    into the reading text at the ketiv's position).
  * Korean texts are kept verbatim from the 1961 edition (동일성유지권 — no
    modernization/editing). Psalms 1..20: parentheses in 9 verses — all
    "(셀라)" (3:2 · 3:4 · 3:8 · 4:2 · 4:4 · 7:5 · 9:16 · 9:20 · 20:3) — commas
    in 3 verses (5:2 · 9:16 · 20:7), no square brackets, no periods, no
    ellipsis and no 낫표. The printed 개역한글 titles are not in the pinned
    sqlite (Korean slots carry no title text — never invented).
  * WLC paseq / maqqef verse counts by slot chapter (parsed reading text):
      paseq  3, 2, 2, 1, 6, 2, 3, 1, 3, 7, 2, 3, 3, 1, 3, 2, 3, 11, 5, 4 = 67 slots (75 marks)
             (chapters 11·14·15·16·17 include the 표제 at the start of WLC v1)
      maqqef 5, 8, 5, 6, 11, 7, 11, 5, 10, 10, 4, 4, 4, 6, 4, 11, 4, 35, 11, 6 = 167 slots (263 marks)
    (WLC numbering has 171 maqqef verses: slot 1 of ch6·7·8·12 joins two WLC
    maqqef verses into one slot — WLC 6:1+6:2, 7:1+7:2, 8:1+8:2, 12:1+12:2.)

  * Batch 2 개역한글(1961) punctuation: parentheses in 8 verses — all
    "(셀라)" (21:2 · 24:6 · 24:10 · 32:4 · 32:5 · 32:7 · 39:5 · 39:11) — commas
    in 4 verses (22:8 · 26:9 · 27:2 · 35:23), no square bracket, no period, no
    ellipsis and no 낫표. Cumulative 1..40: parentheses 17 verses, commas 7.
  * Batch 2 WLC notes: 199 in all — 176 KJV verse markers (KJV:Ps.N.M),
    6 variant notes (the 6 ketiv/qere verses), 17 editorial notes (n="c" 9 =
    21:6 · 22:3 · 22:16 · 24:2 · 25:4 · 29:11 · 33:3 · 40:9 · 40:16, n="1" 6
    = 22:30 · 25:22 · 30:11 · 31:20 · 32:2 · 37:32, n="q" 1 = 21:2, n="4" 1
    = 27:13 punctum note). Cumulative 1..40: 394 = 352 KJV + 18 variant +
    24 editorial.
  * Batch 2 WLC marks by slot chapter (parsed reading text):
      paseq  2, 5, 2, 3, 2, 1, 7, 3, 2, 2, 6, 5, 1, 0, 5, 3, 7, 2, 6, 11 = 75 slots (80 marks)
      maqqef 8, 18, 4, 3, 16, 8, 11, 8, 7, 6, 16, 7, 15, 16, 16, 11, 25, 17, 9, 11 = 232 slots (380 marks)
    (WLC 21..40 has 235 maqqef verses: merged slot 1 of ch30·34·36 joins two
    WLC maqqef verses into one slot — WLC 30:1+30:2, 34:1+34:2, 36:1+36:2.
    Cumulative 1..40: paseq 142 slots / 155 marks · maqqef 399 slots / 643 marks).

Usage (batch 8 — chapters 1..150, is_partial false — Psalms complete):
  python3 scripts/build_psa_data.py \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Ps.xml --upto 150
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
EXPECTED_WLC_PSA_SHA256 = "fe55eef316a65fb0f46d833d526ca2fd722e86ff7339f1a39f0c5b7f9062ced2"

OSIS_NS = {"o": "http://www.bibletechnologies.net/2003/OSIS/namespace"}
WLC_NS = "{http://www.bibletechnologies.net/2003/OSIS/namespace}"

BOOK_CODE = "PSA"
BOOK_SLUG = "psa"
BOOK_NAME = "시편"
BOOK_NAME_EN = "Psalms"
OSIS_BOOK_ID = "Ps"
TOTAL_CHAPTERS = 150
BATCH_CHAPTERS = 150
ALLOWED_UPTO = (20, 40, 60, 80, 100, 120, 140, 150)
EXPECTED_WLC_VERSES = 2527
EXPECTED_KRV_VERSES = 2457
# 개역한글(1961) verse numbers that are not slots: the Korean edition prints
# them «상동» and the pinned sqlite has no row. Psalms 1..80: none. Batch 5:
# chapter 92 prints 92:2·92:3 as «상동» (13 rows: 1, 4..15). Batch 6: chapter
# 105 prints 105:6 as «상동» (44 rows: 1..5, 7..45); KRV 105:5 carries KJV
# 105:5+6 = WLC 105:5+105:6 (MERGED_VERSE_SLOTS), so the slots stay 1:1 with
# WLC for every other verse of the chapter.
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {92: (2, 3), 105: (6,)}
# Verses printed in WLC but absent from the pinned 개역한글(1961) sqlite source.
# Psalms 1..20: none.
EXPECTED_KO_OMITTED: list[tuple[int, int]] = []
# Chapter verse counts for all 150 chapters (WLC Ps.xml, 2527 verses total).
EXPECTED_CHAPTER_VERSE_COUNTS = [
    6, 12, 9, 9, 13, 11, 18, 10, 21, 18,
    7, 9, 6, 7, 5, 11, 15, 51, 15, 10,
    14, 32, 6, 10, 22, 12, 14, 9, 11, 13,
    25, 11, 22, 23, 28, 13, 40, 23, 14, 18,
    14, 12, 5, 27, 18, 12, 10, 15, 21, 23,
    21, 11, 7, 9, 24, 14, 12, 12, 18, 14,
    9, 13, 12, 11, 14, 20, 8, 36, 37, 6,
    24, 20, 28, 23, 11, 13, 21, 72, 13, 20,
    17, 8, 19, 13, 14, 17, 7, 19, 53, 17,
    16, 16, 5, 23, 11, 13, 12, 9, 9, 5,
    8, 29, 22, 35, 45, 48, 43, 14, 31, 7,
    10, 10, 9, 8, 18, 19, 2, 29, 176, 7,
    8, 9, 4, 8, 5, 6, 5, 6, 8, 8,
    3, 18, 3, 3, 21, 26, 9, 8, 24, 14,
    10, 8, 12, 15, 21, 10, 20, 14, 9, 6,
]
# Chapter verse counts for all 150 chapters in 개역한글(1961) numbering
# (the pinned sqlite has 2457 rows; chapters 1..20 = 252).
EXPECTED_KRV_CHAPTER_VERSE_COUNTS = [
    6, 12, 8, 8, 12, 10, 17, 9, 20, 18,
    7, 8, 6, 7, 5, 11, 15, 50, 14, 9,
    13, 31, 6, 10, 22, 12, 14, 9, 11, 12,
    24, 11, 22, 22, 28, 12, 40, 22, 13, 17,
    13, 11, 5, 26, 17, 11, 9, 14, 20, 23,
    19, 9, 6, 7, 23, 13, 11, 11, 17, 12,
    8, 12, 11, 10, 13, 20, 7, 35, 36, 5,
    24, 19, 28, 23, 10, 12, 20, 72, 13, 19,
    16, 8, 18, 12, 13, 17, 7, 18, 52, 17,
    16, 13, 5, 23, 11, 13, 12, 9, 9, 5,
    8, 28, 22, 35, 44, 48, 43, 13, 31, 7,
    10, 10, 9, 8, 18, 19, 2, 29, 176, 7,
    8, 9, 4, 8, 5, 6, 5, 6, 8, 8,
    3, 18, 3, 3, 21, 26, 9, 8, 24, 13,
    10, 7, 12, 15, 21, 10, 20, 14, 9, 6,
]
# Slot counts by 개역한글 chapter·verse number (KRV rows; no ko_omitted slots in
# Psalms). For the loaded batch 1..20 the 252 slots equal the 252 KRV rows.
EXPECTED_SLOT_CHAPTER_VERSE_COUNTS = EXPECTED_KRV_CHAPTER_VERSE_COUNTS

# WLC 4.20 Ps.xml verses (whole book) that do not end with sof pasuq in the
# source. Psalms 1..20: none (263/263 verses end with x-sof-pasuq). The whole
# book's only exceptions (Ps 107:20-25, 39) end with sof pasuq followed by a
# reversed nun (U+05C6) and therefore still pass `ends_with_sof_pasuq`.
EXPECTED_NO_SOF_PASUQ_FULL: list[tuple[int, int]] = []


def slot_verse_numbers(ch: int) -> list[int]:
    """Slot verse numbers of a 개역한글 chapter (printed numbers; skips «상동»)."""
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# Versification (slot → WLC parts):
#   * 21 chapters (1..20: 3,4,5,6,7,8,9,12,13,18,19,20 · 21..40: 21,22,30,31,
#     34,36,38,39,40): WLC verse 1 is the superscription alone (표제) and
#     KJV/개역한글 verse 1 begins at WLC verse 2 (morphhb `<note>KJV:Ps.N.1</note>`
#     sits at the start of WLC verse 2). slot 1 = WLC N:1 (표제) + WLC N:2
#     (본문 1절); slot v (2..N) = WLC N:(v+1).
#   * 15 chapters (1..20: 11,14,15,16,17 · 21..40: 23,24,25,26,27,28,29,32,35,37):
#     superscription is inside WLC verse 1 ahead of the KJV verse-1 marker
#     (`KJV:Ps.N.1` mid-verse) → 1:1 (slot v = WLC v).
#   * 4 chapters (1,2,10,33): no superscription → 1:1.
#   * Psalm 13: WLC 13:6 contains KJV 13:5 and KJV 13:6 in one verse
#     (`KJV:Ps.13.5` at the start of v6, `KJV:Ps.13.6` mid-verse) — split at
#     the KJV 13.6 marker: slot 13:5 = first half, slot 13:6 = second half.
SUPERSCRIPTION_SEPARATE_CHAPTERS = (
    3, 4, 5, 6, 7, 8, 9, 12, 13, 18, 19, 20,
    21, 22, 30, 31, 34, 36, 38, 39, 40,
    41, 42, 44, 45, 46, 47, 48, 49, 53, 55, 56, 57, 58, 59,
    61, 62, 63, 64, 65, 67, 68, 69, 70, 75, 76, 77, 80,
    81, 83, 84, 85, 88, 89,
    102, 108,
    140,
    142,
)
# Chapters whose WLC superscription spans TWO WLC verses (WLC N:1 and WLC N:2
# are the title; `KJV:Ps.N.1` starts WLC verse 3): slot 1 = WLC N:1+N:2+N:3
# (3-part merged slot, he_ref "N:1+N:2+N:3"), slot v (2..N) = WLC N:(v+2).
SUPERSCRIPTION_THREE_PART_CHAPTERS = (51, 52, 54, 60)
# slot → (WLC chapter, WLC verse, which half) for the split of WLC 13:6.
SPLIT_SLOTS: dict[tuple[int, int], tuple[int, int, str]] = {
    (13, 5): (13, 6, "first"),
    (13, 6): (13, 6, "second"),
}
# Special slot → WLC parts override: KRV 72:19 prints WLC 72:19 and WLC 72:20
# (the closing doxology "כָּלּ֥וּ תְפִלּ֑וֹת דָּ֝וִ֗ד בֶּן־יִשָֽׁי׃") as ONE verse (KRV 72:19 has
# the period "." between them): slot 72:19 = WLC 72:19+72:20 (he_ref
# "72:19+72:20"). Chapter 72 keeps its superscription inside WLC 72:1 (1:1 for
# slots 1..18), so the other slots of ch72 are plain 1:1.
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    (72, 19): ((72, 19), (72, 20)),
    # New in batch 5 — Psalm 92: the 개역한글 prints 92:2·92:3 as «상동» (no
    # sqlite rows) and its 92:1 carries KJV 92:1~3 = WLC 92:2+92:3+92:4 (WLC
    # 92:1 is the title מִזְמ֥וֹר שִׁ֗יר לְי֣וֹם הַשַּׁבָּֽת׃). So slot 92:1 = WLC
    # 92:1+92:2+92:3+92:4 (4-part merged slot, he_ref "92:1+92:2+92:3+92:4",
    # 4 sof pasuq) and slots 92:4..15 = WLC 92:5..16 (see
    # LATE_SHIFT_AFTER_SLOT_ONE).
    (92, 1): ((92, 1), (92, 2), (92, 3), (92, 4)),
    # Batch 6 — Psalm 105: the 개역한글 prints 105:6 as «상동» (no sqlite row;
    # slots 1..5, 7..45 = 44) and KRV 105:5 carries KJV 105:5+6 = WLC
    # 105:5+105:6 ("그 종 아브라함의 후손 곧 택하신 야곱의 자손 너희는 …").
    # WLC 105:6 is the one verse without its own slot; all other slots of ch105
    # are 1:1 with WLC (slot v = WLC v).
    (105, 5): ((105, 5), (105, 6)),
}
# Chapters whose slots after slot 1 sit N WLC verses later (slot v = WLC
# v+N): Psalm 92 skips printed numbers 2·3 («상동»), so slot 4 = WLC 92:5 …
# slot 15 = WLC 92:16. Slot 1 is handled by MERGED_VERSE_SLOTS above.
LATE_SHIFT_AFTER_SLOT_ONE: dict[int, int] = {92: 1}


def wlc_parts_for(ch: int, v: int) -> tuple:
    """Map a 개역한글 1961 chapter:verse slot to its WLC 4.20 part(s).

    A part is (chapter, verse) for a whole WLC verse, or (chapter, verse,
    "first"/"second") for the two halves of WLC 13:6 (split over slots 13:5
    and 13:6).
    """
    if ch > TOTAL_CHAPTERS:
        fail(f"chapter {ch} is outside Psalms (chapters 1..{TOTAL_CHAPTERS})")
    if ch > BATCH_CHAPTERS:
        fail(f"chapters {BATCH_CHAPTERS + 1}..{TOTAL_CHAPTERS} are not mapped yet (later batch)")
    if (ch, v) in SPLIT_SLOTS:
        return (SPLIT_SLOTS[(ch, v)],)
    if (ch, v) in MERGED_VERSE_SLOTS:
        return MERGED_VERSE_SLOTS[(ch, v)]
    if ch in LATE_SHIFT_AFTER_SLOT_ONE:
        return ((ch, v + LATE_SHIFT_AFTER_SLOT_ONE[ch]),)
    if ch in SUPERSCRIPTION_THREE_PART_CHAPTERS:
        if v == 1:
            return ((ch, 1), (ch, 2), (ch, 3))
        return ((ch, v + 2),)
    if ch in SUPERSCRIPTION_SEPARATE_CHAPTERS:
        if v == 1:
            return ((ch, 1), (ch, 2))
        return ((ch, v + 1),)
    return ((ch, v),)


def wlc_ref_label(parts: tuple) -> str:
    """he_ref string for a verse mapping: '3:3' or '3:1+3:2' (joined)."""
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# WLC verse (2-tuple) → slots that use it (a split WLC verse maps to two slots).
WLC_TO_SLOTS: dict[tuple[int, int], list[tuple[int, int]]] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        for _p in wlc_parts_for(_ch, _v):
            _ref = (_p[0], _p[1])
            _slot = (_ch, _v)
            if _slot not in WLC_TO_SLOTS.setdefault(_ref, []):
                WLC_TO_SLOTS[_ref].append(_slot)

# Verse-number differences: all slots of the 21 chapters whose WLC verse 1 is a
# superscription-only verse (337 slots in 1..40: 171 in 1..20 + 166 in 21..40),
# incl. the split 13:5/13:6.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere pairs in Psalms 1..20 (slot key = 개역한글 chapter:verse; WLC key
# in parentheses): 11 verses / 12 pairs (10:10 has two pairs).
EXPECTED_QERE: dict[tuple[int, int], list[tuple[str, str]]] = {
    (5, 8): [("הושר", "הַיְשַׁ֖ר")],            # WLC 5:9
    (6, 3): [("ואת", "וְאַתָּ֥ה")],              # WLC 6:4
    (9, 12): [("עניים", "עֲנָוִֽים")],            # WLC 9:13
    (9, 18): [("ענוים", "עֲ֝נִיִּ֗ים")],           # WLC 9:19
    (10, 5): [("דרכו", "דְרָכָ֨יו")],
    (10, 10): [("ודכה", "יִדְכֶּ֥ה"), ("חלכאים", "חֵ֣יל כָּאִֽים")],
    (10, 12): [("עניים", "עֲנָוִֽים")],
    (11, 1): [("נודו", "נ֝֗וּדִי")],
    (17, 11): [("סבבוני", "סְבָב֑וּנוּ")],
    (17, 14): [("וצפינך", "וּֽצְפוּנְךָ֮")],
    (18, 50): [("מגדל", "מַגְדִּיל֮")],           # WLC 18:51
    # --- batch 2 (21..40): 6 verses / 6 pairs ---
    (21, 1): [("יגיל", "יָּ֥גֶל")],               # WLC 21:2 (merged title slot)
    (24, 6): [("דרשו", "דֹּרְשָׁ֑יו")],            # WLC 24:6
    (26, 2): [("צרופה", "צָרְפָ֖ה")],              # WLC 26:2
    (30, 3): [("מיורדי", "מִיָּֽרְדִי")],          # WLC 30:4
    (38, 20): [("רדופי", "רָֽדְפִי")],            # WLC 38:21
    (39, 1): [("לידיתון", "לִֽידוּת֗וּן")],         # WLC 39:1 (merged title slot, inside 표제)
    # --- batch 3 (41..60): 11 verses / 11 pairs ---
    (41, 2): [("יאשר", "וְאֻשַּׁ֣ר")],              # WLC 41:3
    (42, 8): [("שירה", "שִׁיר֣וֹ")],               # WLC 42:9
    (49, 14): [("וצירם", "וְ֭צוּרָם")],             # WLC 49:15
    (51, 2): [("הרבה", "הֶ֭רֶב")],                 # WLC 51:4 (3-part merged chapter: slot 2 = WLC 51:4)
    (54, 5): [("ישוב", "יָשִׁ֣יב")],               # WLC 54:7 (3-part merged chapter: slot 5 = WLC 54:7)
    (55, 15): [("ישימות", "יַשִּׁ֤י מָ֨וֶת׀")],      # WLC 55:16
    (56, 6): [("יצפינו", "יִצְפּ֗וֹנוּ")],           # WLC 56:7
    (58, 7): [("חצו", "חִ֝צָּ֗יו")],               # WLC 58:8
    (59, 10): [("חסדו", "חַסְדִּ֣י")],              # WLC 59:11
    (59, 15): [("ינועון", "יְנִיע֣וּן")],           # WLC 59:16
    (60, 5): [("ועננו", "וַעֲנֵֽנִי")],             # WLC 60:7 (3-part merged chapter: slot 5 = WLC 60:7)
    # --- batch 5 (81..100): 6 verses / 6 pairs ---
    (85, 1): [("שבות", "שְׁבִ֣ית")],              # WLC 85:2 (merged title slot 85:1 = WLC 85:1+85:2)
    (89, 17): [("תרים", "תָּר֥וּם")],              # WLC 89:18
    (89, 28): [("אשמור", "אֶשְׁמָר")],             # WLC 89:29
    (90, 8): [("שת", "שַׁתָּ֣ה")],                # WLC 90:8 (title inside WLC 90:1 → 1:1)
    (92, 15): [("עלתה", "עַוְלָ֥תָה")],            # WLC 92:16 (slot 92:15 = WLC 92:16 on the shifted ch92)
    (100, 3): [("ולא", "וְל֣וֹ")],                # WLC 100:3 (title inside WLC 100:1 → 1:1)
    # --- batch 4 (61..80): 13 verses / 15 pairs (71:20 and 73:2 have two pairs each) ---
    (66, 7): [("ירימו", "יָר֖וּמוּ")],              # WLC 66:7
    (71, 12): [("חישה", "חֽוּשָׁה")],               # WLC 71:12
    (71, 20): [("הראיתנו", "הִרְאִיתַ֨נִי"), ("תחיינו", "תְּחַיֵּ֑ינִי")],  # WLC 71:20
    (72, 17): [("ינין", "יִנּ֪וֹן")],               # WLC 72:17
    (73, 2): [("נטוי", "נָטָ֣יוּ"), ("שפכה", "שֻׁפְּכ֥וּ")],  # WLC 73:2
    (73, 10): [("ישיב", "יָשׁ֣וּב")],              # WLC 73:10
    (73, 16): [("היא", "ה֣וּא")],                  # WLC 73:16
    (74, 6): [("ועת", "וְ֭עַתָּה")],                # WLC 74:6
    (74, 11): [("חוקך", "חֵֽיקְךָ֣")],              # WLC 74:11
    (77, 1): [("ידיתון", "יְדוּת֗וּן")],             # WLC 77:1 (title slot 77:1 = WLC 77:1+77:2)
    (77, 11): [("אזכיר", "אֶזְכּ֥וֹר")],            # WLC 77:12
    (77, 19): [("ושביליך", "וּֽ֭שְׁבִֽילְךָ")],         # WLC 77:20
    (79, 10): [("בגיים", "בַּגּוֹיִ֣ם")],            # WLC 79:10
    # --- batch 6 (101..120): 8 verses / 8 pairs ---
    (101, 5): [("מלושני", "מְלָשְׁנִ֬י")],           # WLC 101:5 (title inside WLC 101:1 → 1:1)
    (102, 23): [("כחו", "כֹּחִ֗י")],                # WLC 102:24 (slot 102:23 = WLC 102:24, shifted ch102)
    (105, 18): [("רגליו", "רַגְל֑וֹ")],              # WLC 105:18 (ch105: slot v = WLC v)
    (105, 28): [("דברוו", "דְּבָרֽוֹ")],             # WLC 105:28
    (106, 45): [("חסדו", "חֲסָדָֽיו")],              # WLC 106:45
    (119, 79): [("וידעו", "וְ֝יֹדְעֵ֗י")],           # WLC 119:79
    (119, 147): [("לדבריך", "לִדְבָרְךָ֥")],          # WLC 119:147
    (119, 161): [("ומדבריך", "וּ֝מִדְּבָרְךָ֗")],       # WLC 119:161
    # --- batch 7 (121..140): 7 verses / 7 pairs ---
    (126, 4): [("שבותנו", "שְׁבִיתֵ֑נוּ")],           # WLC 126:4 (title inside WLC 126:1 → 1:1)
    (129, 3): [("למענותם", "לְמַעֲנִיתָֽם")],         # WLC 129:3 (title inside WLC 129:1 → 1:1)
    (139, 6): [("פלאיה", "פְּלִ֣יאָֽה")],           # WLC 139:6 (title inside WLC 139:1 → 1:1)
    (139, 16): [("ולא", "וְל֖וֹ")],                # WLC 139:16
    (140, 9): [("יכסומו", "יְכַסֵּֽמוֹ")],            # WLC 140:10 (ch140: slot v = WLC v+1)
    (140, 10): [("ימיטו", "יִמּ֥וֹטוּ")],            # WLC 140:11
    (140, 12): [("ידעת", "יָדַ֗עְתִּי")],            # WLC 140:13
    # --- batch 8 (141..150): 3 verses / 3 pairs ---
    (145, 6): [("וגדולתיך", "וּגְדוּלָּתְךָ֥")],         # WLC 145:6 (title inside WLC 145:1 → 1:1)
    (147, 19): [("דברו", "דְּבָרָ֣יו")],             # WLC 147:19
    (148, 2): [("צבאו", "צְבָאָֽיו")],              # WLC 148:2
}
# Verses with a ketiv word but an empty qere reading (ketiv stays in `he`):
# none in Psalms 1..80.
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
# Verses with a qere reading and no ketiv word (variant note only): none in 1..80.
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KETIV_ONLY_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) 표기 없음 — 본문 칸에는 쓰인 말(케티브)을 그대로 실었습니다."

KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
QERE_NOTE_TEMPLATE = "케티브/케레: 쓰인 말(케티브) {ketiv} · 읽는 말(케레) {qere} — 본문 칸에는 읽는 말(케레)을 실었습니다."
VERSE_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_ref} 절 본문을 실었습니다."
MERGED_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — 히브리어 본문 칸에는 WLC {wlc_list} 절 본문을 이어 실었습니다."
SPLIT_REF_NOTE_TEMPLATE = "절 번호 차이: 개역한글 {ko_ref} = 히브리어 WLC {wlc_ref} — WLC {wlc_ref} 한 절을 개역한글(1961)의 절 구분에 따라 두 절로 나누어 실었습니다({part})."
SPLIT_PART_LABELS = {"first": "앞부분", "second": "뒷부분"}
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


def parse_wlc_verse(v_el):
    """Return (reading text, ketiv/qere pairs, ketiv-only list, KJV-marked parts).

    * word text: keep letters/niqqud/cantillation, drop OSHB "/" morpheme dividers
    * x-maqqef: attach U+05BE (no space before or after)
    * x-sof-pasuq: attach U+05C3 (no space before)
    * x-paseq: U+05C0 surrounded by spaces
    * x-reversednun: attach U+05C6
    * x-pe / x-samekh: paragraph markers, not verse text — skipped
    * a <seg subType="x-ketiv"> (a maqqef between ketiv words) belongs to the
      ketiv word being read, not to the reading text — skipped (none in 1..20)
    * note type="variant" / rdg type="x-qere": the qere reading is placed at
      the ketiv's position in the reading text; the ketiv stays in `ketiv`
    * consecutive x-ketiv words belong to the single following qere reading
      and are kept joined with a space in `ketiv`
    * <note>KJV:Ps.N.M</note> markers (KJV verse numbering) are not verse
      text, but they also split the verse text into `parts`: a marker after
      some text starts a new part (psalm superscription before KJV verse 1 in
      ch11/14/15/16/17; KJV 13:6 inside WLC 13:6). A marker at the start of
      the verse creates no leading empty part.
    * other <note> elements (editorial notes n="1"/"c"/"v"/...) are not verse
      text — skipped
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
                continue  # a maqqef between ketiv words belongs to the ketiv, not the reading text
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
                    # Empty qere reading — the ketiv word stays in the reading
                    # text as written and is recorded as ketiv-only (no `qere`).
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
                # KJV verse marker: starts a new part when the current part has
                # text (superscription / KJV verse split inside a WLC verse).
                if "".join(el.itertext()).strip().startswith("KJV:"):
                    if "".join(out):
                        flush_part()
                        after_maqqef = False
                # editorial notes (n="1"/"c"/"v"/...) are not verse text — skipped
        else:
            fail(f"unexpected WLC element <{tag}> in {ref}")
    flush_part()
    if not parts:
        fail(f"empty WLC verse text in {ref}")
    text = " ".join(parts)
    if pending_ketivs:
        fail(f"ketiv without qere ({pending_ketivs}) in {ref}")
    return text, pairs, ketiv_only, parts


def load_wlc(wlc_path: str, upto: int):
    if not os.path.isfile(wlc_path):
        fail(f"WLC Ps.xml not found: {wlc_path}")
    digest = sha256_file(wlc_path)
    if digest != EXPECTED_WLC_PSA_SHA256:
        fail(
            "WLC Ps.xml SHA-256 mismatch: "
            f"got {digest}, expected {EXPECTED_WLC_PSA_SHA256} (commit {EXPECTED_WLC_COMMIT})"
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
    notes_total = 0
    kjv_notes = 0
    variant_notes = 0
    editorial_notes = 0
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
            if len(parts) > 1:
                split_parts[(ch_num, verse_num)] = parts
            for n in list(v_el):
                if ch_num <= upto and n.tag.split("}")[-1] == "note":
                    notes_total += 1
                    if n.attrib.get("type") == "variant":
                        variant_notes += 1
                    elif "".join(n.itertext()).strip().startswith("KJV:"):
                        kjv_notes += 1
                    else:
                        editorial_notes += 1
            if pairs:
                qere_seen[(ch_num, verse_num)] = pairs
            if ketiv_only:
                ketiv_only_seen[(ch_num, verse_num)] = " ".join(ketiv_only)
            if not pairs and not ketiv_only and v_el.find(".//o:note[@type='variant']", OSIS_NS) is not None:
                qere_only_seen.append((ch_num, verse_num))
    # The parts map (split at KJV markers) is used for two things:
    #  - the 21 chapters where the superscription sits ahead of KJV verse 1 in
    #    WLC v1 (1..20: 11,14,15,16,17 · 21..40: 23,24,25,26,27,28,29,32,35,37 ·
    #    61..80: 66,72,73,74,78,79): the reading text is 표제 + " " + 1절
    #  - WLC 13:6 : part 0 = KJV 13:5, part 1 = KJV 13:6
    expected_split = {(ch, 1) for ch in (11, 14, 15, 16, 17, 23, 24, 25, 26, 27,
                                          28, 29, 32, 35, 37,
                                          66, 72, 73, 74, 78, 79,
                                          82, 86, 87, 90, 98, 100,
                                          101, 103, 109, 110, 120,
                                          121, 122, 123, 124, 125, 126, 127, 128,
                                          129, 130, 131, 132, 133, 134, 138, 139,
                                          141, 143, 144, 145)} | {(13, 6), (50, 1)}
    seen_split = {k for k in split_parts if k[0] <= BATCH_CHAPTERS}
    if seen_split != expected_split:
        fail(f"unexpected KJV-marker split verses: {sorted(seen_split)} (expected {sorted(expected_split)})")
    if len(split_parts.get((13, 6), [])) != 2:
        fail("WLC 13:6 must split into exactly two parts at the KJV 13.6 marker")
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
    return verses, digest, qere_seen, ketiv_only_seen, split_parts, {
        "notes_total": notes_total, "kjv_notes": kjv_notes,
        "variant_notes": variant_notes, "editorial_notes": editorial_notes,
    }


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
        slot_nums = slot_verse_numbers(ch)
        omitted_ch = sorted(v for (c, v) in EXPECTED_KO_OMITTED if c == ch)
        expected_krv_nums = [v for v in slot_nums if v not in omitted_ch]
        if len(expected_krv_nums) != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]:
            fail(
                f"chapter {ch} slot count {slot_n} minus omissions does not match KRV count "
                f"{EXPECTED_KRV_CHAPTER_VERSE_COUNTS[ch - 1]}"
            )
        ch_krv = krv_by_ch.get(ch, [])
        if ch_krv != expected_krv_nums:
            fail(f"KRV chapter {ch} verse numbers do not match slot expectations: {ch_krv[:5]}...")

        verses = []
        for v in slot_nums:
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
        # PSA is the last OT book added so far, so it lands after JOB and before NT.
        pos = next((i for i, b in enumerate(books) if b.get("testament") == "NT"), len(books))
        books.insert(pos, entry)
    write_json(index_path, index)


def write_json(path: str, payload: dict) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")


def main() -> None:
    ap = argparse.ArgumentParser(description="Build/extend Psalms KRV 1961 × WLC JSON data")
    ap.add_argument("--krv", required=True, help="path to krv1961.sqlite")
    ap.add_argument("--wlc", required=True, help="path to openscriptures/morphhb wlc/Ps.xml")
    ap.add_argument("--upto", type=int, default=BATCH_CHAPTERS, help="build chapters 1..N (default 150 — batch 8 of Psalms, complete; allowed: 20, 40, 60, 80, 100, 120, 140, 150)")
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
    print(
        f"OK: {args.index} (PSA entry only; GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB and the 27 NT entries MAT .. REV untouched; PSA placed after JOB, before NT)"
    )
    print(
        f"WLC notes 1..{args.upto}: total {{notes_total}} (KJV markers {{kjv_notes}} · variant {{variant_notes}} · editorial {{editorial_notes}})".format(**note_stats)
    )
    if args.upto < TOTAL_CHAPTERS:
        print(f"NEXT: add chapters {args.upto + 1}.. with a later batch build")
    else:
        print("DONE: all chapters of Psalms are included (150/150)")


if __name__ == "__main__":
    main()
