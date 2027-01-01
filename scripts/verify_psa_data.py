#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Integrity audit for the Psalms sequential data (data/books/psa.json).

Loaded state: chapters 1..150 — batch 8 of Psalms (is_partial false,
total_chapters 150 — Psalms complete, 2,457 slots, 2,457 KRV rows, 2,527 WLC
verses mapped onto the 2,457 slots: 1..20 = 252 slots / 263 WLC verses, 21..40
= 351 slots / 360 WLC verses, 41..60 = 277 slots / 299 WLC verses, 61..80 =
397 slots / 411 WLC verses, 81..100 = 294 slots / 303 WLC verses, 101..120 =
567 slots / 570 WLC verses, 121..140 = 195 slots / 196 WLC verses,
141..150 = 124 slots / 125 WLC verses). This file audits the loaded
1..N state (currently N = 150).

Batch 5 (81..100) specifics:
  * 6 chapters have a superscription-only WLC verse 1 (81·83·84·85·88·89):
    slot 1 = WLC N:1+2, slot v = WLC N:(v+1) — 129 he_ref slots.
  * 6 chapters keep the superscription inside WLC verse 1 (82·86·87·90·98·100
    — `KJV:Ps.N.1` mid-verse): 1:1, no he_ref.
  * 7 chapters have no superscription or KJV marker (91·93·94·95·96·97·99):
    1:1, no he_ref.
  * New pattern — Psalm 92: the 개역한글 prints 92:2·92:3 as 「상동」 (no sqlite
    rows; slots are 1, 4..15 = 13). KRV 92:1 carries KJV 92:1~3 = WLC
    92:2+92:3+92:4 (+ WLC 92:1 title) → slot 92:1 = WLC 92:1+92:2+92:3+92:4
    (he_ref "92:1+92:2+92:3+92:4", 4 sof pasuq, MERGED_VERSE_SLOTS) and slots
    92:4..15 = WLC 92:5..16 (slot v = WLC v+1, LATE_SHIFT_AFTER_SLOT_ONE).
    All 13 slots carry he_ref.
  * 81..100 he_ref = 142 (129 + 13) → cumulative 1..100 = 927 (785 + 142);
    he_note = 947 (927 + 20 ketiv/qere-only slots: 18 in 1..80 + 90:8, 100:3).
  * ketiv/qere 6 verses / 6 pairs — 85:1 (WLC 85:2, inside merged title slot),
    89:17 (WLC 89:18) תרים→תָּר֥וּם, 89:28 (WLC 89:29) אשמור→אֶשְׁמָר,
    90:8 שת→שַׁתָּ֣ה, 92:15 (WLC 92:16) עלתה→עַוְלָ֥תָה, 100:3 ולא→וְל֣וֹ.
    Cumulative 1..100: 47 verses / 50 pairs.
  * selah 14 Korean "(셀라)" verses = 14 WLC סֶלָה slots (no mismatch) → cumulative
    66 Korean / 67 WLC (the extra is slot 68:19 = WLC 68:20).
  * punctuation 81..100: parentheses 14 (all selah) · commas 9 verses (10
    commas; 84:3 has two) · no period, square bracket, ellipsis or 낫표.
  * WLC marks 81..100: paseq 55 slots / 60 marks · maqqef 185 slots / 281 marks
    (WLC 81..100 has 187 maqqef verses — merged slot 1 of ch84·88 joins two).
  * WLC notes 81..100: 162 = 150 KJV markers + 6 variant + 6 editorial (n="c"
    4 = 94:9·94:13·97:10·97:11, n="1" 2 = 89:7·89:41) → cumulative 1..100: 1050
    = 956 + 50 + 44. KJV-marker splits 81..100: 82:1·86:1·87:1·90:1·98:1·100:1
    (29 in 1..100).

Batch 6 (101..120) specifics:
  * 2 chapters have a superscription-only WLC verse 1 (102·108): slot 1 =
    WLC N:1+2, slot v = WLC N:(v+1) — 41 he_ref slots (102 = 28, 108 = 13).
  * 5 chapters keep the superscription inside WLC verse 1 (101·103·109·110·
    120 — `KJV:Ps.N.1` mid-verse): 1:1, no he_ref.
  * 13 chapters have no superscription or KJV marker (104·105·106·107·111·
    112·113·114·115·116·117·118·119): 1:1, no he_ref.
  * New pattern — Psalm 105: the 개역한글 prints 105:6 as 「상동」 (no sqlite
    row; slots 1..5, 7..45 = 44). KRV 105:5 carries KJV 105:5+6 = WLC
    105:5+105:6 → slot 105:5 = WLC 105:5+105:6 (he_ref "105:5+105:6", 2 sof
    pasuq, MERGED_VERSE_SLOTS); all other slots of ch105 are 1:1 (slot v =
    WLC v).
  * 101..120 he_ref = 42 (41 + 1) → cumulative 1..120 = 969 (927 + 42);
    he_note = 996 (969 + 27 ketiv/qere-only slots: 20 in 1..100 + 101:5,
    105:18, 105:28, 106:45, 119:79, 119:147, 119:161).
  * ketiv/qere 8 verses / 8 pairs — 101:5, 102:23 (WLC 102:24, shifted ch102),
    105:18, 105:28, 106:45, 119:79, 119:147, 119:161 (pairs in EXPECTED_QERE).
    Cumulative 1..120: 55 verses / 58 pairs. No ketiv-only / qere-only verse.
  * reversed nun (U+05C6 ׆, x-reversednun <seg>) — new in batch 6: WLC
    107:20-25 and 107:39 = slots 107:20-25, 107:39 (7 slots, kept verbatim
    after the sof pasuq "׃׆").
  * selah 0 in 101..120 (0 Korean "(셀라)", 0 WLC סֶלָה) → cumulative 66 Korean /
    67 WLC unchanged.
  * punctuation 101..120: parentheses 0 · commas 10 verses (13 commas: 102:21,
    103:7, 105:13, 108:2, 111:1, 112:1, 113:1, 116:8, 116:19, 118:15 — 108:2,
    116:8, 116:19 two each) · no period, square bracket, ellipsis or 낫표.
  * WLC marks 101..120: paseq 57 slots / 58 marks · maqqef 335 slots / 481 marks.
  * WLC notes 101..120: 71 = 46 KJV markers + 8 variant + 17 editorial (n="8"
    7 = 107:20-25·107:39, n="c" 7 = 105:2·106:39·109:12·109:19·110:3·111:10·
    112:4, n="1" 2 = 105:28·119:87, exegesis 1 = 106:1) → cumulative 1..120:
    1121 = 1002 + 58 + 61. KJV-marker splits 101..120: 101:1·103:1·109:1·
    110:1·120:1 (34 in 1..120).

Batch 7 (121..140) specifics:
  * 1 chapter has a superscription-only WLC verse 1 (140): slot 1 =
    WLC 140:1+140:2, slot v = WLC 140:(v+1) — 13 he_ref slots (all slots).
  * 16 chapters keep the superscription inside WLC verse 1 (121·122·123·124·
    125·126·127·128·129·130·131·132·133·134·138·139 — `KJV:Ps.N.1` mid-verse):
    1:1, no he_ref.
  * 3 chapters have no superscription or KJV marker (135·136·137): 1:1, no
    he_ref.
  * No 「상동」 skip, no split WLC verse, no ketiv-only / qere-only verse;
    7 ketiv/qere verses / 7 pairs — 126:4, 129:3, 139:6, 139:16, 140:9
    (= WLC 140:10), 140:10 (= WLC 140:11), 140:12 (= WLC 140:13) → cumulative
    1..140: 62 verses / 65 pairs.
  * selah 3 in 121..140: Korean "(셀라)" 140:3·140:5·140:8 = WLC סֶלָה
    140:4·140:6·140:9 (slots 140:3·140:5·140:8; no mismatch) → cumulative 69
    Korean / 70 WLC (the extra is slot 68:19 = WLC 68:20).
  * punctuation 121..140: parentheses 3 (all selah) · commas 1 verse (123:2) ·
    no period, square bracket, ellipsis or 낫표.
  * WLC marks 121..140: paseq 28 slots / 32 marks · maqqef 120 slots / 194
    marks · no reversed nun, puncta, suspended or large/small letter.
  * WLC notes 121..140: 41 = 29 KJV markers + 7 variant + 5 editorial (n="c"
    2 = 126:6·138:7, n="q" 1 = 123:4, n="1" 1 = 124:4, n="k" 1 = 140:10) →
    cumulative 1..140: 1162 = 1031 + 65 + 66. KJV-marker splits 121..140:
    121:1·122:1·123:1·124:1·125:1·126:1·127:1·128:1·129:1·130:1·131:1·132:1·
    133:1·134:1·138:1·139:1 (50 in 1..140).
  * 121..140 he_ref = 13 → cumulative 1..140 = 982; he_note = 1013
    (982 + 31 ketiv/qere-only slots: 27 in 1..120 + 126:4, 129:3, 139:6,
    139:16).

Batch 8 (141..150) specifics — Psalms complete:
  * 1 chapter has a superscription-only WLC verse 1 (142): slot 1 =
    WLC 142:1+142:2, slot v (2..7) = WLC 142:(v+1) — 7 he_ref slots (all slots:
    142:1 "142:1+142:2" … 142:7 "142:8").
  * 4 chapters keep the superscription inside WLC verse 1 (141·143·144·145 —
    `KJV:Ps.N.1` mid-verse): 1:1, no he_ref.
  * 5 chapters have no superscription or KJV marker (146·147·148·149·150):
    1:1, no he_ref.
  * No 「상동」 skip, no split WLC verse, no ketiv-only / qere-only verse;
    3 ketiv/qere verses / 3 pairs — 145:6 וגדולתיך→וּגְדוּלָּתְךָ֥, 147:19
    דברו→דְּבָרָ֣יו, 148:2 צבאו→צְבָאָֽיו → cumulative 1..150: 65 verses /
    68 pairs.
  * selah 1 in 141..150: Korean "(셀라)" 143:6 = WLC סֶלָה 143:6 (slot 143:6;
    no mismatch) → cumulative 70 Korean / 71 WLC (the extra is slot 68:19 =
    WLC 68:20).
  * punctuation 141..150: parentheses 1 (143:6, selah) · commas 1 verse
    (149:8) · no period, square bracket, ellipsis or 낫표.
  * WLC marks 141..150: paseq 35 slots / 37 marks · maqqef 82 slots / 132
    marks · no reversed nun, puncta, suspended or large/small letter.
  * WLC notes 141..150: 14 = 11 KJV markers + 3 variant + 0 editorial →
    cumulative 1..150: 1176 = 1042 + 68 + 66. KJV-marker splits 141..150:
    141:1·143:1·144:1·145:1 (54 in 1..150).
  * 141..150 he_ref = 7 → cumulative 1..150 = 989; he_note = 1023
    (989 + 34 ketiv/qere-only slots: 31 in 1..140 + 145:6, 147:19, 148:2).

Checks (exit non-zero on any failure):
  1. index.json PSA entry (testament OT, editions ko=krv1961 / he=wlc,
     he_is_translation=false, total_chapters 150, is_partial true at loaded 120)
     + psa.json structure, chapters 1..N, slot verse numbers (printed
     개역한글 numbers — contiguous 1..N in every chapter of 1..80);
     GEN..JOB (first eighteen OT books unchanged, EST seventeenth, JOB
     eighteenth) + PSA (nineteenth, after JOB) before the 27 NT entries
     (MAT .. REV) present, in order and untouched (46 entries).
  2. No "undefined"/"null"/"empty-string leaks"; `ko: null` only for explicitly
     flagged `ko_omitted` verses — Psalms 1..80 has no omission (ko_omitted:
     none; 1,277 sqlite rows = 1,277 slots).
  3. Every verse has Hebrew letters (U+05D0-U+05EA) and niqqud/cantillation marks.
     Every verse ends with sof pasuq (U+05C3) except slot 13:5 (first half of
     WLC 13:6, split by design — no sof pasuq). WLC 4.20 Ps.xml has the sof
     pasuq element in all 922 verses of chapters 1..60 (263 + 360 + 299).
  4. Korean text is verbatim identical to the KRV 1961 SQLite source
     (when --krv is given) — no modernization/editing (동일성유지권).
     The pinned sqlite has all 1,277 Psalms 1..80 rows; the 1,277 slots carry
     all 1,277 rows. (The printed 개역한글 titles/superscriptions are not rows
     in the pinned sqlite and are never invented on the Korean side.)
  5. Hebrew text is verbatim identical to the reading text parsed from the pinned
     WLC Ps.xml (openscriptures/morphhb, when --wlc is given), with the
     versification mapping below. Every WLC verse of chapters 1..80 is used
     (1,333 verses): slot 1 of the 48 superscription-only chapters (1..20:
     3·4·5·6·7·8·9·12·13·18·19·20 · 21..40: 21·22·30·31·34·36·38·39·40 ·
     41..60: 41·42·44·45·46·47·48·49·53·55·56·57·58·59 · 61..80:
     61·62·63·64·65·67·68·69·70·75·76·77·80) joins WLC N:1 (표제) + WLC N:2
     (1절); the other slots of those chapters are WLC N:(v+1); slot 1 of the
     4 three-part chapters (51·52·54·60) joins WLC N:1+N:2 (표제 두 절) + WLC
     N:3 (1절), the other slots are WLC N:(v+2); WLC 13:6 is split at the KJV
     13:6 marker over slots 13:5 (first half) and 13:6 (second half); slot
     72:19 joins WLC 72:19+72:20 (KRV 72:19 prints the closing doxology WLC
     72:20 in the same verse). 785 he_ref/he_note slots in all (171 + 166 +
     249 + 199 = 48 chapters 737 slots + 4 three-part chapters 47 slots + slot
     72:19 1 slot). 21 chapters keep the superscription inside WLC verse 1
     (1..20: 11·14·15·16·17 · 21..40: 23·24·25·26·27·28·29·32·35·37 · 41..60:
     50 · 61..80: 66·72·73·74·78·79 — 1:1, no he_ref); 6 chapters have no
     superscription (1·2·10·33·43·71 — 1:1, no he_ref).
  6. Zero prohibited edition strings in data (checked by code points); no
     Delitzsch / 번역본 marking in the OT book (WLC is the original-language text).
  7. Totals match the pinned source (Psalms 1..80: 1,277 slots / 1,277 KRV rows /
     1,333 WLC verses in 1,277 verse entries, 80 of 150 chapters — partial,
     is_partial true).
  8. The parentheses in 52 verses — all "(셀라)" (1..60: 3:2 · 3:4 · 3:8 · 4:2 ·
     4:4 · 7:5 · 9:16 "(힉가욘, 셀라)" · 9:20 · 20:3 · 21:2 · 24:6 · 24:10 ·
     32:4 · 32:5 · 32:7 · 39:5 · 39:11 · 44:8 · 46:3 · 46:7 · 46:11 · 47:4 ·
     48:8 · 49:13 · 49:15 · 50:6 · 52:3 · 52:5 · 54:3 · 55:7 · 55:19 · 57:3 ·
     57:6 · 59:5 · 59:13 · 60:4 · 61..80: 61:4 · 62:4 · 62:8 · 66:4 · 66:7 ·
     66:15 · 67:1 · 67:4 · 68:7 · 68:32 · 75:3 · 76:3 · 76:9 · 77:3 · 77:9 ·
     77:15) — and commas in 30 verses (33 commas: 5:2 · 9:16 · 20:7 · 22:8 ·
     26:9 · 27:2 · 35:23 · 47:3 · 48:1 · 48:8 · 55:13 · 56:13 · 57:8(two) ·
     59:5 · 67:2 · 68:18 · 68:24 · 70:3 · 72:6 · 77:7 · 77:8 · 77:9 · 78:1 ·
     78:14 · 78:43 · 78:47 · 78:48 · 78:65 · 78:69 · 78:71) are kept verbatim;
     the only period "." is 72:19 (between "아멘 아멘." and "이새의 아들 다윗의
     기도가 필하다" — the printed KRV 1961 period, kept verbatim); no square
     bracket, no ellipsis and no 낫표 in 1..80.
     Selah (סֶלָה): WLC has the word in 53 verses (1..60: 36 + 61..80 17:
     WLC 61:5 · 62:5 · 62:9 · 66:4 · 66:7 · 66:15 · 67:2 · 67:5 · 68:8 ·
     68:20 · 68:33 · 75:4 · 76:4 · 76:10 · 77:4 · 77:10 · 77:16) against the
     52 개역한글(1961) "(셀라)" slots (1..60: 36 + 61..80 16). The one extra
     WLC selah is slot 68:19 (= WLC 68:20, "… יְֽשׁוּעָתֵ֬נוּ סֶֽלָה׃"), whose
     Korean verse has no "(셀라)" (개역한글 68:19 ends "찬송할찌로다") — the
     Hebrew text is kept verbatim and the exception is listed explicitly
     (EXPECTED_SELAH_WLC_EXTRA_SLOTS).
  9. Ketiv/qere (slot key = 개역한글 chapter:verse; WLC key in parentheses):
     41 verses / 44 pairs — 1..20: 11 verses / 12 pairs; 21..40: 6 verses /
     6 pairs; 41..60: 11 verses / 11 pairs (41:2 WLC 41:3, 42:8 WLC 42:9,
     49:14 WLC 49:15, 51:2 WLC 51:4, 54:5 WLC 54:7, 55:15 WLC 55:16, 56:6 WLC
     56:7, 58:7 WLC 58:8, 59:10 WLC 59:11, 59:15 WLC 59:16, 60:5 WLC 60:7);
     61..80: 13 verses / 15 pairs (66:7, 71:12, 71:20 two pairs, 72:17, 73:2
     two pairs, 73:10, 73:16, 74:6, 74:11, 77:1 [WLC 77:1 제목 절 안],
     77:11 [WLC 77:12], 77:19 [WLC 77:20], 79:10).
     No ketiv-only (empty qere) verse and no qere-only verse anywhere in 1..80.
     `he` carries the qere reading and ketiv/qere verses keep ketiv, qere and
     he_note fields.
 10. Versification: 785 he_ref slots — all slots of the 48 superscription-only
     chapters (1..20: 12 chapters = 171; 21..40: 9 chapters = 166; 41..60: 14
     chapters = 202; 61..80: 13 chapters = 198), all slots of the 4 three-part
     chapters (51·52·54·60 = 47), and slot 72:19 ("72:19+72:20"): slot 1 =
     "N:1+N:2" (표제 + 1절) or "N:1+N:2+N:3" (표제 두 절 + 1절), slots 2..N =
     "N:(v+1)" / "N:(v+2)"; Psalm 13: slots 13:1 "13:1+13:2" … 13:5 "13:6"
     (first half), 13:6 "13:6" (second half). Chapters 1, 2, 10, 11, 14, 15,
     16, 17, 23, 24, 25, 26, 27, 28, 29, 32, 33, 35, 37, 43, 50, 66, 71, 73,
     74, 78, 79 are 1:1 with WLC — no he_ref; ch72 is 1:1 except slot 72:19.
 11. Special marks (WLC 4.20 Psalms 1..80):
     - no reversed nun (U+05C6 ׆) anywhere in 1..80 (the whole book has it in
       Ps 107:20-25,39 — later batch);
     - puncta extraordinaria (U+05C4/U+05C5) in exactly one slot: 27:13
       (WLC 27:13, "לׅׄוּלֵׅׄ֗אׅׄ" — 3 upper U+05C4 + 3 lower U+05C5 dots, kept
       verbatim); no other verse in 1..80 carries them;
     - no large/small letters anywhere in 1..80 (no x-large / x-small);
     - suspended letter (x-suspended) in exactly one WLC verse: WLC 80:14 =
       slot 80:13 ("מִיָּ֑עַר" — the ע is a <seg type="x-suspended"> inside the
       word, WLC note n="7"), kept inline verbatim (the reading text joins the
       seg text with the word); no other verse in 1..80;
     - paseq 306 slots (335 marks) — 1..20: 67 / 75 · 21..40: 75 / 80 ·
       41..60: 72 / 81 · 61..80: 3, 6, 1, 1, 6, 5, 3, 11, 7, 3, 7, 5, 4, 2, 2,
       2, 6, 11, 5, 2 (92 / 99);
     - maqqef 821 slots (1,316 marks) — 1..20: 167 / 263 · 21..40: 232 / 380 ·
       41..60: 180 / 310 · 61..80: 5, 12, 7, 6, 6, 16, 3, 13, 24, 3, 18, 13,
       16, 16, 7, 8, 10, 38, 9, 12 (242 / 363; WLC 61..80 has 246 maqqef
       verses — merged slot 1 of ch62·69·77 and slot 72:19 join two WLC
       maqqef verses into one slot);
     - no-sof-pasuq exception: only slot 13:5 (first half of WLC 13:6); WLC
       source 1,333/1,333 verses of 1..80 end with sof pasuq.
 12. WLC <note> elements 1..80: 888 total = 806 KJV verse markers
     (KJV:Ps.N.M) + 44 variant notes + 38 editorial notes (1..20: 195 = 176 +
     12 + 7; 21..40: 199 = 176 + 6 + 17; 41..60: 267 = 250 + 11 + 6 — n="c" 4
     = 41:10 · 45:16 · 46:7 · 52:7, n="1" 2 = 44:9 · 60:13; 61..80: 227 = 204
     + 15 + 8 — n="1" 4 = 62:4 · 71:4 · 74:17 · 78:41, n="c" 3 = 69:9 · 77:18 ·
     78:17, n="7" 1 = 80:14 suspended-letter note) — none is verse text.

Usage:
  python3 scripts/verify_psa_data.py \\
      --data data/books/psa.json --index data/index.json \\
      --krv /path/to/krv1961.sqlite --wlc /path/to/wlc/Ps.xml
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
EXPECTED_WLC_PSA_SHA256 = "fe55eef316a65fb0f46d833d526ca2fd722e86ff7339f1a39f0c5b7f9062ced2"

EXPECTED_KO_OMITTED_ALL: list[tuple[int, int]] = []
EXPECTED_WLC_VERSES = 2527
EXPECTED_KRV_VERSES = 2457
TOTAL_CHAPTERS = 150
BATCH_CHAPTERS = 150
BATCH_BOUNDARIES = (20, 40, 60, 80, 100, 120, 140, 150)
# WLC Ps.xml chapter verse counts for all 150 chapters (2527 verses total).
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
# KRV 1961 chapter verse counts (pinned sqlite has 2457 rows; 1..20 = 252).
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
# 개역한글(1961) verse numbers that are not slots: none in 1..80. Batch 5:
# chapter 92 prints 92:2·92:3 as «상동» (13 rows: 1, 4..15). Batch 6: chapter
# 105 prints 105:6 as «상동» (44 rows: 1..5, 7..45; KRV 105:5 carries KJV
# 105:5+6 = WLC 105:5+105:6, so the slots are 1:1 with WLC otherwise).
KRV_SKIPPED_VERSE_NUMBERS: dict[int, tuple[int, ...]] = {92: (2, 3), 105: (6,)}


def slot_verse_numbers(ch: int) -> list[int]:
    skips = KRV_SKIPPED_VERSE_NUMBERS.get(ch, ())
    n = EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[ch - 1]
    return [v for v in range(1, n + len(skips) + 1) if v not in skips]


# Versification (slot → WLC parts): see build_psa_data.py.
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
# Chapters whose WLC superscription spans TWO WLC verses (51, 52, 54, 60):
# slot 1 = WLC N:1+N:2+N:3 (3-part merged slot), slot v (2..N) = WLC N:(v+2).
SUPERSCRIPTION_THREE_PART_CHAPTERS = (51, 52, 54, 60)
SPLIT_SLOTS: dict[tuple[int, int], tuple[int, int, str]] = {
    (13, 5): (13, 6, "first"),
    (13, 6): (13, 6, "second"),
}
# Special slot → WLC parts override: KRV 72:19 prints WLC 72:19 and WLC 72:20
# (the closing doxology) as ONE verse: slot 72:19 = WLC 72:19+72:20.
MERGED_VERSE_SLOTS: dict[tuple[int, int], tuple] = {
    (72, 19): ((72, 19), (72, 20)),
    # New in batch 5 — Psalm 92: KRV 92:2·92:3 are «상동» (no sqlite rows) and
    # KRV 92:1 carries KJV 92:1~3 = WLC 92:2+92:3+92:4; WLC 92:1 is the title.
    # slot 92:1 = WLC 92:1+92:2+92:3+92:4 (4-part merged slot, 4 sof pasuq).
    (92, 1): ((92, 1), (92, 2), (92, 3), (92, 4)),
    # New in batch 6 — Psalm 105: KRV 105:6 is «상동» (no sqlite row; slots
    # 1..5, 7..45 = 44) and KRV 105:5 carries KJV 105:5+6 = WLC 105:5+105:6.
    (105, 5): ((105, 5), (105, 6)),
}
# Chapters whose slots after slot 1 sit N WLC verses later (slot v = WLC
# v+N): Psalm 92 skips printed numbers 2·3, so slot 4 = WLC 92:5 … slot 15 =
# WLC 92:16. Slot 1 is handled by MERGED_VERSE_SLOTS above.
LATE_SHIFT_AFTER_SLOT_ONE: dict[int, int] = {92: 1}


def wlc_parts_for(ch: int, v: int) -> tuple:
    if ch > BATCH_CHAPTERS:
        raise SystemExit(f"chapter {ch} is outside the mapped batch (1..{BATCH_CHAPTERS})")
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
    return "+".join(f"{p[0]}:{p[1]}" for p in parts)


def is_plain_1to1(ch: int, v: int, parts: tuple) -> bool:
    return parts == ((ch, v),)


# Verse-number difference slots: all slots of the 35 superscription-only
# chapters (1..20: 12 chapters = 171 slots · 21..40: 9 chapters = 166 slots ·
# 41..60: 14 chapters = 202 slots) plus all slots of the 4 three-part merged
# chapters (51, 52, 54, 60 = 47 slots) = 586 slots in 1..60.
EXPECTED_HE_REF: dict[tuple[int, int], str] = {}
for _ch in range(1, BATCH_CHAPTERS + 1):
    for _v in slot_verse_numbers(_ch):
        _parts = wlc_parts_for(_ch, _v)
        if not is_plain_1to1(_ch, _v, _parts):
            EXPECTED_HE_REF[(_ch, _v)] = wlc_ref_label(_parts)

# Ketiv/qere pairs in Psalms 1..60 (slot key): 28 verses / 29 pairs
# (1..20: 11 verses / 12 pairs; 21..40: 6 verses / 6 pairs; 41..60: 11 verses /
# 11 pairs).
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
    # --- batch 4 (61..80): 13 verses / 15 pairs (71:20 and 73:2 two pairs each)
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
    # --- batch 5 (81..100): 6 verses / 6 pairs ---
    (85, 1): [("שבות", "שְׁבִ֣ית")],              # WLC 85:2 (merged title slot 85:1 = WLC 85:1+85:2)
    (89, 17): [("תרים", "תָּר֥וּם")],              # WLC 89:18
    (89, 28): [("אשמור", "אֶשְׁמָר")],             # WLC 89:29
    (90, 8): [("שת", "שַׁתָּ֣ה")],                # WLC 90:8 (title inside WLC 90:1 → 1:1)
    (92, 15): [("עלתה", "עַוְלָ֥תָה")],            # WLC 92:16 (slot 92:15 = WLC 92:16, shifted ch92)
    (100, 3): [("ולא", "וְל֣וֹ")],                # WLC 100:3 (title inside WLC 100:1 → 1:1)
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
EXPECTED_KETIV_ONLY: dict[tuple[int, int], str] = {}
EXPECTED_QERE_ONLY: dict[tuple[int, int], str] = {}
KO_OMITTED_NOTE = "개역한글(1961)에 수록되지 않은 절입니다."
PASEQ = "\u05C0"
MAQQEF = "\u05BE"
SOF_PASUQ = "\u05C3"
REVERSED_NUN = "\u05C6"
PUNCTUM = "\u05C4"

# Slots that do NOT end with sof pasuq: 13:5 only (first half of WLC 13:6).
EXPECTED_NO_SOF_PASUQ_SLOTS: list[tuple[int, int]] = [(13, 5)]
# Reversed nun (U+05C6 ׆, x-reversednun): new in batch 6 — WLC 107:20-25 and
# 107:39 = slots 107:20-25, 107:39 (7 slots, kept verbatim after sof pasuq).
EXPECTED_REVERSED_NUN_SLOTS: list[tuple[int, int]] = [
    (107, 20), (107, 21), (107, 22), (107, 23), (107, 24), (107, 25), (107, 39),
]
# Puncta extraordinaria (U+05C4/U+05C5) slots: 27:13 only (WLC 27:13 — 3
# upper U+05C4 + 3 lower U+05C5 dots, kept verbatim; 1..80 유일).
EXPECTED_PUNCTUM_SLOTS: list[tuple[int, int]] = [(27, 13)]
# Suspended letters (x-suspended <seg> inside a word): WLC 80:14 only = slot
# 80:13 ("מִיָּ֑עַר", the ע suspended; WLC note n="7"), kept inline verbatim.
EXPECTED_SUSPENDED_WLC: list[tuple[int, int]] = [(80, 14)]

# Parentheses printed in the 1961 text: 66 verses — all "(셀라)" (9:16 is
# "(힉가욘, 셀라)"). 1..20: 9 · 21..40: 8 · 41..60: 19 · 61..80: 16 · 81..100: 14.
EXPECTED_PAREN_VERSES: list[tuple[int, int]] = [
    (3, 2), (3, 4), (3, 8), (4, 2), (4, 4), (7, 5), (9, 16), (9, 20), (20, 3),
    (21, 2), (24, 6), (24, 10), (32, 4), (32, 5), (32, 7), (39, 5), (39, 11),
    (44, 8), (46, 3), (46, 7), (46, 11), (47, 4), (48, 8), (49, 13), (49, 15),
    (50, 6), (52, 3), (52, 5), (54, 3), (55, 7), (55, 19), (57, 3), (57, 6),
    (59, 5), (59, 13), (60, 4),
    (61, 4), (62, 4), (62, 8), (66, 4), (66, 7), (66, 15), (67, 1), (67, 4),
    (68, 7), (68, 32), (75, 3), (76, 3), (76, 9), (77, 3), (77, 9), (77, 15),
    (81, 7), (82, 2), (83, 8), (84, 4), (84, 8), (85, 2), (87, 3), (87, 6),
    (88, 7), (88, 10), (89, 4), (89, 37), (89, 45), (89, 48),
    (140, 3), (140, 5), (140, 8),
    (143, 6),
]
# Commas printed in the 1961 text: 39 verses (43 commas — 57:8, 77:7, 77:8 and
# 84:3 have two commas each).
EXPECTED_COMMA_VERSES: list[tuple[int, int]] = [
    (5, 2), (9, 16), (20, 7), (22, 8), (26, 9), (27, 2), (35, 23),
    (47, 3), (48, 1), (48, 8), (55, 13), (56, 13), (57, 8), (59, 5),
    (67, 2), (68, 18), (68, 24), (70, 3), (72, 6), (77, 7), (77, 8), (77, 9),
    (78, 1), (78, 14), (78, 43), (78, 47), (78, 48), (78, 65), (78, 69), (78, 71),
    (83, 9), (84, 3), (85, 8), (87, 5), (88, 11), (90, 2), (91, 7), (94, 3), (96, 3),
    (102, 21), (103, 7), (105, 13), (108, 2), (111, 1), (112, 1), (113, 1),
    (116, 8), (116, 19), (118, 15), (123, 2), (149, 8),
]
# Commas printed in the 1961 text: 51 verses (58 commas — 57:8, 77:7, 77:8,
# 84:3, 108:2, 116:8 and 116:19 have two commas each).
EXPECTED_COMMA_TOTAL = 58
# Selah in the Korean text (slot key): 66 verses — exactly the 66 개역한글
# "(셀라)" verses (1..20: 9 · 21..40: 8 · 41..60: 19 · 61..80: 16 · 81..100: 14).
EXPECTED_SELAH_SLOTS: list[tuple[int, int]] = [
    (3, 2), (3, 4), (3, 8), (4, 2), (4, 4), (7, 5), (9, 16), (9, 20), (20, 3),
    (21, 2), (24, 6), (24, 10), (32, 4), (32, 5), (32, 7), (39, 5), (39, 11),
    (44, 8), (46, 3), (46, 7), (46, 11), (47, 4), (48, 8), (49, 13), (49, 15),
    (50, 6), (52, 3), (52, 5), (54, 3), (55, 7), (55, 19), (57, 3), (57, 6),
    (59, 5), (59, 13), (60, 4),
    (61, 4), (62, 4), (62, 8), (66, 4), (66, 7), (66, 15), (67, 1), (67, 4),
    (68, 7), (68, 32), (75, 3), (76, 3), (76, 9), (77, 3), (77, 9), (77, 15),
    (81, 7), (82, 2), (83, 8), (84, 4), (84, 8), (85, 2), (87, 3), (87, 6),
    (88, 7), (88, 10), (89, 4), (89, 37), (89, 45), (89, 48),
    (140, 3), (140, 5), (140, 8),
    (143, 6),
]
# The one Hebrew סֶלָה slot whose Korean verse has no "(셀라)": slot 68:19
# (= WLC 68:20, ends "… יְֽשׁוּעָתֵ֬נוּ סֶֽלָה׃"; 개역한글 68:19 ends "찬송할찌로다").
# Hebrew is kept verbatim — listed transparently as the only exception.
# Batch 5 (81..100): 14 WLC סֶלָה = 14 Korean "(셀라)" slots, no mismatch.
EXPECTED_SELAH_WLC_EXTRA_SLOTS: list[tuple[int, int]] = [(68, 19)]
# Hebrew סֶלָה in WLC verse numbering (slot key) as scanned from the source:
# 67 verses = 36 in 1..60 + 17 in 61..80 + 14 in 81..100 (includes WLC 68:20 = slot 68:19).
EXPECTED_SELAH_WLC_VERSES: list[tuple[int, int]] = [
    (3, 3), (3, 5), (3, 9), (4, 3), (4, 5), (7, 6), (9, 17), (9, 21), (20, 4),
    (21, 3), (24, 6), (24, 10), (32, 4), (32, 5), (32, 7), (39, 6), (39, 12),
    (44, 9), (46, 4), (46, 8), (46, 12), (47, 5), (48, 9), (49, 14), (49, 16),
    (50, 6), (52, 5), (52, 7), (54, 5), (55, 8), (55, 20), (57, 4), (57, 7),
    (59, 6), (59, 14), (60, 6),
    (61, 5), (62, 5), (62, 9), (66, 4), (66, 7), (66, 15), (67, 2), (67, 5),
    (68, 8), (68, 20), (68, 33), (75, 4), (76, 4), (76, 10), (77, 4), (77, 10),
    (77, 16),
    (81, 8), (82, 2), (83, 9), (84, 5), (84, 9), (85, 3), (87, 3), (87, 6),
    (88, 8), (88, 11), (89, 5), (89, 38), (89, 46), (89, 49),
    (140, 4), (140, 6), (140, 9),
    (143, 6),
]
# The only period "." in Psalms 1..100: 72:19 ("아멘 아멘. 이새의 아들 다윗의
# 기도가 필하다" — the printed KRV 1961 period; no square bracket, ellipsis or 낫표).
# 81..100: no period, bracket, ellipsis or 낫표.
EXPECTED_PERIOD_VERSES: list[tuple[int, int]] = [(72, 19)]
EXPECTED_BRACKET_VERSES: list[tuple[int, int]] = []
EXPECTED_ELLIPSIS_VERSES: list[tuple[int, int]] = []
EXPECTED_QUOTE_VERSES: list[tuple[int, int]] = []

# Per-chapter slot counts carrying paseq / maqqef (parsed WLC reading text,
# slot chapters 1..120). 1..20: paseq 67 slots / 75 marks · maqqef 167 slots /
# 263 marks · 21..40: paseq 75 slots / 80 marks · maqqef 232 slots / 380 marks
# · 41..60: paseq 72 slots / 81 marks · maqqef 180 slots / 310 marks · 61..80:
# paseq 92 slots / 99 marks · maqqef 242 slots / 363 marks (WLC 61..80 has 246
# maqqef verses: merged slot 1 of ch62·69·77 and slot 72:19 join two WLC
# maqqef verses into one slot) · 81..100: paseq 55 slots / 60 marks · maqqef 185
# slots / 281 marks (WLC 81..100 has 187 maqqef verses: merged slot 1 of ch84·88
# joins two WLC maqqef verses into one slot) · 101..120: paseq 57 slots / 58
# marks · maqqef 335 slots / 481 marks (WLC 101..120 has 335 maqqef verses;
# merged slots 102:1 (WLC 102:1+2) and 108:1 (WLC 108:1+2) carry no extra
# maqqef, slot 105:5 (WLC 105:5+6) joins two non-maqqef verses → 335).
EXPECTED_PASEQ_BY_CHAPTER = [3, 2, 2, 1, 6, 2, 3, 1, 3, 7, 2, 3, 3, 1, 3, 2, 3, 11, 5, 4,
                            2, 5, 2, 3, 2, 1, 7, 3, 2, 2, 6, 5, 1, 0, 5, 3, 7, 2, 6, 11,
                            5, 7, 4, 4, 4, 0, 3, 4, 5, 5, 3, 3, 1, 1, 5, 3, 5, 1, 5, 4,
                            3, 6, 1, 1, 6, 5, 3, 11, 7, 3, 7, 5, 4, 2, 2, 2, 6, 11, 5, 2,
                            3, 1, 0, 4, 3, 5, 2, 3, 6, 3, 3, 2, 3, 5, 1, 3, 2, 3, 2, 1,
                            5, 3, 3, 6, 2, 5, 0, 4, 5, 2, 3, 3, 3, 0, 2, 3, 1, 2, 5, 0,
                            0, 1, 0, 0, 0, 1, 2, 1, 1, 0, 2, 2, 2, 1, 4, 0, 4, 2, 3, 2,
                            3, 4, 9, 2, 1, 6, 3, 4, 2, 1]
EXPECTED_MAQQEF_BY_CHAPTER = [5, 8, 5, 6, 11, 7, 11, 5, 10, 10, 4, 4, 4, 6, 4, 11, 4, 35, 11, 6,
                             8, 18, 4, 3, 16, 8, 11, 8, 7, 6, 16, 7, 15, 16, 16, 11, 25, 17, 9, 11,
                             9, 9, 5, 16, 12, 10, 6, 7, 11, 16, 11, 5, 4, 3, 13, 7, 6, 10, 13, 7,
                             5, 12, 7, 6, 6, 16, 3, 13, 24, 3, 18, 13, 16, 16, 7, 8, 10, 38, 9, 12,
                             9, 7, 13, 8, 9, 13, 5, 8, 29, 10, 10, 6, 3, 15, 9, 11, 5, 5, 5, 5,
                             7, 19, 14, 21, 24, 31, 19, 9, 21, 7, 6, 5, 6, 4, 12, 14, 2, 16, 92, 6,
                             7, 5, 4, 3, 4, 4, 4, 3, 4, 4, 3, 11, 3, 2, 16, 7, 8, 6, 14, 8,
                             8, 5, 9, 8, 14, 6, 11, 12, 6, 3]
EXPECTED_PASEQ_MARKS = 522
EXPECTED_MAQQEF_MARKS = 2404
# WLC notes in chapters 1..120: 1121 = 1002 KJV markers + 58 variant + 61 editorial
# (1..20: 195 = 176 + 12 + 7 · 21..40: 199 = 176 + 6 + 17 · 41..60: 267 = 250
# + 11 + 6 · 61..80: 227 = 204 + 15 + 8 — n="1" 4 = 62:4 · 71:4 · 74:17 · 78:41,
# n="c" 3 = 69:9 · 77:18 · 78:17, n="7" 1 = 80:14 suspended-letter note ·
# 81..100: 162 = 150 + 6 + 6 — n="c" 4 = 94:9 · 94:13 · 97:10 · 97:11,
# n="1" 2 = 89:7 · 89:41) · 101..120: 71 = 46 + 8 + 17 — variant notes = the
# 8 ketiv/qere verses, editorial notes 17: n="8" (inverted nun) 7 = 107:20-25·
# 107:39, accent notes n="c" 7 = 105:2·106:39·109:12·109:19·110:3·111:10·
# 112:4, n="1" 2 = 105:28·119:87, exegesis 1 = 106:1 — none is verse text. ·
# 121..140: 41 = 29 + 7 + 5 — variant notes = the 7 ketiv/qere verses,
# editorial notes 5: n="c" 2 = 126:6·138:7, n="q" 1 = 123:4, n="1" 1 = 124:4,
# n="k" 1 = 140:10 — none is verse text. → cumulative 1..140: 1162 = 1031 +
# 65 + 66. · 141..150: 14 = 11 + 3 + 0 — variant notes = the 3 ketiv/qere
# verses (145:6·147:19·148:2), no editorial note. → cumulative 1..150: 1176 =
# 1042 + 68 + 66.
EXPECTED_WLC_NOTES_TOTAL = 1176
EXPECTED_WLC_KJV_NOTES = 1042
EXPECTED_WLC_VARIANT_NOTES = 68
EXPECTED_WLC_EDITORIAL_NOTES = 66
EXPECTED_WLC_KJV_BY_CHAPTER = [0, 0, 8, 8, 12, 10, 17, 9, 20, 0, 1, 8, 6, 1, 1, 1, 1, 50, 14, 9,
                               13, 31, 1, 1, 1, 1, 1, 1, 1, 12, 24, 1, 0, 22, 1, 12, 1, 22, 13, 17,
                               13, 11, 0, 26, 17, 11, 9, 14, 20, 1, 19, 9, 6, 7, 23, 13, 11, 11, 17, 12,
                               8, 12, 11, 10, 13, 1, 7, 35, 36, 5, 0, 1, 1, 1, 10, 12, 20, 1, 1, 19,
                               16, 1, 18, 12, 13, 1, 1, 18, 52, 1, 0, 15, 0, 0, 0, 0, 0, 1, 0, 1,
                               1, 28, 1, 0, 0, 0, 0, 13, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1,
                               1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 0, 1, 1, 13,
                               1, 7, 1, 1, 1, 0, 0, 0, 0, 0]
# WLC verses whose reading text splits into two KJV-marked parts:
# 1..20: 11:1·14:1·15:1·16:1·17:1 (표제 ahead of the KJV verse 1 marker) and
# 13:6 (KJV 13:5 + KJV 13:6 in one WLC verse) · 21..40: 23:1·24:1·25:1·26:1·
# 27:1·28:1·29:1·32:1·35:1·37:1 (표제 ahead of the KJV verse 1 marker) · 50:1
# (표제 inside WLC 50:1 ahead of the mid-verse `KJV:Ps.50.1` marker) ·
# 61..80: 66:1·72:1·73:1·74:1·78:1·79:1 (표제 inside WLC 66:1/72:1/73:1/
# 74:1/78:1/79:1 ahead of the mid-verse `KJV:Ps.N.1` marker) · 81..100:
# 82:1·86:1·87:1·90:1·98:1·100:1 (표제 inside WLC v1 ahead of the mid-verse
# `KJV:Ps.N.1` marker; 1:1, no he_ref) · 101..120: 101:1·103:1·109:1·110:1·
# 120:1 (표제 inside WLC v1 ahead of the mid-verse `KJV:Ps.N.1` marker).
EXPECTED_SPLIT_WLC_VERSES = [(11, 1), (14, 1), (15, 1), (16, 1), (17, 1), (13, 6),
                             (23, 1), (24, 1), (25, 1), (26, 1), (27, 1), (28, 1),
                             (29, 1), (32, 1), (35, 1), (37, 1), (50, 1),
                             (66, 1), (72, 1), (73, 1), (74, 1), (78, 1), (79, 1),
                             (82, 1), (86, 1), (87, 1), (90, 1), (98, 1), (100, 1),
                             (101, 1), (103, 1), (109, 1), (110, 1), (120, 1),
                             (121, 1), (122, 1), (123, 1), (124, 1), (125, 1), (126, 1),
                             (127, 1), (128, 1), (129, 1), (130, 1), (131, 1), (132, 1),
                             (133, 1), (134, 1), (138, 1), (139, 1),
                             (141, 1), (143, 1), (144, 1), (145, 1)]

EXPECTED_OT_ENTRIES = [
    {"code": "GEN", "slug": "gen", "name": "창세기", "name_en": "Genesis", "testament": "OT",
     "chapters": 50, "total_chapters": 50, "is_partial": False, "verse_slots": 1533,
     "ko_verses": 1533, "he_verses": 1533, "path": "data/books/gen.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EXO", "slug": "exo", "name": "출애굽기", "name_en": "Exodus", "testament": "OT",
     "chapters": 40, "total_chapters": 40, "is_partial": False, "verse_slots": 1213,
     "ko_verses": 1213, "he_verses": 1213, "path": "data/books/exo.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "LEV", "slug": "lev", "name": "레위기", "name_en": "Leviticus", "testament": "OT",
     "chapters": 27, "total_chapters": 27, "is_partial": False, "verse_slots": 859,
     "ko_verses": 859, "he_verses": 859, "path": "data/books/lev.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NUM", "slug": "num", "name": "민수기", "name_en": "Numbers", "testament": "OT",
     "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 1288,
     "ko_verses": 1288, "he_verses": 1288, "path": "data/books/num.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "DEU", "slug": "deu", "name": "신명기", "name_en": "Deuteronomy", "testament": "OT",
     "chapters": 34, "total_chapters": 34, "is_partial": False, "verse_slots": 959,
     "ko_verses": 956, "he_verses": 959, "path": "data/books/deu.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOS", "slug": "jos", "name": "여호수아", "name_en": "Joshua", "testament": "OT",
     "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 658,
     "ko_verses": 657, "he_verses": 658, "path": "data/books/jos.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JDG", "slug": "jdg", "name": "사사기", "name_en": "Judges", "testament": "OT",
     "chapters": 21, "total_chapters": 21, "is_partial": False, "verse_slots": 618,
     "ko_verses": 618, "he_verses": 618, "path": "data/books/jdg.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "RUT", "slug": "rut", "name": "룻기", "name_en": "Ruth", "testament": "OT",
     "chapters": 4, "total_chapters": 4, "is_partial": False, "verse_slots": 85,
     "ko_verses": 85, "he_verses": 85, "path": "data/books/rut.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1SA", "slug": "1sa", "name": "사무엘상", "name_en": "1 Samuel", "testament": "OT",
     "chapters": 31, "total_chapters": 31, "is_partial": False, "verse_slots": 809,
     "ko_verses": 809, "he_verses": 809, "path": "data/books/1sa.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2SA", "slug": "2sa", "name": "사무엘하", "name_en": "2 Samuel", "testament": "OT",
     "chapters": 24, "total_chapters": 24, "is_partial": False, "verse_slots": 695,
     "ko_verses": 695, "he_verses": 695, "path": "data/books/2sa.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1KI", "slug": "1ki", "name": "열왕기상", "name_en": "1 Kings", "testament": "OT",
     "chapters": 22, "total_chapters": 22, "is_partial": False, "verse_slots": 816,
     "ko_verses": 816, "he_verses": 816, "path": "data/books/1ki.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2KI", "slug": "2ki", "name": "열왕기하", "name_en": "2 Kings", "testament": "OT",
     "chapters": 25, "total_chapters": 25, "is_partial": False, "verse_slots": 719,
     "ko_verses": 719, "he_verses": 719, "path": "data/books/2ki.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "1CH", "slug": "1ch", "name": "역대상", "name_en": "1 Chronicles", "testament": "OT",
     "chapters": 29, "total_chapters": 29, "is_partial": False, "verse_slots": 942,
     "ko_verses": 941, "he_verses": 942, "path": "data/books/1ch.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "2CH", "slug": "2ch", "name": "역대하", "name_en": "2 Chronicles", "testament": "OT",
     "chapters": 36, "total_chapters": 36, "is_partial": False, "verse_slots": 822,
     "ko_verses": 822, "he_verses": 822, "path": "data/books/2ch.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EZR", "slug": "ezr", "name": "에스라", "name_en": "Ezra", "testament": "OT",
     "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 280,
     "ko_verses": 280, "he_verses": 280, "path": "data/books/ezr.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "NEH", "slug": "neh", "name": "느헤미야", "name_en": "Nehemiah", "testament": "OT",
     "chapters": 13, "total_chapters": 13, "is_partial": False, "verse_slots": 406,
     "ko_verses": 406, "he_verses": 405, "path": "data/books/neh.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "EST", "slug": "est", "name": "에스더", "name_en": "Esther", "testament": "OT",
     "chapters": 10, "total_chapters": 10, "is_partial": False, "verse_slots": 167,
     "ko_verses": 167, "he_verses": 167, "path": "data/books/est.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
    {"code": "JOB", "slug": "job", "name": "욥기", "name_en": "Job", "testament": "OT",
     "chapters": 42, "total_chapters": 42, "is_partial": False, "verse_slots": 1068,
     "ko_verses": 1068, "he_verses": 1068, "path": "data/books/job.json",
     "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False},
]
EXPECTED_PSA_ENTRY = {
    "code": "PSA", "slug": "psa", "name": "시편", "name_en": "Psalms", "testament": "OT",
    "chapters": 150, "total_chapters": 150, "is_partial": False, "verse_slots": 2457,
    "ko_verses": 2457, "he_verses": 2457, "path": "data/books/psa.json",
    "editions": {"ko": "krv1961", "he": "wlc"}, "he_is_translation": False,
}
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


def he_letters(s: str) -> str:
    """Hebrew letters only (no niqqud, no maqqef/paseq/sof pasuq, no spaces)."""
    return (NIQQUD_RE.sub("", s).replace(MAQQEF, "").replace(PASEQ, "")
            .replace(SOF_PASUQ, "").replace(" ", ""))


def vmap_find(data: dict, ch_num: int, v_num: int) -> dict:
    for c in data.get("chapters", []):
        if c.get("chapter") == ch_num:
            for x in c.get("verses", []):
                if x.get("v") == v_num:
                    return x
    return {}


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


def parse_wlc_verse(v_el):
    """Reading text (+ ketiv/qere pairs, ketiv-only, KJV-marked parts).

    Same rules as build_psa_data.py: qere at the ketiv slot, "/" dropped,
    notes not verse text; a KJV marker after text starts a new part.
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


def wlc_text_for_slot(ch: int, v: int, wlc_whole: dict, split_parts: dict) -> str:
    parts = wlc_parts_for(ch, v)
    out: list[str] = []
    for p in parts:
        if len(p) == 3:
            pieces = split_parts.get((p[0], p[1]))
            if not pieces or len(pieces) != 2:
                raise SystemExit(f"WLC {p[0]}:{p[1]} is not split into two KJV-marked parts")
            out.append(pieces[0] if p[2] == "first" else pieces[1])
        else:
            out.append(wlc_whole.get(p, ""))
    return " ".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/books/psa.json")
    ap.add_argument("--index", default="data/index.json")
    ap.add_argument("--krv", default=None, help="optional path to krv1961.sqlite")
    ap.add_argument("--wlc", default=None, help="optional path to openscriptures/morphhb wlc/Ps.xml")
    args = ap.parse_args()

    with open(args.index, encoding="utf-8") as f:
        index = json.load(f)
    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)

    loaded_n = len(data.get("chapters", []))
    expected_no_sof = [(c, v) for (c, v) in EXPECTED_NO_SOF_PASUQ_SLOTS if c <= loaded_n]
    expected_omitted = [(c, v) for (c, v) in EXPECTED_KO_OMITTED_ALL if c <= loaded_n]

    # 1. structure
    check("index schema_version == 1", index.get("schema_version") == 1)
    entries = index.get("books", [])
    check("index has 66 book entries (GEN + EXO + LEV + NUM + DEU + JOS + JDG + RUT + 1SA + 2SA + 1KI + 2KI + 1CH + 2CH + EZR + NEH + EST + JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL + 27 NT)",
          len(entries) == 66, str(len(entries)))
    ch_entries = [b for b in entries if b.get("code") == "PSA" or b.get("slug") == "psa"]
    check("index has exactly one PSA entry", len(ch_entries) == 1, str(len(ch_entries)))
    ot_count = next((i for i, b in enumerate(entries) if b.get("testament") != "OT"), len(entries))
    nt_entries = entries[ot_count:]
    check("index has 39 OT entries before the NT entries (GEN .. JOB + PSA + PRO + ECC + SNG + ISA + JER + LAM + EZK + DAN + HOS + JOL + AMO + OBA + JON + MIC + NAH + HAB + ZEP + HAG + ZEC + MAL)", ot_count == 39, str(ot_count))
    for i, exp in enumerate(EXPECTED_OT_ENTRIES):
        pos = "first" if i == 0 else f"{i + 1}th"
        check(f"{exp['code']} stays the {pos} entry (unchanged) ".strip(),
              len(entries) > i and entries[i] == exp,
              str(entries[i]) if len(entries) > i else None)
    check("PSA is the nineteenth entry (after JOB, before NT)",
          len(entries) > 18 and entries[18] == EXPECTED_PSA_ENTRY,
          str(entries[18]) if len(entries) > 18 else None)
    check("the 27 NT entries follow the Old Testament entries in the same order",
          len(nt_entries) == len(EXPECTED_NT_ENTRIES) and all(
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
    if ch_entries:
        entry = ch_entries[0]
        check("index PSA path", entry.get("path") == "data/books/psa.json")
        check("index PSA slug", entry.get("slug") == "psa")
        check("index PSA name", entry.get("name") == "시편")
        check("index PSA name_en", entry.get("name_en") == "Psalms")
        check("index PSA testament OT", entry.get("testament") == "OT")
        check("index PSA chapters == loaded chapters", entry.get("chapters") == loaded_n,
              f"{entry.get('chapters')} vs {loaded_n}")
        check("index PSA total_chapters == 150", entry.get("total_chapters") == TOTAL_CHAPTERS,
              str(entry.get("total_chapters")))
        check("index PSA is_partial matches loaded chapters (false at 150 — complete)",
              entry.get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
              f"{entry.get('is_partial')} (loaded {loaded_n})")
        check("index PSA editions ko=krv1961 he=wlc", entry.get("editions") == {"ko": "krv1961", "he": "wlc"})
        check("index PSA he_is_translation = false", entry.get("he_is_translation") is False)
        check("index PSA verse_slots matches data", entry.get("verse_slots") == data["counts"]["verse_slots"])
        check("index PSA ko_verses matches data", entry.get("ko_verses") == data["counts"]["ko_verses"])
        check("index PSA he_verses matches data", entry.get("he_verses") == data["counts"]["he_verses"])

    check("book code PSA", data["book"]["code"] == "PSA")
    check("book slug psa", data["book"]["slug"] == "psa")
    check("book name 시편", data["book"]["name"] == "시편")
    check("book name_en Psalms", data["book"].get("name_en") == "Psalms")
    check("book testament OT", data["book"].get("testament") == "OT")
    check("book chapters == loaded chapters", data["book"]["chapters"] == loaded_n,
          f"{data['book']['chapters']} vs {loaded_n}")
    check("book total_chapters == 150", data["book"].get("total_chapters") == TOTAL_CHAPTERS,
          str(data["book"].get("total_chapters")))
    check("book is_partial matches loaded chapters", data["book"].get("is_partial") is (loaded_n < TOTAL_CHAPTERS),
          f"{data['book'].get('is_partial')} (loaded {loaded_n})")
    check(f"data chapters length is a defined batch boundary {BATCH_BOUNDARIES} (20, 40, 60, 80, 100, 120, 140 partial · 150 complete)",
          loaded_n in BATCH_BOUNDARIES, str(loaded_n))
    check("loaded at a defined batch boundary: is_partial matches loaded chapters (false at 150 — complete)",
          loaded_n in BATCH_BOUNDARIES and data["book"]["is_partial"] is (loaded_n < TOTAL_CHAPTERS),
          f"{loaded_n} / is_partial={data['book'].get('is_partial')}")

    ed = data.get("editions", {})
    check("editions.he WLC (id wlc, is_translation false, badge 원문)",
          ed.get("he", {}).get("id") == "wlc" and ed.get("he", {}).get("is_translation") is False
          and ed.get("he", {}).get("badge") == "원문")
    check("editions.he source_commit == pinned morphhb commit",
          ed.get("he", {}).get("source_commit") == EXPECTED_WLC_COMMIT)
    check("editions.he source_sha256 == pinned Ps.xml SHA-256",
          ed.get("he", {}).get("source_sha256") == EXPECTED_WLC_PSA_SHA256)
    check("editions.ko id krv1961", ed.get("ko", {}).get("id") == "krv1961")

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
        for c, v, t in con.execute("SELECT chapter, verse, text FROM verses WHERE book_code='PSA'"):
            krv_src[(int(c), int(v))] = t
        con.close()

    wlc_src = None
    split_parts: dict[tuple[int, int], list[str]] = {}
    wlc_notes_total = wlc_kjv = wlc_variant = wlc_editorial = 0
    wlc_kjv_by_chapter = [0] * BATCH_CHAPTERS
    split_wlc_verses: list[tuple[int, int]] = []
    selah_wlc_verses: list[tuple[int, int]] = []
    large_letters: list[tuple[int, int, str]] = []
    suspended_wlc: list[tuple[int, int]] = []
    qere_wlc_verses = 0
    qere_wlc_pairs = 0
    if args.wlc:
        digest = sha256_file(args.wlc)
        check("WLC Ps.xml SHA-256 matches pinned source", digest == EXPECTED_WLC_PSA_SHA256, digest)
        root = ET.parse(args.wlc).getroot()
        mark = root.find('.//o:div[@osisID="Ps"]', OSIS_NS)
        wlc_src = {}
        for ch_el in mark.findall("o:chapter", OSIS_NS):
            cn = int(ch_el.attrib["osisID"].split(".")[1])
            for v_el in ch_el.findall("o:verse", OSIS_NS):
                vn = int(v_el.attrib["osisID"].split(".")[2])
                text, pairs, ketiv_only, parts = parse_wlc_verse(v_el)
                wlc_src[(cn, vn)] = text
                if cn <= loaded_n:
                    if len(parts) > 1:
                        split_wlc_verses.append((cn, vn))
                        split_parts[(cn, vn)] = parts
                    if pairs:
                        qere_wlc_verses += 1
                        qere_wlc_pairs += len(pairs)
                    words = [he_letters(w) for w in text.replace(MAQQEF, " ").replace(PASEQ, " ").split()]
                    if "סלה" in words:
                        selah_wlc_verses.append((cn, vn))
                    for el in v_el.iter():
                        if el.tag.endswith("seg") and el.attrib.get("type") in ("x-large", "x-small"):
                            large_letters.append((cn, vn, el.text or ""))
                        if el.tag.endswith("seg") and el.attrib.get("type") == "x-suspended":
                            suspended_wlc.append((cn, vn))
                    for n in list(v_el):
                        if n.tag.split("}")[-1] == "note":
                            wlc_notes_total += 1
                            if n.attrib.get("type") == "variant":
                                wlc_variant += 1
                            elif "".join(n.itertext()).strip().startswith("KJV:"):
                                wlc_kjv += 1
                                wlc_kjv_by_chapter[cn - 1] += 1
                            else:
                                wlc_editorial += 1

    for i, ch in enumerate(data["chapters"], 1):
        ch_ok = ch.get("chapter") == i
        verses = ch.get("verses", [])
        vs = [x.get("v") for x in verses]
        expected_vs = slot_verse_numbers(i)
        contiguous = vs == expected_vs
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
            notes.append("verse numbers do not match the printed 개역한글 slot numbers")
        if ch.get("verse_count") != len(verses) or ch.get("ko_count") != ko_count or ch.get("he_count") != he_count:
            notes.append("count fields mismatch")
        if ch.get("omitted_ko_verses", []) != om:
            notes.append("omitted_ko_verses mismatch")
        if i <= BATCH_CHAPTERS and len(verses) != EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_SLOT_CHAPTER_VERSE_COUNTS[i - 1]} verse slots (개역한글 슬롯)")
        if i <= BATCH_CHAPTERS and ko_count != EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]:
            notes.append(f"expected {EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]} KRV verses")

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
                    if ref not in EXPECTED_REVERSED_NUN_SLOTS:
                        notes.append(f"unexpected reversed nun at {ref}")
                if PUNCTUM in he or "\u05C5" in he:
                    puncta_found.append(ref)
                    if ref not in EXPECTED_PUNCTUM_SLOTS:
                        notes.append(f"unexpected punctum at {ref}")
                if PASEQ in he:
                    paseq_verses += 1
                if MAQQEF in he:
                    maqqef_verses += 1
                stripped = NIQQUD_RE.sub("", he)
                if stripped and not HEBREW_LETTER_RE.search(stripped):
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
            # versification: KRV slot (i, v) maps to WLC part(s)
            parts = wlc_parts_for(i, x.get("v"))
            whole_refs = [(p[0], p[1]) for p in parts]
            wlc_used.extend(whole_refs)
            expected_ref_str = None if is_plain_1to1(i, x.get("v"), parts) else wlc_ref_label(parts)
            he_ref = x.get("he_ref")
            if expected_ref_str is not None:
                if he_ref != expected_ref_str:
                    notes.append(f"he_ref mismatch at {ref} (expected {expected_ref_str}, got {he_ref})")
                he_ref_found.append(ref)
            elif "he_ref" in x:
                notes.append(f"unexpected he_ref at {ref}")
            if wlc_src is not None:
                expected_he = wlc_text_for_slot(i, x.get("v"), wlc_src, split_parts)
                if expected_he != he:
                    he_mismatch += 1
                    notes.append(f"WLC mismatch at {ref} (WLC {wlc_ref_label(parts)})")
            # ketiv/qere fields (a verse may carry several pairs)
            expected_q = EXPECTED_QERE.get(ref)
            if expected_q is not None:
                ket = " ".join(k for k, _q in expected_q)
                qer = " ".join(q for _k, q in expected_q)
                if not (x.get("ketiv") == ket and x.get("qere") == qer):
                    notes.append(f"ketiv/qere fields mismatch at {ref}")
                for k_i, q_i in expected_q:
                    if q_i not in he or k_i in he.replace(q_i, ""):
                        notes.append(f"he does not carry qere reading at {ref}")
                if not isinstance(x.get("he_note"), str) or "케티브" not in x.get("he_note", ""):
                    notes.append(f"he_note missing at {ref}")
            elif "ketiv" in x or "qere" in x:
                notes.append(f"unexpected ketiv/qere fields at {ref}")
            # verse-number difference note (KRV ref vs WLC ref)
            if expected_ref_str is not None:
                note = x.get("he_note")
                if not (isinstance(note, str) and "절 번호 차이" in note
                        and f"개역한글 {ref[0]}:{ref[1]}" in note
                        and f"WLC {expected_ref_str}" in note):
                    notes.append(f"he_note verse-ref mismatch at {ref}")
                if ref in SPLIT_SLOTS:
                    word = "앞부분" if SPLIT_SLOTS[ref][2] == "first" else "뒷부분"
                    if "두 절로 나누어" not in (note or "") or word not in (note or ""):
                        notes.append(f"split he_note missing at {ref}")
            elif "he_note" in x and expected_q is None:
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
    expected_krv_total = sum(EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n])
    check(f"total verse slots matches pinned 개역한글 slot counts ({expected_slots} at 1..{loaded_n})",
          total_slots == expected_slots, f"{total_slots} vs {expected_slots}")
    check(f"total KRV rows matches pinned KRV chapter counts ({expected_krv_total} at 1..{loaded_n})",
          total_ko == expected_krv_total, f"{total_ko} vs {expected_krv_total}")
    expected_refs = sorted(ref for ref in EXPECTED_HE_REF if ref[0] <= loaded_n)
    no_ref_chapters = [c for c in range(1, loaded_n + 1)
                       if c not in SUPERSCRIPTION_SEPARATE_CHAPTERS
                       and c not in SUPERSCRIPTION_THREE_PART_CHAPTERS
                       and c not in LATE_SHIFT_AFTER_SLOT_ONE
                       and c not in {k[0] for k in MERGED_VERSE_SLOTS}
                       and c != 72]
    check(f"verse-number difference verses (he_ref + he_note) match expected ({len(expected_refs)} slots in 1..{loaded_n}: all slots of the 58 superscription-only chapters + the 4 three-part merged chapters + slot 72:19 + the 13 slots of shifted ch92 + slot 105:5 (WLC 105:5+105:6))",
          sorted(he_ref_found) == expected_refs,
          f"{len(he_ref_found)} vs {len(expected_refs)}")
    check(f"chapters without a superscription-only WLC verse 1 ({', '.join(str(c) for c in no_ref_chapters)}) have no verse-number difference (1:1 with WLC, no he_ref)",
          [r for r in he_ref_found if r[0] in no_ref_chapters] == [],
          str([r for r in he_ref_found if r[0] in no_ref_chapters][:5]))
    check("ch72 is 1:1 with WLC except slot 72:19 (KRV 72:19 = WLC 72:19+72:20, merged doxology)",
          [r for r in he_ref_found if r[0] == 72] == [(72, 19)],
          str([r for r in he_ref_found if r[0] == 72]))
    check("ch92: every slot carries he_ref (13 slots: 92:1 = WLC 92:1+92:2+92:3+92:4, 92:4..15 = WLC 92:5..16 — 「상동」 92:2·92:3 skipped)",
          [r for r in he_ref_found if r[0] == 92] == sorted((92, v) for v in [1] + list(range(4, 16)))
          and dict((r[1], EXPECTED_HE_REF[r]) for r in expected_refs if r[0] == 92)[1] == "92:1+92:2+92:3+92:4"
          and dict((r[1], EXPECTED_HE_REF[r]) for r in expected_refs if r[0] == 92)[15] == "92:16",
          str([r for r in he_ref_found if r[0] == 92]))
    check("WLC verse count matches slots (one he text per slot; 13:6 split over slots 13:5+13:6)",
          total_he == total_slots, f"{total_he} vs {total_slots}")
    check("KRV verse count matches slots minus omissions", total_ko == total_slots - len(expected_omitted),
          f"{total_ko} vs {total_slots - len(expected_omitted)}")
    check(f"omitted verses match expected subset for loaded chapters (Psalms 1..{loaded_n}: none)",
          omitted_found == expected_omitted, f"{omitted_found} vs {expected_omitted}")
    check("data.counts match totals", data["counts"] == {
        "chapters": loaded_n, "verse_slots": total_slots, "ko_verses": total_ko, "he_verses": total_he,
        "ko_omitted": [{"chapter": c, "verse": v} for c, v in omitted_found],
    }, str(data["counts"]))
    check("every verse has Hebrew letters", missing_hebrew == 0, str(missing_hebrew))
    check("every verse has niqqud/cantillation marks", niqqud_missing == 0, str(niqqud_missing))
    check("every verse ends with sof pasuq except slot 13:5 (first half of WLC 13:6)",
          sof_pasuq_missing == 0, str(sof_pasuq_missing))
    check("no-sof-pasuq exception present: 13:5 only (first half of WLC 13:6)",
          no_sof_expected_found == expected_no_sof,
          f"{no_sof_expected_found} vs {expected_no_sof}")
    expected_reversed = [r for r in EXPECTED_REVERSED_NUN_SLOTS if r[0] <= loaded_n]
    check(f"reversed nun (U+05C6) only at the 7 WLC 107:20-25·107:39 slots in 1..{loaded_n} — {reversed_found} (expected {expected_reversed})",
          reversed_found == expected_reversed, f"{reversed_found} vs {expected_reversed}")
    if reversed_found:
        check("every reversed nun slot ends with sof pasuq + U+05C6 (׃׆) — kept verbatim after the sof pasuq",
              all(vmap_find(data, r[0], r[1]).get("he", "").endswith(SOF_PASUQ + REVERSED_NUN)
                  and vmap_find(data, r[0], r[1]).get("he", "").count(REVERSED_NUN) == 1
                  for r in reversed_found),
              str([r for r in reversed_found if not vmap_find(data, r[0], r[1]).get("he", "").endswith(SOF_PASUQ + REVERSED_NUN)]))
    expected_puncta = [r for r in EXPECTED_PUNCTUM_SLOTS if r[0] <= loaded_n]
    check(f"puncta extraordinaria (U+05C4/U+05C5) only at slot 27:13 — {puncta_found} (expected {expected_puncta})",
          puncta_found == expected_puncta, f"{puncta_found} vs {expected_puncta}")
    exp_maqqef = sum(EXPECTED_MAQQEF_BY_CHAPTER[:loaded_n])
    exp_paseq = sum(EXPECTED_PASEQ_BY_CHAPTER[:loaded_n])
    check(f"chapters 1..{loaded_n}: maqqef in {exp_maqqef} slots", maqqef_verses == exp_maqqef, str(maqqef_verses))
    check(f"chapters 1..{loaded_n}: paseq in {exp_paseq} slots", paseq_verses == exp_paseq, str(paseq_verses))
    paseq_marks = sum(x.get("he", "").count(PASEQ) for ch in data["chapters"] for x in ch["verses"])
    maqqef_marks = sum(x.get("he", "").count(MAQQEF) for ch in data["chapters"] for x in ch["verses"])
    check(f"chapters 1..{loaded_n}: paseq marks total {EXPECTED_PASEQ_MARKS}", paseq_marks == EXPECTED_PASEQ_MARKS, str(paseq_marks))
    check(f"chapters 1..{loaded_n}: maqqef marks total {EXPECTED_MAQQEF_MARKS}", maqqef_marks == EXPECTED_MAQQEF_MARKS, str(maqqef_marks))
    check(f"chapters 1..{loaded_n}: no large/small letters",
          large_letters == [] if wlc_src is not None
          else not any("x-large" in x.get("he", "") for ch in data["chapters"] for x in ch["verses"]),
          str(large_letters))
    if wlc_src is not None:
        expected_susp = [r for r in EXPECTED_SUSPENDED_WLC if r[0] <= loaded_n]
        check(f"WLC x-suspended <seg> (suspended letter inside a word): only WLC 80:14 (= slot 80:13) in 1..{loaded_n} — {suspended_wlc} (expected {expected_susp})",
              suspended_wlc == expected_susp, str(suspended_wlc))
    if krv_src is not None:
        check("KRV text verbatim vs sqlite", ko_mismatch == 0, str(ko_mismatch))
        check("sqlite PSA rows == 2457", len(krv_src) == EXPECTED_KRV_VERSES, str(len(krv_src)))
    if wlc_src is not None:
        check("WLC text verbatim vs Ps.xml (reading text, qere at the ketiv slot, KJV markers split)",
              he_mismatch == 0, str(he_mismatch))
        check("Ps.xml WLC verses == 2527 (whole book)", len(wlc_src) == EXPECTED_WLC_VERSES, str(len(wlc_src)))
        exp_used = [
            (p[0], p[1])
            for c in range(1, loaded_n + 1)
            for v in slot_verse_numbers(c)
            for p in wlc_parts_for(c, v)
        ]
        check(f"every WLC verse 1..{loaded_n} is used ({expected_wlc_total} WLC verses over {expected_slots} slots: 58 two-part merged title slots + 4 three-part merged title slots + slot 72:19 (WLC 72:19+72:20) + slot 92:1 (WLC 92:1+92:2+92:3+92:4) + 12 shifted ch92 slots (WLC 92:5..16) + slot 105:5 (WLC 105:5+105:6) + 13 ch140 slots (slot 1 = WLC 140:1+140:2, slot v = WLC 140:(v+1)) + 7 ch142 slots (slot 1 = WLC 142:1+142:2, slot v = WLC 142:(v+1)) + WLC 13:6 split over 2 slots)",
              set(wlc_used) == set(exp_used)
              and len(wlc_used) == len(exp_used) == expected_wlc_total + 1
              and len(set(wlc_used)) == expected_wlc_total
              and sorted(r for r in set(wlc_used) if wlc_used.count(r) > 1) == [(13, 6)],
              f"used {len(wlc_used)} (distinct {len(set(wlc_used))}) expected {len(exp_used)} (distinct {expected_wlc_total})")
        check(f"mapped WLC refs cover WLC Ps 1..{loaded_n} source exactly once (13:6 twice)",
              set(wlc_used) == {k for k in wlc_src if k[0] <= loaded_n},
              f"used {len(set(wlc_used))} vs source {len([k for k in wlc_src if k[0] <= loaded_n])}")
        if krv_src is not None:
            krv_batch = {k for k in krv_src if k[0] <= loaded_n}
            wlc_batch = {k for k in wlc_src if k[0] <= loaded_n}
            check(f"source Ps 1..{loaded_n}: KRV {expected_krv_total} rows and WLC {expected_wlc_total} verses",
                  len(krv_batch) == expected_krv_total and len(wlc_batch) == expected_wlc_total,
                  f"KRV {len(krv_batch)} WLC {len(wlc_batch)} vs {expected_krv_total} / {expected_wlc_total}")
            check(f"source WLC chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in wlc_batch if c == i]) == EXPECTED_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source KRV chapter counts 1..{loaded_n} match pinned counts",
                  all(len([1 for (c, _v) in krv_batch if c == i]) == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[i - 1]
                      for i in range(1, loaded_n + 1)))
            check(f"source WLC verses 1..{loaded_n} all end with sof pasuq ({expected_wlc_total}/{expected_wlc_total})",
                  all(ends_with_sof_pasuq(t) for k, t in wlc_src.items() if k[0] <= loaded_n))
            check(f"WLC notes 1..{loaded_n}: {EXPECTED_WLC_NOTES_TOTAL} total = {EXPECTED_WLC_KJV_NOTES} KJV markers + {EXPECTED_WLC_VARIANT_NOTES} variant + {EXPECTED_WLC_EDITORIAL_NOTES} editorial",
                  (wlc_notes_total, wlc_kjv, wlc_variant, wlc_editorial)
                  == (EXPECTED_WLC_NOTES_TOTAL, EXPECTED_WLC_KJV_NOTES, EXPECTED_WLC_VARIANT_NOTES, EXPECTED_WLC_EDITORIAL_NOTES),
                  f"{wlc_notes_total} = {wlc_kjv} + {wlc_variant} + {wlc_editorial}")
            check(f"WLC KJV marker counts by chapter 1..{loaded_n}",
                  wlc_kjv_by_chapter == EXPECTED_WLC_KJV_BY_CHAPTER, str(wlc_kjv_by_chapter))
            check(f"WLC verses split into two KJV-marked parts: 54 verses in 1..{loaded_n} (52 표제-ahead chapters + 13:6 + 50:1)",
                  sorted(split_wlc_verses) == sorted(EXPECTED_SPLIT_WLC_VERSES),
                  str(sorted(split_wlc_verses)))
            check(f"WLC ketiv/qere in 1..{loaded_n}: {len(EXPECTED_QERE)} verses / {sum(len(v) for v in EXPECTED_QERE.values())} pairs",
                  (qere_wlc_verses, qere_wlc_pairs) == (len(EXPECTED_QERE), sum(len(v) for v in EXPECTED_QERE.values())),
                  f"{qere_wlc_verses} / {qere_wlc_pairs}")
            check(f"WLC selah (סֶלָה) in 1..{loaded_n}: {len(EXPECTED_SELAH_WLC_VERSES)} verses",
                  sorted(selah_wlc_verses) == sorted(EXPECTED_SELAH_WLC_VERSES),
                  str(sorted(selah_wlc_verses)))

    # verse-number mapping spot checks
    ch3_refs = [x.get("he_ref") for x in data["chapters"][2]["verses"]]
    check("ch3 he_ref = 3:1+3:2, 3:3, 3:4, 3:5, 3:6, 3:7, 3:8, 3:9 (superscription merged with verse 1)",
          ch3_refs == ["3:1+3:2", "3:3", "3:4", "3:5", "3:6", "3:7", "3:8", "3:9"], str(ch3_refs))
    x3_1 = vmap_find(data, 3, 1)
    check("3:1 he_note = merged sentence (WLC 3:1와 3:2 절 본문을 이어 실었습니다)",
          "개역한글 3:1" in x3_1.get("he_note", "") and "WLC 3:1+3:2" in x3_1.get("he_note", "")
          and "WLC 3:1와 3:2 절 본문을 이어 실었습니다" in x3_1.get("he_note", ""),
          x3_1.get("he_note", ""))
    check("3:1 HE starts with the WLC 3:1 superscription מִזְמ֥וֹר לְדָוִ֑ד and joins WLC 3:2 (יְ֭הוָה …)",
          x3_1.get("he", "").startswith("מִזְמ֥וֹר לְדָוִ֑ד") and "יְ֭הוָה" in x3_1.get("he", "")
          and x3_1.get("he", "").count(SOF_PASUQ) == 2,
          x3_1.get("he", "")[:60])
    x3_8 = vmap_find(data, 3, 8)
    check("3:8 he_ref 3:9 and HE ends with sof pasuq (selah verse: סֶּֽלָה׃)",
          x3_8.get("he_ref") == "3:9" and x3_8.get("he", "").endswith("סֶּֽלָה׃")
          and "(셀라)" in x3_8.get("ko", ""), x3_8.get("he", "")[-20:])

    ch13 = data["chapters"][12]
    ch13_refs = [x.get("he_ref") for x in ch13["verses"]]
    check("ch13 he_ref = 13:1+13:2, 13:3, 13:4, 13:5, 13:6, 13:6 (WLC 13:6 split over KRV 13:5/13:6)",
          ch13_refs == ["13:1+13:2", "13:3", "13:4", "13:5", "13:6", "13:6"], str(ch13_refs))
    x13_5 = vmap_find(data, 13, 5)
    x13_6 = vmap_find(data, 13, 6)
    check("13:5 HE = first half of WLC 13:6 (וַאֲנִ֤י ׀ בְּחַסְדְּךָ֣ … בִּֽישׁוּעָ֫תֶ֥ךָ), no sof pasuq",
          x13_5.get("he", "").startswith("וַאֲנִ֤י ׀ בְּחַסְדְּךָ֣") and x13_5.get("he", "").endswith("בִּֽישׁוּעָ֫תֶ֥ךָ")
          and SOF_PASUQ not in x13_5.get("he", ""), x13_5.get("he", "")[-20:])
    check("13:6 HE = second half of WLC 13:6 (אָשִׁ֥ירָה לַיהוָ֑ה … עָלָֽי׃), ends with sof pasuq",
          x13_6.get("he", "").startswith("אָשִׁ֥ירָה לַיהוָ֑ה") and x13_6.get("he", "").endswith("עָלָֽי׃"),
          x13_6.get("he", "")[:30])
    check("13:5·13:6 he_note carry the split sentence (앞부분/뒷부분)",
          "두 절로 나누어" in x13_5.get("he_note", "") and "앞부분" in x13_5.get("he_note", "")
          and "두 절로 나누어" in x13_6.get("he_note", "") and "뒷부분" in x13_6.get("he_note", ""),
          x13_5.get("he_note", "") + " | " + x13_6.get("he_note", ""))
    check("13:5 ko = 나는 오직 주의 인자하심을 의뢰하였사오니 … · 13:6 ko = 내가 여호와를 찬송하리니 …",
          x13_5.get("ko", "").startswith("나는 오직 주의 인자하심을 의뢰하였사오니")
          and x13_6.get("ko", "").startswith("내가 여호와를 찬송하리니"), x13_5.get("ko", "")[:30])

    for ch_n, word in [(11, "לַמְנַצֵּ֗חַ"), (14, "לַמְנַצֵּ֗חַ"), (15, "מִזְמ֗וֹר"), (16, "מִכְתָּ֥ם"), (17, "תְּפִלָּ֗ה")]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} is 1:1 with WLC (no he_ref) and verse 1 HE keeps the superscription ({word}) + verse 1 text",
              "he_ref" not in x and x.get("he", "").startswith(word) and x.get("he", "").endswith(SOF_PASUQ),
              x.get("he", "")[:40])

    x18_1 = vmap_find(data, 18, 1)
    x18_50 = vmap_find(data, 18, 50)
    check("ch18: 50 slots, all he_ref; 18:1 = 18:1+18:2, 18:50 = 18:51 (WLC has 51 verses)",
          [x.get("he_ref") for x in data["chapters"][17]["verses"]][:2] == ["18:1+18:2", "18:3"]
          and x18_50.get("he_ref") == "18:51"
          and all("he_ref" in x for x in data["chapters"][17]["verses"]),
          str(x18_50.get("he_ref")))
    check("18:50 ketiv/qere מגדל→מַגְדִּיל֮ and he_ref 18:51 both noted",
          x18_50.get("ketiv") == "מגדל" and x18_50.get("qere") == "מַגְדִּיל֮"
          and "18:51" in x18_50.get("he_ref", "") and "케티브" in x18_50.get("he_note", "")
          and "절 번호 차이" in x18_50.get("he_note", ""),
          x18_50.get("he_note", ""))

    # --- batch 2 (21..40) spot checks ---
    ch21_refs = [x.get("he_ref") for x in data["chapters"][20]["verses"]]
    check("ch21 he_ref = 21:1+21:2 then 21:3..21:14 (13 slots, WLC has 14 verses)",
          ch21_refs == ["21:1+21:2"] + [f"21:{v}" for v in range(3, 15)] and len(ch21_refs) == 13,
          str(ch21_refs))
    x21_1 = vmap_find(data, 21, 1)
    check("21:1 = WLC 21:1+21:2 with ketiv/qere יגיל→יָּ֥גֶל (he_note carries both 절 번호 차이 and 케티브/케레)",
          x21_1.get("he_ref") == "21:1+21:2" and x21_1.get("ketiv") == "יגיל"
          and x21_1.get("qere") == "יָּ֥גֶל" and "21:1와 21:2" in x21_1.get("he_note", "")
          and "케티브" in x21_1.get("he_note", "")
          and x21_1.get("he", "").startswith("לַמְנַצֵּ֗חַ מִזְמ֥וֹר לְדָוִֽד׃")
          and x21_1.get("he", "").count(SOF_PASUQ) == 2,
          x21_1.get("he_note", ""))
    ch22_refs = [x.get("he_ref") for x in data["chapters"][21]["verses"]]
    check("ch22 he_ref = 22:1+22:2 then 22:3..22:32 (31 slots, WLC has 32 verses)",
          ch22_refs == ["22:1+22:2"] + [f"22:{v}" for v in range(3, 33)] and len(ch22_refs) == 31,
          str(ch22_refs[:3]) + " ... " + str(ch22_refs[-2:]))
    x22_1 = vmap_find(data, 22, 1)
    check("22:1 HE starts with the WLC 22:1 superscription לַ֭מְנַצֵּחַ עַל־אַיֶּ֥לֶת הַשַּׁ֗חַר and joins WLC 22:2 (אֵלִ֣י …)",
          x22_1.get("he", "").startswith("לַ֭מְנַצֵּחַ עַל־אַיֶּ֥לֶת הַשַּׁ֗חַר") and "אֵלִ֣י" in x22_1.get("he", "")
          and x22_1.get("he", "").count(SOF_PASUQ) == 2 and x22_1.get("he", "").endswith(SOF_PASUQ),
          x22_1.get("he", "")[:50])
    x27_13 = vmap_find(data, 27, 13)
    check("27:13 is 1:1 (ch27 superscription inside WLC v1) and keeps the puncta extraordinaria (3×U+05C4 + 3×U+05C5)",
          "he_ref" not in x27_13 and x27_13.get("he", "").startswith("לׅׄוּלֵׅׄ֗אׅׄ")
          and x27_13.get("he", "").count(PUNCTUM) == 3 and x27_13.get("he", "").count("\u05C5") == 3
          and x27_13.get("he", "").endswith(SOF_PASUQ)
          and "내가 산 자의 땅에 있음이여" in x27_13.get("ko", ""),
          x27_13.get("he", "")[:20])
    x33_1 = vmap_find(data, 33, 1)
    check("ch33 has no superscription: 33:1 is 1:1 (no he_ref) and HE starts with רַנְּנ֣וּ צַ֭דִּיקִים (22 slots)",
          "he_ref" not in x33_1 and x33_1.get("he", "").startswith("רַנְּנ֣וּ צַ֭דִּיקִים")
          and len(data["chapters"][32]["verses"]) == 22,
          x33_1.get("he", "")[:30])
    x23_1 = vmap_find(data, 23, 1)
    check("23:1 is 1:1 (superscription inside WLC 23:1): HE = מִזְמ֥וֹר לְדָוִ֑ד + יְהוָ֥ה רֹ֝עִ֗י … (one sof pasuq)",
          "he_ref" not in x23_1 and x23_1.get("he", "").startswith("מִזְמ֥וֹר לְדָוִ֑ד יְהוָ֥ה רֹ֝עִ֗י")
          and x23_1.get("he", "").count(SOF_PASUQ) == 1,
          x23_1.get("he", "")[:40])
    x39_1 = vmap_find(data, 39, 1)
    check("39:1 = WLC 39:1+39:2 with the ketiv/qere inside the superscription לידיתון→לִֽידוּת֗וּן",
          x39_1.get("he_ref") == "39:1+39:2" and x39_1.get("ketiv") == "לידיתון"
          and x39_1.get("qere") == "לִֽידוּת֗וּן"
          and x39_1.get("he", "").startswith("לַמְנַצֵּ֥חַ לִֽידוּת֗וּן מִזְמ֥וֹר לְדָוִֽד׃")
          and x39_1.get("he", "").count(SOF_PASUQ) == 2
          and "케티브" in x39_1.get("he_note", "") and "절 번호 차이" in x39_1.get("he_note", ""),
          x39_1.get("he_note", ""))
    for ch_n in (24, 25, 26, 27, 28, 29, 32, 35, 37):
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} is 1:1 with WLC (no he_ref; superscription inside WLC v1)", "he_ref" not in x and x.get("he", "").endswith(SOF_PASUQ))
    for ch_n in (30, 31, 34, 36, 38, 40):
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} slot 1 = WLC {ch_n}:1+{ch_n}:2 (he_ref) merging the superscription with verse 1",
              x.get("he_ref") == f"{ch_n}:1+{ch_n}:2" and x.get("he", "").count(SOF_PASUQ) == 2,
              x.get("he_ref"))

    # --- batch 3 (41..60) spot checks ---
    ch41_refs = [x.get("he_ref") for x in data["chapters"][40]["verses"]]
    check("ch41 he_ref = 41:1+41:2 then 41:3..41:14 (13 slots, WLC has 14 verses)",
          ch41_refs == ["41:1+41:2"] + [f"41:{v}" for v in range(3, 15)] and len(ch41_refs) == 13,
          str(ch41_refs))
    x41_1 = vmap_find(data, 41, 1)
    check("41:1 HE starts with the WLC 41:1 superscription לַמְנַצֵּ֗חַ מִזְמ֥וֹר לְדָוִֽד׃ and joins WLC 41:2 (אַ֭שְׁרֵי …)",
          x41_1.get("he", "").startswith("לַמְנַצֵּ֗חַ מִזְמ֥וֹר לְדָוִֽד׃") and "אַ֭שְׁרֵי" in x41_1.get("he", "")
          and x41_1.get("he", "").count(SOF_PASUQ) == 2,
          x41_1.get("he", "")[:60])
    x41_2 = vmap_find(data, 41, 2)
    check("41:2 = WLC 41:3 with ketiv/qere יאשר→וְאֻשַּׁ֣ר (he_note carries both 절 번호 차이 and 케티브/케레)",
          x41_2.get("he_ref") == "41:3" and x41_2.get("ketiv") == "יאשר"
          and x41_2.get("qere") == "וְאֻשַּׁ֣ר" and "케티브" in x41_2.get("he_note", "")
          and "절 번호 차이" in x41_2.get("he_note", ""),
          x41_2.get("he_note", ""))
    x43_1 = vmap_find(data, 43, 1)
    check("ch43 has no superscription and no KJV marker: 43:1 is 1:1 (no he_ref) and HE starts with שָׁפְטֵ֤נִי אֱלֹהִ֨ים",
          "he_ref" not in x43_1 and x43_1.get("he", "").startswith("שָׁפְטֵ֤נִי אֱלֹהִ֨ים")
          and len(data["chapters"][42]["verses"]) == 5,
          x43_1.get("he", "")[:30])
    x50_1 = vmap_find(data, 50, 1)
    check("50:1 is 1:1 (superscription inside WLC 50:1 ahead of the mid-verse KJV marker): HE starts with מִזְמ֗וֹר לְאָ֫סָ֥ף and keeps one sof pasuq",
          "he_ref" not in x50_1 and x50_1.get("he", "").startswith("מִזְמ֗וֹר לְאָ֫סָ֥ף אֵ֤ל ׀ אֱֽלֹהִ֡ים")
          and x50_1.get("he", "").count(SOF_PASUQ) == 1 and x50_1.get("he", "").endswith(SOF_PASUQ),
          x50_1.get("he", "")[:40])
    for ch_n, refs_head, n_slots, n_wlc in (
        (51, ["51:1+51:2+51:3", "51:4", "51:5"], 19, 21),
        (52, ["52:1+52:2+52:3", "52:4", "52:5"], 9, 11),
        (54, ["54:1+54:2+54:3", "54:4", "54:5"], 7, 9),
        (60, ["60:1+60:2+60:3", "60:4", "60:5"], 12, 14),
    ):
        ch_refs = [x.get("he_ref") for x in data["chapters"][ch_n - 1]["verses"]]
        check(f"ch{ch_n} (3-part merged superscription): slot 1 = WLC {ch_n}:1+{ch_n}:2+{ch_n}:3, slot 2 = WLC {ch_n}:4, slot v = WLC {ch_n}:(v+2) — {n_slots} slots, WLC {n_wlc} verses",
              ch_refs[:3] == refs_head and ch_refs[-1] == f"{ch_n}:{n_wlc}"
              and len(ch_refs) == n_slots
              and ch_refs == [f"{ch_n}:1+{ch_n}:2+{ch_n}:3"] + [f"{ch_n}:{v}" for v in range(4, n_wlc + 1)],
              str(ch_refs[:3]) + " ... " + str(ch_refs[-2:]))
        x1 = vmap_find(data, ch_n, 1)
        check(f"{ch_n}:1 HE = three WLC verses joined (3 sof pasuq), he_note names WLC {ch_n}:1와 {ch_n}:2와 {ch_n}:3",
              x1.get("he", "").count(SOF_PASUQ) == 3
              and f"WLC {ch_n}:1와 {ch_n}:2와 {ch_n}:3" in x1.get("he_note", "")
              and "절 번호 차이" in x1.get("he_note", ""),
              x1.get("he_note", ""))
    for ch_n in (42, 44, 45, 46, 47, 48, 49, 53, 55, 56, 57, 58, 59):
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} slot 1 = WLC {ch_n}:1+{ch_n}:2 (he_ref) merging the superscription with verse 1",
              x.get("he_ref") == f"{ch_n}:1+{ch_n}:2" and x.get("he", "").count(SOF_PASUQ) == 2,
              x.get("he_ref"))
    x51_2 = vmap_find(data, 51, 2)
    x54_5 = vmap_find(data, 54, 5)
    x55_15 = vmap_find(data, 55, 15)
    x60_5 = vmap_find(data, 60, 5)
    check("51:2 (WLC 51:4) ketiv/qere הרבה→הֶ֭רֶב · 54:5 (WLC 54:7) ישוב→יָשִׁ֣יב · 60:5 (WLC 60:7) ועננו→וַעֲנֵֽנִי inside the 3-part merged chapters",
          x51_2.get("he_ref") == "51:4" and x51_2.get("qere") == "הֶ֭רֶב"
          and x54_5.get("he_ref") == "54:7" and x54_5.get("qere") == "יָשִׁ֣יב"
          and x60_5.get("he_ref") == "60:7" and x60_5.get("qere") == "וַעֲנֵֽנִי",
          f"{x51_2.get('qere')} / {x54_5.get('qere')} / {x60_5.get('qere')}")
    check("55:15 (WLC 55:16) ketiv/qere ישימות→יַשִּׁ֤י מָ֨וֶת׀ (qere contains a paseq)",
          x55_15.get("he_ref") == "55:16" and x55_15.get("qere") == "יַשִּׁ֤י מָ֨וֶת׀"
          and "יַשִּׁ֤י מָ֨וֶת׀" in x55_15.get("he", ""),
          x55_15.get("he_note", ""))
    x44_8 = vmap_find(data, 44, 8)
    check("44:8 is a selah verse: he_ref 44:9, ko ends with '(셀라)', HE ends with סֶֽלָה׃",
          x44_8.get("he_ref") == "44:9" and "(셀라)" in x44_8.get("ko", "")
          and x44_8.get("he", "").endswith("סֶֽלָה׃"),
          x44_8.get("he", "")[-20:])

    # --- batch 4 (61..80) spot checks ---
    ch61_refs = [x.get("he_ref") for x in data["chapters"][60]["verses"]]
    check("ch61 he_ref = 61:1+61:2 then 61:3..61:9 (8 slots, WLC has 9 verses)",
          ch61_refs == ["61:1+61:2"] + [f"61:{v}" for v in range(3, 10)] and len(ch61_refs) == 8,
          str(ch61_refs))
    x61_1 = vmap_find(data, 61, 1)
    check("61:1 HE starts with the WLC 61:1 superscription לַמְנַצֵּ֬חַ ׀ עַֽל־נְגִינַ֬ת לְדָוִֽד׃ and joins WLC 61:2 (שִׁמְעָ֣ה אֱ֭לֹהִים …)",
          x61_1.get("he", "").startswith("לַמְנַצֵּ֬חַ ׀ עַֽל־נְגִינַ֬ת לְדָוִֽד׃ שִׁמְעָ֣ה אֱ֭לֹהִים")
          and x61_1.get("he", "").count(SOF_PASUQ) == 2 and x61_1.get("he", "").endswith(SOF_PASUQ),
          x61_1.get("he", "")[:60])
    x61_4 = vmap_find(data, 61, 4)
    check("61:4 is a selah verse: he_ref 61:5, ko ends with '(셀라)', HE ends with סֶּֽלָה׃",
          x61_4.get("he_ref") == "61:5" and "(셀라)" in x61_4.get("ko", "")
          and x61_4.get("he", "").endswith("סֶּֽלָה׃"), x61_4.get("he", "")[-20:])
    for ch_n in (62, 63, 64, 65, 67, 69, 70, 75, 76, 80):
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} slot 1 = WLC {ch_n}:1+{ch_n}:2 (he_ref) merging the superscription with verse 1",
              x.get("he_ref") == f"{ch_n}:1+{ch_n}:2" and x.get("he", "").count(SOF_PASUQ) == 2,
              x.get("he_ref"))
    x66_1 = vmap_find(data, 66, 1)
    check("ch66 is 1:1 with WLC (no he_ref; superscription inside WLC 66:1 ahead of the mid-verse KJV marker) — HE starts לַ֭מְנַצֵּחַ שִׁ֣יר מִזְמ֑וֹר הָרִ֥יעוּ …",
          "he_ref" not in x66_1 and x66_1.get("he", "").startswith("לַ֭מְנַצֵּחַ שִׁ֣יר מִזְמ֑וֹר הָרִ֥יעוּ")
          and x66_1.get("he", "").count(SOF_PASUQ) == 1 and x66_1.get("he", "").endswith(SOF_PASUQ),
          x66_1.get("he", "")[:40])
    x66_7 = vmap_find(data, 66, 7)
    check("66:7 is a 1:1 selah verse (no he_ref) with ketiv/qere ירימו→יָר֖וּמוּ",
          "he_ref" not in x66_7 and x66_7.get("ketiv") == "ירימו" and x66_7.get("qere") == "יָר֖וּמוּ"
          and "(셀라)" in x66_7.get("ko", "") and x66_7.get("he", "").endswith("סֶֽלָה׃"),
          x66_7.get("he_note", ""))
    x68_1 = vmap_find(data, 68, 1)
    check("68:1 HE starts with the WLC 68:1 superscription לַמְנַצֵּ֥חַ לְדָוִ֗ד מִזְמ֥וֹר שִֽׁיר׃ and joins WLC 68:2 (יָק֣וּם אֱ֭לֹהִים …)",
          x68_1.get("he_ref") == "68:1+68:2"
          and x68_1.get("he", "").startswith("לַמְנַצֵּ֥חַ לְדָוִ֗ד מִזְמ֥וֹר שִֽׁיר׃ יָק֣וּם אֱ֭לֹהִים")
          and x68_1.get("he", "").count(SOF_PASUQ) == 2,
          x68_1.get("he", "")[:60])
    x68_19 = vmap_find(data, 68, 19)
    check("68:19 (= WLC 68:20) is the one Hebrew selah slot without Korean '(셀라)': HE ends סֶֽלָה׃, KO has no '(셀라)' (ends 찬송할찌로다)",
          x68_19.get("he_ref") == "68:20" and x68_19.get("he", "").endswith("סֶֽלָה׃")
          and "(셀라)" not in x68_19.get("ko", "") and x68_19.get("ko", "").endswith("찬송할찌로다"),
          x68_19.get("he", "")[-20:])
    x71_1 = vmap_find(data, 71, 1)
    check("ch71 has no superscription: 71:1 is 1:1 (no he_ref) and HE starts with בְּךָֽ־יְהוָ֥ה חָסִ֑יתִי (24 slots)",
          "he_ref" not in x71_1 and x71_1.get("he", "").startswith("בְּךָֽ־יְהוָ֥ה חָסִ֑יתִי")
          and len(data["chapters"][70]["verses"]) == 24,
          x71_1.get("he", "")[:30])
    x71_12 = vmap_find(data, 71, 12)
    x71_20 = vmap_find(data, 71, 20)
    check("71:12 ketiv/qere חישה→חֽוּשָׁה · 71:20 two pairs הראיתנו→הִרְאִיתַ֨נִי + תחיינו→תְּחַיֵּ֑ינִי (1:1, no he_ref)",
          "he_ref" not in x71_12 and x71_12.get("qere") == "חֽוּשָׁה"
          and "he_ref" not in x71_20 and x71_20.get("ketiv") == "הראיתנו תחיינו"
          and x71_20.get("qere") == "הִרְאִיתַ֨נִי תְּחַיֵּ֑ינִי",
          f"{x71_12.get('qere')} / {x71_20.get('qere')}")
    x72_1 = vmap_find(data, 72, 1)
    x72_17 = vmap_find(data, 72, 17)
    x72_19 = vmap_find(data, 72, 19)
    check("72:1 is 1:1 (superscription inside WLC 72:1 ahead of the mid-verse KJV marker): HE starts לִשְׁלֹמֹ֨ה ׀ אֱֽלֹהִ֗ים, one sof pasuq",
          "he_ref" not in x72_1 and x72_1.get("he", "").startswith("לִשְׁלֹמֹ֨ה ׀ אֱֽלֹהִ֗ים")
          and x72_1.get("he", "").count(SOF_PASUQ) == 1,
          x72_1.get("he", "")[:40])
    check("72:17 ketiv/qere ינין→יִנּ֪וֹן (1:1, no he_ref)",
          "he_ref" not in x72_17 and x72_17.get("ketiv") == "ינין" and x72_17.get("qere") == "יִנּ֪וֹן",
          x72_17.get("qere"))
    check("72:19 = WLC 72:19+72:20 merged (he_ref '72:19+72:20', 2 sof pasuq, HE ends …כָּלּ֥וּ תְפִלּ֑וֹת דָּ֝וִ֗ד בֶּן־יִשָֽׁי׃)",
          x72_19.get("he_ref") == "72:19+72:20" and x72_19.get("he", "").count(SOF_PASUQ) == 2
          and x72_19.get("he", "").endswith("כָּלּ֥וּ תְפִלּ֑וֹת דָּ֝וִ֗ד בֶּן־יִשָֽׁי׃")
          and "WLC 72:19와 72:20" in x72_19.get("he_note", "")
          and "절 번호 차이" in x72_19.get("he_note", ""),
          x72_19.get("he_note", ""))
    check("72:19 Korean keeps the printed period (아멘 아멘. 이새의 아들 다윗의 기도가 필하다) — the only '.' in 1..80",
          x72_19.get("ko", "").count(".") == 1
          and x72_19.get("ko", "").endswith("아멘 아멘. 이새의 아들 다윗의 기도가 필하다"),
          x72_19.get("ko", "")[-40:])
    x73_1 = vmap_find(data, 73, 1)
    x73_2 = vmap_find(data, 73, 2)
    check("ch73 is 1:1 (no he_ref, superscription inside WLC 73:1: מִזְמ֗וֹר לְאָ֫סָ֥ף אַ֛ף …) · 73:2 two pairs נטוי→נָטָ֣יוּ + שפכה→שֻׁפְּכ֥וּ",
          "he_ref" not in x73_1 and x73_1.get("he", "").startswith("מִזְמ֗וֹר לְאָ֫סָ֥ף אַ֤ךְ")
          and "he_ref" not in x73_2 and x73_2.get("ketiv") == "נטוי שפכה"
          and x73_2.get("qere") == "נָטָ֣יוּ שֻׁפְּכ֥וּ",
          x73_2.get("qere"))
    x74_1 = vmap_find(data, 74, 1)
    x74_6 = vmap_find(data, 74, 6)
    x74_11 = vmap_find(data, 74, 11)
    check("ch74 is 1:1 (no he_ref, title inside WLC 74:1: מַשְׂכִּ֗יל לְאָ֫סָ֥ף …) · 74:6 ועת→וְ֭עַתָּה · 74:11 חוקך→חֵֽיקְךָ֣",
          "he_ref" not in x74_1 and x74_1.get("he", "").startswith("מַשְׂכִּ֗יל לְאָ֫סָ֥ף")
          and x74_6.get("qere") == "וְ֭עַתָּה" and x74_11.get("qere") == "חֵֽיקְךָ֣",
          f"{x74_6.get('qere')} / {x74_11.get('qere')}")
    x77_1 = vmap_find(data, 77, 1)
    x77_11 = vmap_find(data, 77, 11)
    x77_19 = vmap_find(data, 77, 19)
    check("77:1 = WLC 77:1+77:2 (he_ref) with the ketiv/qere inside the superscription ידיתון→יְדוּת֗וּן",
          x77_1.get("he_ref") == "77:1+77:2" and x77_1.get("ketiv") == "ידיתון"
          and x77_1.get("qere") == "יְדוּת֗וּן"
          and x77_1.get("he", "").startswith("לַמְנַצֵּ֥חַ עַֽל־יְדוּת֗וּן לְאָסָ֥ף מִזְמֽוֹר׃")
          and x77_1.get("he", "").count(SOF_PASUQ) == 2
          and "케티브" in x77_1.get("he_note", "") and "절 번호 차이" in x77_1.get("he_note", ""),
          x77_1.get("he_note", ""))
    check("77:11 (= WLC 77:12, he_ref '77:12') ketiv/qere אזכיר→אֶזְכּ֥וֹר · 77:19 (= WLC 77:20, he_ref '77:20') ושביליך→וּֽ֭שְׁבִֽילְךָ",
          x77_11.get("he_ref") == "77:12" and x77_11.get("qere") == "אֶזְכּ֥וֹר"
          and x77_19.get("he_ref") == "77:20" and x77_19.get("qere") == "וּֽ֭שְׁבִֽילְךָ",
          f"{x77_11.get('he_ref')} / {x77_19.get('he_ref')}")
    x78_1 = vmap_find(data, 78, 1)
    check("ch78 is 1:1 (no he_ref, title inside WLC 78:1: מַשְׂכִּ֗יל לְאָ֫סָ֥ף הַאֲזִ֣ינָה …) — 72 slots",
          "he_ref" not in x78_1 and x78_1.get("he", "").startswith("מַשְׂכִּ֗יל לְאָ֫סָ֥ף הַאֲזִ֣ינָה")
          and len(data["chapters"][77]["verses"]) == 72,
          x78_1.get("he", "")[:30])
    x79_1 = vmap_find(data, 79, 1)
    x79_10 = vmap_find(data, 79, 10)
    check("ch79 is 1:1 (no he_ref, title inside WLC 79:1) · 79:10 ketiv/qere בגיים→בַּגּוֹיִ֣ם",
          "he_ref" not in x79_1 and x79_1.get("he", "").startswith("מִזְמ֗וֹר לְאָ֫סָ֥ף")
          and "he_ref" not in x79_10 and x79_10.get("ketiv") == "בגיים" and x79_10.get("qere") == "בַּגּוֹיִ֣ם",
          x79_10.get("qere"))
    x80_13 = vmap_find(data, 80, 13)
    check("80:13 (= WLC 80:14, he_ref '80:14') keeps the suspended letter inline: HE = יְכַרְסְמֶ֣נָּֽה חֲזִ֣יר מִיָּ֑עַר וְזִ֖יז שָׂדַ֣י יִרְעֶֽנָּה׃",
          x80_13.get("he_ref") == "80:14"
          and x80_13.get("he", "") == "יְכַרְסְמֶ֣נָּֽה חֲזִ֣יר מִיָּ֑עַר וְזִ֖יז שָׂדַ֣י יִרְעֶֽנָּה׃"
          and "מִיָּ֑עַר" in x80_13.get("he", ""),
          x80_13.get("he", "")[:60])
    x80_19 = vmap_find(data, 80, 19)
    check("80:19 = WLC 80:20 (he_ref, last slot of batch 4) and HE ends וְנִוָּשֵֽׁעָה׃",
          x80_19.get("he_ref") == "80:20" and x80_19.get("he", "").endswith("וְנִוָּשֵֽׁעָה׃"),
          x80_19.get("he", "")[-20:])

    # --- batch 5 (81..100) spot checks ---
    ch81_refs = [x.get("he_ref") for x in data["chapters"][80]["verses"]]
    check("ch81 he_ref = 81:1+81:2 then 81:3..81:17 (16 slots, WLC has 17 verses)",
          ch81_refs == ["81:1+81:2"] + [f"81:{v}" for v in range(3, 18)] and len(ch81_refs) == 16,
          str(ch81_refs[:3]) + " ... " + str(ch81_refs[-2:]))
    x81_1 = vmap_find(data, 81, 1)
    check("81:1 HE starts with the WLC 81:1 superscription לַמְנַצֵּ֬חַ ׀ עַֽל־הַגִּתִּ֬ית לְאָסָֽף׃ and joins WLC 81:2 (הַ֭רְנִינוּ …)",
          x81_1.get("he_ref") == "81:1+81:2" and x81_1.get("he", "").startswith("לַמְנַצֵּ֬חַ ׀ עַֽל־הַגִּתִּ֬ית לְאָסָֽף׃ הַ֭רְנִינוּ")
          and x81_1.get("he", "").count(SOF_PASUQ) == 2 and x81_1.get("he", "").endswith(SOF_PASUQ),
          x81_1.get("he", "")[:60])
    x81_7 = vmap_find(data, 81, 7)
    check("81:7 is a selah verse: he_ref 81:8, ko ends with '(셀라)', HE ends with סֶֽלָה׃",
          x81_7.get("he_ref") == "81:8" and "(셀라)" in x81_7.get("ko", "")
          and x81_7.get("he", "").endswith("סֶֽלָה׃"), x81_7.get("he", "")[-20:])
    for ch_n, n_slots, n_wlc in ((83, 18, 19), (84, 12, 13), (88, 18, 19), (89, 52, 53)):
        ch_refs = [x.get("he_ref") for x in data["chapters"][ch_n - 1]["verses"]]
        check(f"ch{ch_n} he_ref = {ch_n}:1+{ch_n}:2 then {ch_n}:3..{ch_n}:{n_wlc} ({n_slots} slots, WLC has {n_wlc} verses)",
              ch_refs == [f"{ch_n}:1+{ch_n}:2"] + [f"{ch_n}:{v}" for v in range(3, n_wlc + 1)]
              and len(ch_refs) == n_slots,
              str(ch_refs[:3]) + " ... " + str(ch_refs[-2:]))
    x89_52 = vmap_find(data, 89, 52)
    check("89:52 = WLC 89:53 (he_ref, last slot of ch89) and HE ends אָ֘מֵ֥ן ׀ וְאָמֵֽן׃",
          x89_52.get("he_ref") == "89:53" and x89_52.get("he", "").endswith("אָ֘מֵ֥ן ׀ וְאָמֵֽן׃"),
          x89_52.get("he", "")[-20:])
    x85_1 = vmap_find(data, 85, 1)
    check("85:1 = WLC 85:1+85:2 (he_ref) with ketiv/qere שבות→שְׁבִ֣ית inside the merged title slot (he_note carries both 절 번호 차이 and 케티브/케레)",
          x85_1.get("he_ref") == "85:1+85:2" and x85_1.get("ketiv") == "שבות"
          and x85_1.get("qere") == "שְׁבִ֣ית" and "85:1와 85:2" in x85_1.get("he_note", "")
          and "케티브" in x85_1.get("he_note", "") and "절 번호 차이" in x85_1.get("he_note", "")
          and x85_1.get("he", "").count(SOF_PASUQ) == 2,
          x85_1.get("he_note", ""))
    x89_17 = vmap_find(data, 89, 17)
    x89_28 = vmap_find(data, 89, 28)
    check("89:17 (= WLC 89:18, he_ref '89:18') ketiv/qere תרים→תָּר֥וּם · 89:28 (= WLC 89:29, he_ref '89:29') אשמור→אֶשְׁמָר",
          x89_17.get("he_ref") == "89:18" and x89_17.get("qere") == "תָּר֥וּם"
          and x89_28.get("he_ref") == "89:29" and x89_28.get("qere") == "אֶשְׁמָר"
          and "케티브" in x89_17.get("he_note", "") and "절 번호 차이" in x89_17.get("he_note", ""),
          f"{x89_17.get('he_ref')} / {x89_28.get('he_ref')}")
    x90_8 = vmap_find(data, 90, 8)
    check("90:8 is 1:1 (no he_ref; title inside WLC 90:1) with ketiv/qere שת→שַׁתָּ֣ה",
          "he_ref" not in x90_8 and x90_8.get("ketiv") == "שת" and x90_8.get("qere") == "שַׁתָּ֣ה"
          and "케티브" in x90_8.get("he_note", "") and "절 번호 차이" not in x90_8.get("he_note", ""),
          x90_8.get("he_note", ""))
    x100_3 = vmap_find(data, 100, 3)
    check("100:3 is 1:1 (no he_ref; title inside WLC 100:1) with ketiv/qere ולא→וְל֣וֹ",
          "he_ref" not in x100_3 and x100_3.get("ketiv") == "ולא" and x100_3.get("qere") == "וְל֣וֹ"
          and "케티브" in x100_3.get("he_note", "") and "절 번호 차이" not in x100_3.get("he_note", ""),
          x100_3.get("he_note", ""))
    for ch_n, word in [(82, "מִזְמ֗וֹר לְאָ֫סָ֥ף"), (86, "תְּפִלָּ֗ה לְדָ֫וִ֥ד"),
                       (87, "לִבְנֵי־קֹ֭רַח מִזְמ֣וֹר"), (90, "תְּפִלָּה֮ לְמֹשֶׁ֪ה"),
                       (98, "מִזְמ֡וֹר שִׁ֤ירוּ"), (100, "מִזְמ֥וֹר לְתוֹדָ֑ה")]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} is 1:1 with WLC (no he_ref; superscription inside WLC v1 ahead of the mid-verse KJV marker): HE starts {word} and keeps one sof pasuq",
              "he_ref" not in x and x.get("he", "").startswith(word)
              and x.get("he", "").count(SOF_PASUQ) == 1 and x.get("he", "").endswith(SOF_PASUQ),
              x.get("he", "")[:40])
    for ch_n, word, n_slots in [(91, "יֹ֭שֵׁב בְּסֵ֣תֶר עֶלְי֑וֹן", 16), (93, "יְהוָ֣ה מָלָךְ֮", 5),
                                (94, "אֵל־נְקָמ֥וֹת יְהוָ֑ה", 23), (95, "לְ֭כוּ נְרַנְּנָ֣ה לַיהוָ֑ה", 11),
                                (96, "שִׁ֣ירוּ לַ֭יהוָה שִׁ֣יר חָדָ֑שׁ", 13), (97, "יְהוָ֣ה מָ֭לָךְ תָּגֵ֣ל הָאָ֑רֶץ", 12),
                                (99, "יְהוָ֣ה מָ֭לָךְ יִרְגְּז֣וּ עַמִּ֑ים", 9)]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} has no superscription: {ch_n}:1 is 1:1 (no he_ref) and HE starts with {word} ({n_slots} slots)",
              "he_ref" not in x and x.get("he", "").startswith(word)
              and len(data["chapters"][ch_n - 1]["verses"]) == n_slots,
              x.get("he", "")[:30])
    # Psalm 92: 상동 skip (92:2·92:3 not slots) + 4-part merged slot 92:1
    ch92 = data["chapters"][91]
    ch92_slots = [x.get("v") for x in ch92["verses"]]
    ch92_refs = [x.get("he_ref") for x in ch92["verses"]]
    check("ch92 slots = 1, 4..15 (13 slots — 개역한글 prints 92:2·92:3 as 「상동」; no 92:2/92:3 rows)",
          ch92_slots == [1] + list(range(4, 16)) and 2 not in ch92_slots and 3 not in ch92_slots
          and ch92.get("verse_count") == 13,
          str(ch92_slots))
    check("ch92 he_ref = '92:1+92:2+92:3+92:4' then '92:5'..'92:16' on all 13 slots (slot v>=4 = WLC 92:(v+1))",
          ch92_refs == ["92:1+92:2+92:3+92:4"] + [f"92:{v}" for v in range(5, 17)],
          str(ch92_refs))
    x92_1 = vmap_find(data, 92, 1)
    check("92:1 HE = WLC 92:1+92:2+92:3+92:4 joined (4 sof pasuq: title מִזְמ֥וֹר שִׁ֗יר לְי֣וֹם הַשַּׁבָּֽת׃ + ט֗וֹב לְהֹד֥וֹת … + לְהַגִּ֣יד … + עֲֽלֵי־עָ֭שׂוֹר …), he_note names WLC 92:1와 92:2와 92:3와 92:4",
          x92_1.get("he_ref") == "92:1+92:2+92:3+92:4" and x92_1.get("he", "").count(SOF_PASUQ) == 4
          and x92_1.get("he", "").startswith("מִזְמ֥וֹר שִׁ֗יר לְי֣וֹם הַשַּׁבָּֽת׃ ט֗וֹב לְהֹד֥וֹת")
          and "לְהַגִּ֣יד" in x92_1.get("he", "") and x92_1.get("he", "").endswith("בְּכִנּֽוֹר׃")
          and "WLC 92:1와 92:2와 92:3와 92:4" in x92_1.get("he_note", "")
          and "절 번호 차이" in x92_1.get("he_note", "") and "이어 실었습니다" in x92_1.get("he_note", "")
          and x92_1.get("ko", "").startswith("지존자여 십현금과"),
          x92_1.get("he_note", ""))
    x92_4 = vmap_find(data, 92, 4)
    x92_15 = vmap_find(data, 92, 15)
    check("92:4 = WLC 92:5 (he_ref '92:5', HE starts כִּ֤י שִׂמַּחְתַּ֣נִי, ko starts 여호와여 주의 행사로) · 92:15 = WLC 92:16 (he_ref '92:16') with ketiv/qere עלתה→עַוְלָ֥תָה",
          x92_4.get("he_ref") == "92:5" and x92_4.get("he", "").startswith("כִּ֤י שִׂמַּחְתַּ֣נִי")
          and x92_4.get("ko", "").startswith("여호와여 주의 행사로")
          and x92_15.get("he_ref") == "92:16" and x92_15.get("ketiv") == "עלתה"
          and x92_15.get("qere") == "עַוְלָ֥תָה" and x92_15.get("he", "").endswith("בּֽוֹ׃"),
          f"{x92_4.get('he_ref')} / {x92_15.get('he_ref')}")
    x100_5 = vmap_find(data, 100, 5)
    check("100:5 (last slot of batch 5, 1:1 no he_ref) HE ends אֱמוּנָתֽוֹ׃ and ko ends 대대에 미치리로다",
          "he_ref" not in x100_5 and x100_5.get("he", "").endswith("אֱמוּנָתֽוֹ׃")
          and x100_5.get("ko", "").endswith("대대에 미치리로다"),
          x100_5.get("he", "")[-20:])

    # --- batch 6 (101..120) spot checks ---
    ch101_1 = vmap_find(data, 101, 1)
    check("ch101 is 1:1 with WLC (no he_ref; superscription inside WLC 101:1 ahead of the mid-verse KJV marker): HE starts לְדָוִ֗ד מִ֫זְמ֥וֹר חֶֽסֶד־וּמִשְׁפָּ֥ט, one sof pasuq (8 slots)",
          "he_ref" not in ch101_1 and ch101_1.get("he", "").startswith("לְדָוִ֗ד מִ֫זְמ֥וֹר חֶֽסֶד־וּמִשְׁפָּ֥ט")
          and ch101_1.get("he", "").count(SOF_PASUQ) == 1 and ch101_1.get("he", "").endswith(SOF_PASUQ)
          and len(data["chapters"][100]["verses"]) == 8,
          ch101_1.get("he", "")[:40])
    ch102_refs = [x.get("he_ref") for x in data["chapters"][101]["verses"]]
    check("ch102 he_ref = 102:1+102:2 then 102:3..102:29 (28 slots, WLC has 29 verses)",
          ch102_refs == ["102:1+102:2"] + [f"102:{v}" for v in range(3, 30)] and len(ch102_refs) == 28,
          str(ch102_refs[:3]) + " ... " + str(ch102_refs[-2:]))
    x102_1 = vmap_find(data, 102, 1)
    check("102:1 HE = WLC 102:1 표제 (תְּ֭פִלָּה לְעָנִ֣י …) joined with WLC 102:2 (יְ֭הוָה שִׁמְעָ֣ה …), 2 sof pasuq, ends תָבֽוֹא׃, he_note names WLC 102:1와 102:2",
          x102_1.get("he_ref") == "102:1+102:2"
          and x102_1.get("he", "").startswith("תְּ֭פִלָּה לְעָנִ֣י כִֽי־יַעֲטֹ֑ף")
          and "יְ֭הוָה שִׁמְעָ֣ה" in x102_1.get("he", "") and x102_1.get("he", "").count(SOF_PASUQ) == 2
          and x102_1.get("he", "").endswith("אֵלֶ֥יךָ תָבֽוֹא׃")
          and "WLC 102:1와 102:2" in x102_1.get("he_note", "") and "절 번호 차이" in x102_1.get("he_note", ""),
          x102_1.get("he_note", ""))
    x102_23 = vmap_find(data, 102, 23)
    check("102:23 (= WLC 102:24, he_ref '102:24') ketiv/qere כחו→כֹּחִ֗י; HE = עִנָּ֖ה בַדֶּ֥רֶךְ כֹּחִ֗י קִצַּ֥ר יָמָֽי׃; he_note carries both 케티브/케레 and 절 번호 차이",
          x102_23.get("he_ref") == "102:24" and x102_23.get("ketiv") == "כחו"
          and x102_23.get("qere") == "כֹּחִ֗י"
          and x102_23.get("he", "") == "עִנָּ֖ה בַדֶּ֥רֶךְ כֹּחִ֗י קִצַּ֥ר יָמָֽי׃"
          and "케티브" in x102_23.get("he_note", "") and "절 번호 차이" in x102_23.get("he_note", "")
          and x102_23.get("ko", "").startswith("저가 내 힘을 중도에 쇠약케 하시며"),
          x102_23.get("he_note", ""))
    ch103_1 = vmap_find(data, 103, 1)
    check("ch103 is 1:1 with WLC (no he_ref; superscription inside WLC 103:1): HE starts לְדָוִ֨ד ׀ בָּרֲכִ֣י נַ֭פְשִׁי, one sof pasuq (22 slots)",
          "he_ref" not in ch103_1 and ch103_1.get("he", "").startswith("לְדָוִ֨ד ׀ בָּרֲכִ֣י נַ֭פְשִׁי")
          and ch103_1.get("he", "").count(SOF_PASUQ) == 1 and len(data["chapters"][102]["verses"]) == 22,
          ch103_1.get("he", "")[:40])
    ch104_1 = vmap_find(data, 104, 1)
    check("ch104 has no superscription and no KJV marker: 104:1 is 1:1 (no he_ref) and HE starts בָּרֲכִ֥י נַפְשִׁ֗י אֶת־יְה֫וָ֥ה (35 slots, all no he_ref)",
          "he_ref" not in ch104_1 and ch104_1.get("he", "").startswith("בָּרֲכִ֥י נַפְשִׁ֗י אֶת־יְה֫וָ֥ה")
          and len(data["chapters"][103]["verses"]) == 35
          and not any("he_ref" in x for x in data["chapters"][103]["verses"]),
          ch104_1.get("he", "")[:40])
    # Psalm 105: 「상동」 105:6 skipped + merged slot 105:5 = WLC 105:5+105:6
    ch105 = data["chapters"][104]
    ch105_slots = [x.get("v") for x in ch105["verses"]]
    ch105_refs = [x.get("he_ref") for x in ch105["verses"]]
    check("ch105 slots = 1..5, 7..45 (44 slots — 개역한글 prints 105:6 as 「상동」; no 105:6 row)",
          ch105_slots == list(range(1, 6)) + list(range(7, 46)) and 6 not in ch105_slots
          and ch105.get("verse_count") == 44 and ch105.get("omitted_ko_verses") == [],
          str(ch105_slots))
    check("ch105 he_ref only at slot 5 = '105:5+105:6' (all other 43 slots 1:1 with WLC: slot v = WLC v)",
          ch105_refs == [None, None, None, None, "105:5+105:6"] + [None] * 39,
          str([(x.get("v"), x.get("he_ref")) for x in ch105["verses"] if x.get("he_ref")]))
    x105_5 = vmap_find(data, 105, 5)
    check("105:5 HE = WLC 105:5+105:6 joined (2 sof pasuq: זִכְר֗וּ נִפְלְאוֹתָ֥יו … + זֶ֭רַע אַבְרָהָ֣ם …), he_note names WLC 105:5와 105:6",
          x105_5.get("he_ref") == "105:5+105:6" and x105_5.get("he", "").count(SOF_PASUQ) == 2
          and x105_5.get("he", "").startswith("זִכְר֗וּ נִפְלְאוֹתָ֥יו")
          and "זֶ֭רַע אַבְרָהָ֣ם" in x105_5.get("he", "") and x105_5.get("he", "").endswith("בְּחִירָֽיו׃")
          and "WLC 105:5와 105:6" in x105_5.get("he_note", "") and "절 번호 차이" in x105_5.get("he_note", "")
          and x105_5.get("ko", "").startswith("그 종 아브라함의 후손 곧 택하신 야곱의 자손 너희는")
          and "기억할찌어다" in x105_5.get("ko", ""),
          x105_5.get("he_note", ""))
    x105_7 = vmap_find(data, 105, 7)
    x105_45 = vmap_find(data, 105, 45)
    check("105:7 (slot after the 「상동」 skip, 1:1 no he_ref) ko starts 그는 여호와 우리 하나님이시라 · 105:45 (last slot) HE ends הַֽלְלוּ־יָֽהּ׃, ko ends 할렐루야",
          "he_ref" not in x105_7 and x105_7.get("ko", "").startswith("그는 여호와 우리 하나님이시라")
          and "he_ref" not in x105_45 and x105_45.get("he", "").endswith("הַֽלְלוּ־יָֽהּ׃")
          and x105_45.get("ko", "").endswith("할렐루야"),
          x105_45.get("he", "")[-20:])
    x106_45 = vmap_find(data, 106, 45)
    check("106:45 is 1:1 (no he_ref) with ketiv/qere חסדו→חֲסָדָֽיו",
          "he_ref" not in x106_45 and x106_45.get("ketiv") == "חסדו"
          and x106_45.get("qere") == "חֲסָדָֽיו"
          and "케티브" in x106_45.get("he_note", "") and "절 번호 차이" not in x106_45.get("he_note", ""),
          x106_45.get("he_note", ""))
    x107_20 = vmap_find(data, 107, 20)
    x107_39 = vmap_find(data, 107, 39)
    x107_19 = vmap_find(data, 107, 19)
    x107_26 = vmap_find(data, 107, 26)
    check("107:20-25·107:39 (1:1, no he_ref) keep the reversed nun (U+05C6 ׆) after the sof pasuq: 107:20 HE ends מִשְּׁחִיתוֹתָֽם׃׆, 107:39 HE ends וְיָגֽוֹן׃׆, one ᆆ each; 107:19·107:26 have none",
          x107_20.get("he", "").endswith("מִשְּׁחִיתוֹתָֽם׃׆") and x107_20.get("he", "").count(REVERSED_NUN) == 1
          and x107_39.get("he", "").endswith("וְיָגֽוֹן׃׆") and x107_39.get("he", "").count(REVERSED_NUN) == 1
          and "he_ref" not in x107_20 and "he_ref" not in x107_39
          and REVERSED_NUN not in x107_19.get("he", "") and REVERSED_NUN not in x107_26.get("he", "")
          and len(data["chapters"][106]["verses"]) == 43,
          x107_20.get("he", "")[-20:] + " | " + x107_39.get("he", "")[-20:])
    ch108_refs = [x.get("he_ref") for x in data["chapters"][107]["verses"]]
    check("ch108 he_ref = 108:1+108:2 then 108:3..108:14 (13 slots, WLC has 14 verses)",
          ch108_refs == ["108:1+108:2"] + [f"108:{v}" for v in range(3, 15)] and len(ch108_refs) == 13,
          str(ch108_refs[:3]) + " ... " + str(ch108_refs[-2:]))
    x108_1 = vmap_find(data, 108, 1)
    check("108:1 HE = WLC 108:1 표제 (שִׁ֖יר מִזְמ֣וֹר לְדָוִֽד׃) joined with WLC 108:2 (נָכ֣וֹן לִבִּ֣י …), 2 sof pasuq, ends כְּבוֹדִֽי׃, he_note names WLC 108:1와 108:2",
          x108_1.get("he_ref") == "108:1+108:2"
          and x108_1.get("he", "").startswith("שִׁ֖יר מִזְמ֣וֹר לְדָוִֽד׃ נָכ֣וֹן לִבִּ֣י")
          and x108_1.get("he", "").count(SOF_PASUQ) == 2 and x108_1.get("he", "").endswith("אַף־כְּבוֹדִֽי׃")
          and "WLC 108:1와 108:2" in x108_1.get("he_note", "") and "절 번호 차이" in x108_1.get("he_note", ""),
          x108_1.get("he_note", ""))
    x108_13 = vmap_find(data, 108, 13)
    check("108:13 = WLC 108:14 (he_ref '108:14', last slot of batch-6's shifted chapter) HE ends צָרֵֽינוּ׃ · 108:2 ko keeps two commas (비파야, 수금아, 깰지어다)",
          x108_13.get("he_ref") == "108:14" and x108_13.get("he", "").endswith("צָרֵֽינוּ׃")
          and vmap_find(data, 108, 2).get("ko", "").count(",") == 2,
          x108_13.get("he", "")[-20:])
    ch109_1 = vmap_find(data, 109, 1)
    ch110_1 = vmap_find(data, 110, 1)
    check("ch109·110 are 1:1 with WLC (no he_ref; superscription inside WLC v1 ahead of the mid-verse KJV marker): 109:1 HE starts לַ֭מְנַצֵּחַ לְדָוִ֣ד מִזְמ֑וֹר  · 110:1 HE starts לְדָוִ֗ד מִ֫זְמ֥וֹר נְאֻ֤ם, one sof pasuq each (31 / 7 slots)",
          "he_ref" not in ch109_1 and ch109_1.get("he", "").startswith("לַ֭מְנַצֵּחַ לְדָוִ֣ד מִזְמ֑וֹר ")
          and ch109_1.get("he", "").count(SOF_PASUQ) == 1
          and "he_ref" not in ch110_1 and ch110_1.get("he", "").startswith("לְדָוִ֗ד מִ֫זְמ֥וֹר נְאֻ֤ם")
          and ch110_1.get("he", "").count(SOF_PASUQ) == 1
          and len(data["chapters"][108]["verses"]) == 31 and len(data["chapters"][109]["verses"]) == 7,
          ch110_1.get("he", "")[:40])
    for ch_n, word, n_slots in [
        (111, "הַ֥לְלוּ יָ֨הּ ׀ אוֹדֶ֣ה", 10), (112, "הַ֥לְלוּ יָ֨הּ ׀ אַשְׁרֵי־אִ֭ישׁ", 10),
        (113, "הַ֥לְלוּ יָ֨הּ ׀ הַ֭לְלוּ עַבְדֵ֣י", 9), (114, "בְּצֵ֣את יִ֭שְׂרָאֵל", 8),
        (115, "לֹ֤א לָ֥נוּ יְהוָ֗ה", 18), (116, "אָ֭הַבְתִּי כִּֽי־יִשְׁמַ֥ע", 19),
        (117, "הַֽלְל֣וּ אֶת־יְ֭הוָה כָּל־גּוֹיִ֑ם", 2), (118, "הוֹד֣וּ לַיהוָ֣ה כִּי־ט֑וֹב", 29),
        (119, "אַשְׁרֵ֥י תְמִֽימֵי־דָ֑רֶךְ", 176),
    ]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} has no superscription and no KJV marker: {ch_n}:1 is 1:1 (no he_ref) and HE starts with {word} ({n_slots} slots)",
              "he_ref" not in x and x.get("he", "").startswith(word)
              and len(data["chapters"][ch_n - 1]["verses"]) == n_slots
              and not any("he_ref" in y for y in data["chapters"][ch_n - 1]["verses"]),
              x.get("he", "")[:30])
    x119_176 = vmap_find(data, 119, 176)
    check("119:176 (last slot of the 176-verse alphabetic psalm, 1:1 no he_ref) HE ends שָׁכָֽחְתִּי׃ and ko ends 잊지 아니함이니이다",
          "he_ref" not in x119_176 and x119_176.get("he", "").endswith("שָׁכָֽחְתִּי׃")
          and x119_176.get("ko", "").endswith("잊지 아니함이니이다")
          and sum(1 for x in data["chapters"][118]["verses"] if PASEQ in x["he"]) == 5
          and sum(1 for x in data["chapters"][118]["verses"] if MAQQEF in x["he"]) == 92,
          x119_176.get("he", "")[-20:])
    x119_79 = vmap_find(data, 119, 79)
    x119_147 = vmap_find(data, 119, 147)
    x119_161 = vmap_find(data, 119, 161)
    check("119:79 וידעו→וְ֝יֹדְעֵ֗י · 119:147 לדבריך→לִדְבָרְךָ֥ · 119:161 ומדבריך→וּ֝מִדְּבָרְךָ֗ — three ketiv/qere verses in ch119 (1:1, no he_ref)",
          "he_ref" not in x119_79 and x119_79.get("ketiv") == "וידעו" and x119_79.get("qere") == "וְ֝יֹדְעֵ֗י"
          and "he_ref" not in x119_147 and x119_147.get("ketiv") == "לדבריך" and x119_147.get("qere") == "לִדְבָרְךָ֥"
          and "he_ref" not in x119_161 and x119_161.get("ketiv") == "ומדבריך" and x119_161.get("qere") == "וּ֝מִדְּבָרְךָ֗"
          and "케티브" in x119_79.get("he_note", "") and "케티브" in x119_147.get("he_note", "")
          and "케티브" in x119_161.get("he_note", ""),
          f"{x119_79.get('qere')} / {x119_147.get('qere')} / {x119_161.get('qere')}")
    x101_5 = vmap_find(data, 101, 5)
    x105_18 = vmap_find(data, 105, 18)
    x105_28 = vmap_find(data, 105, 28)
    check("101:5 מלושני→מְלָשְׁנִ֬י · 105:18 רגליו→רַגְל֑וֹ · 105:28 דברוו→דְּבָרֽוֹ — 1:1 ketiv/qere verses (no he_ref)",
          "he_ref" not in x101_5 and x101_5.get("qere") == "מְלָשְׁנִ֬י" and x101_5.get("ketiv") == "מלושני"
          and "he_ref" not in x105_18 and x105_18.get("qere") == "רַגְל֑וֹ" and x105_18.get("ketiv") == "רגליו"
          and "he_ref" not in x105_28 and x105_28.get("qere") == "דְּבָרֽוֹ" and x105_28.get("ketiv") == "דברוו",
          f"{x101_5.get('qere')} / {x105_18.get('qere')} / {x105_28.get('qere')}")
    x120_1 = vmap_find(data, 120, 1)
    x120_7 = vmap_find(data, 120, 7)
    check("ch120 is 1:1 with WLC (no he_ref; superscription inside WLC 120:1 ahead of the mid-verse KJV marker): 120:1 HE starts שִׁ֗יר הַֽמַּ֫עֲל֥וֹת אֶל־יְ֭הוָה, one sof pasuq; 120:7 (last slot of batch 6) HE ends לַמִּלְחָמָֽה׃, ko ends 싸우려 하는도다",
          "he_ref" not in x120_1 and x120_1.get("he", "").startswith("שִׁ֗יר הַֽמַּ֫עֲל֥וֹת אֶל־יְ֭הוָה")
          and x120_1.get("he", "").count(SOF_PASUQ) == 1
          and "he_ref" not in x120_7 and x120_7.get("he", "").endswith("לַמִּלְחָמָֽה׃")
          and x120_7.get("ko", "").endswith("싸우려 하는도다")
          and len(data["chapters"][119]["verses"]) == 7,
          x120_1.get("he", "")[:40])

    # --- batch 7 (121..140) spot checks ---
    ch121_1 = vmap_find(data, 121, 1)
    x121_8 = vmap_find(data, 121, 8)
    check("ch121 is 1:1 with WLC (no he_ref; superscription inside WLC 121:1 ahead of the mid-verse KJV marker): HE starts שִׁ֗יר לַֽמַּ֫עֲל֥וֹת אֶשָּׂ֣א עֵ֭ינַי, one sof pasuq (8 slots); 121:8 (last slot) HE ends וְעַד־עוֹלָֽם׃, ko ends 영원까지 지키시리로다",
          "he_ref" not in ch121_1 and ch121_1.get("he", "").startswith("שִׁ֗יר לַֽמַּ֫עֲל֥וֹת אֶשָּׂ֣א עֵ֭ינַי")
          and ch121_1.get("he", "").count(SOF_PASUQ) == 1 and ch121_1.get("he", "").endswith(SOF_PASUQ)
          and len(data["chapters"][120]["verses"]) == 8
          and "he_ref" not in x121_8 and x121_8.get("he", "").endswith("וְעַד־עוֹלָֽם׃")
          and x121_8.get("ko", "").endswith("영원까지 지키시리로다"),
          ch121_1.get("he", "")[:40])
    for ch_n, word in [(122, "שִׁ֥יר הַֽמַּעֲל֗וֹת לְדָ֫וִ֥ד"), (127, "שִׁ֥יר הַֽמַּֽעֲל֗וֹת לִשְׁלֹ֫מֹ֥ה"),
                       (131, "שִׁ֥יר הַֽמַּֽעֲל֗וֹת לְדָ֫וִ֥ד"), (133, "שִׁ֥יר הַֽמַּעֲל֗וֹת לְדָ֫וִ֥ד"),
                       (134, "שִׁ֗יר הַֽמַּ֫עֲל֥וֹת"), (138, "לְדָוִ֨ד ׀ אוֹדְךָ֥ בְכָל־לִבִּ֑י"),
                       (139, "לַ֭מְנַצֵּחַ לְדָוִ֣ד מִזְמ֑וֹר")]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} is 1:1 with WLC (no he_ref; superscription inside WLC v1 ahead of the mid-verse KJV marker): HE starts {word}, one sof pasuq",
              "he_ref" not in x and x.get("he", "").startswith(word) and x.get("he", "").count(SOF_PASUQ) == 1,
              x.get("he", "")[:40])
    for ch_n, word, n_slots in [(135, "הַ֥לְלוּ יָ֨הּ ׀ הַֽ֭לְלוּ אֶת־שֵׁ֣ם יְהוָ֑ה", 21),
                                (136, "הוֹד֣וּ לַיהוָ֣ה כִּי־ט֑וֹב", 26),
                                (137, "עַ֥ל נַהֲר֨וֹת ׀ בָּבֶ֗ל", 9)]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} has no superscription and no KJV marker: {ch_n}:1 is 1:1 (no he_ref) and HE starts with {word} ({n_slots} slots)",
              "he_ref" not in x and x.get("he", "").startswith(word)
              and len(data["chapters"][ch_n - 1]["verses"]) == n_slots
              and not any("he_ref" in y for y in data["chapters"][ch_n - 1]["verses"]),
              x.get("he", "")[:30])
    ch140_refs = [x.get("he_ref") for x in data["chapters"][139]["verses"]]
    check("ch140 he_ref = 140:1+140:2 then 140:3..140:14 (13 slots, WLC has 14 verses; superscription-only WLC 140:1)",
          ch140_refs == ["140:1+140:2"] + [f"140:{v}" for v in range(3, 15)] and len(ch140_refs) == 13,
          str(ch140_refs[:3]) + " ... " + str(ch140_refs[-2:]))
    x140_1 = vmap_find(data, 140, 1)
    check("140:1 HE = WLC 140:1 표제 (לַמְנַצֵּ֗חַ מִזְמ֥וֹר לְדָוִֽד׃) joined with WLC 140:2 (חַלְּצֵ֣נִי …), 2 sof pasuq, ends תִּנְצְרֵֽנִי׃, he_note names WLC 140:1와 140:2",
          x140_1.get("he_ref") == "140:1+140:2"
          and x140_1.get("he", "") == "לַמְנַצֵּ֗חַ מִזְמ֥וֹר לְדָוִֽד׃ חַלְּצֵ֣נִי יְ֭הוָה מֵאָדָ֣ם רָ֑ע מֵאִ֖ישׁ חֲמָסִ֣ים תִּנְצְרֵֽנִי׃"
          and x140_1.get("he", "").count(SOF_PASUQ) == 2
          and "WLC 140:1와 140:2" in x140_1.get("he_note", "") and "절 번호 차이" in x140_1.get("he_note", "")
          and x140_1.get("ko", "").startswith("여호와여 악인에게서 나를 건지시며"),
          x140_1.get("he_note", ""))
    for v_num, wlc_v, end in [(3, 4, "שְׂפָתֵ֣ימוֹ סֶֽלָה׃"), (5, 6, "שָֽׁתוּ־לִ֣י סֶֽלָה׃"), (8, 9, "יָר֥וּמוּ סֶֽלָה׃")]:
        x = vmap_find(data, 140, v_num)
        check(f"140:{v_num} is a selah verse (he_ref 140:{wlc_v}): ko ends '(셀라)' and HE ends {end}",
              x.get("he_ref") == f"140:{wlc_v}" and x.get("ko", "").endswith("(셀라)")
              and x.get("he", "").endswith(end) and "절 번호 차이" in x.get("he_note", ""),
              x.get("he", "")[-20:])
    x140_9 = vmap_find(data, 140, 9)
    x140_10 = vmap_find(data, 140, 10)
    x140_12 = vmap_find(data, 140, 12)
    check("140:9 (= WLC 140:10, he_ref '140:10') ketiv/qere יכסומו→יְכַסֵּֽמוֹ — he_note carries both 케티브/케레 and 절 번호 차이 · 140:10 (= WLC 140:11) ימיטו→יִמּ֥וֹטוּ · 140:12 (= WLC 140:13) ידעת→יָדַ֗עְתִּי",
          x140_9.get("he_ref") == "140:10" and x140_9.get("ketiv") == "יכסומו" and x140_9.get("qere") == "יְכַסֵּֽמוֹ"
          and "케티브" in x140_9.get("he_note", "") and "절 번호 차이" in x140_9.get("he_note", "")
          and x140_10.get("he_ref") == "140:11" and x140_10.get("qere") == "יִמּ֥וֹטוּ"
          and x140_12.get("he_ref") == "140:13" and x140_12.get("qere") == "יָדַ֗עְתִּי"
          and x140_9.get("he", "").endswith("יְכַסֵּֽמוֹ׃"),
          x140_9.get("he_note", ""))
    x126_4 = vmap_find(data, 126, 4)
    x129_3 = vmap_find(data, 129, 3)
    x139_6 = vmap_find(data, 139, 6)
    x139_16 = vmap_find(data, 139, 16)
    check("126:4 שבותנו→שְׁבִיתֵ֑נוּ · 129:3 למענותם→לְמַעֲנִיתָֽם · 139:6 פלאיה→פְּלִ֣יאָֽה · 139:16 ולא→וְל֖וֹ — four 1:1 ketiv/qere verses (no he_ref, he_note 케티브/케레 only)",
          all("he_ref" not in x and "케티브" in x.get("he_note", "") and "절 번호 차이" not in x.get("he_note", "")
              for x in (x126_4, x129_3, x139_6, x139_16))
          and x126_4.get("ketiv") == "שבותנו" and x126_4.get("qere") == "שְׁבִיתֵ֑נוּ"
          and x129_3.get("ketiv") == "למענותם" and x129_3.get("qere") == "לְמַעֲנִיתָֽם"
          and x139_6.get("ketiv") == "פלאיה" and x139_6.get("qere") == "פְּלִ֣יאָֽה"
          and x139_16.get("ketiv") == "ולא" and x139_16.get("qere") == "וְל֖וֹ",
          f"{x126_4.get('qere')} / {x129_3.get('qere')} / {x139_6.get('qere')} / {x139_16.get('qere')}")
    x123_2 = vmap_find(data, 123, 2)
    x140_13 = vmap_find(data, 140, 13)
    check("123:2 (1:1, no he_ref) keeps the single comma (종의 눈이 그 상전의 손을, 여종의 눈이...) — the only comma in batch 7 · 140:13 (last slot, he_ref '140:14') HE ends אֶת־פָּנֶֽיךָ׃, ko ends 주의 앞에 거하리이다",
          x123_2.get("ko", "").count(",") == 1 and "그 상전의 손을, 여종의 눈이" in x123_2.get("ko", "")
          and x140_13.get("he_ref") == "140:14" and x140_13.get("he", "").endswith("אֶת־פָּנֶֽיךָ׃")
          and x140_13.get("ko", "").endswith("주의 앞에 거하리이다"),
          x140_13.get("he", "")[-20:])

    # --- batch 8 (141..150) spot checks — Psalms complete ---
    ch141_1 = vmap_find(data, 141, 1)
    x141_10 = vmap_find(data, 141, 10)
    check("ch141 is 1:1 with WLC (no he_ref; superscription inside WLC 141:1 ahead of the mid-verse KJV marker): HE starts מִזְמ֗וֹר לְדָ֫וִ֥ד יְהוָ֣ה קְ֭רָאתִיךָ, one sof pasuq (10 slots); 141:10 (last slot) HE ends עַֽד־אֶעֱבֽוֹר׃, ko ends 나는 온전히 면하게 하소서",
          "he_ref" not in ch141_1 and ch141_1.get("he", "").startswith("מִזְמ֗וֹר לְדָ֫וִ֥ד יְהוָ֣ה קְ֭רָאתִיךָ")
          and ch141_1.get("he", "").count(SOF_PASUQ) == 1 and ch141_1.get("he", "").endswith(SOF_PASUQ)
          and len(data["chapters"][140]["verses"]) == 10
          and "he_ref" not in x141_10 and x141_10.get("he", "").endswith("עַֽד־אֶעֱבֽוֹר׃")
          and x141_10.get("ko", "").endswith("나는 온전히 면하게 하소서"),
          ch141_1.get("he", "")[:40])
    ch142_refs = [x.get("he_ref") for x in data["chapters"][141]["verses"]]
    check("ch142 he_ref = 142:1+142:2 then 142:3..142:8 (7 slots — WLC has 8 verses, superscription-only WLC 142:1)",
          ch142_refs == ["142:1+142:2"] + [f"142:{v}" for v in range(3, 9)] and len(ch142_refs) == 7,
          str(ch142_refs))
    x142_1 = vmap_find(data, 142, 1)
    check("142:1 HE = WLC 142:1 표제 (מַשְׂכִּ֥יל לְדָוִ֑ד בִּהְיוֹת֖וֹ בַמְּעָרָ֣ה תְפִלָּֽה׃) joined with WLC 142:2 (ק֭וֹלִי אֶל־יְהוָ֣ה אֶזְעָ֑ק …), 2 sof pasuq, ends אֶתְחַנָּֽן׃, he_note names WLC 142:1와 142:2",
          x142_1.get("he_ref") == "142:1+142:2"
          and x142_1.get("he", "") == "מַשְׂכִּ֥יל לְדָוִ֑ד בִּהְיוֹת֖וֹ בַמְּעָרָ֣ה תְפִלָּֽה׃ ק֭וֹלִי אֶל־יְהוָ֣ה אֶזְעָ֑ק ק֝וֹלִ֗י אֶל־יְהוָ֥ה אֶתְחַנָּֽן׃"
          and x142_1.get("he", "").count(SOF_PASUQ) == 2
          and "WLC 142:1와 142:2" in x142_1.get("he_note", "") and "절 번호 차이" in x142_1.get("he_note", "")
          and x142_1.get("ko", "").startswith("내가 소리 내어 여호와께 부르짖으며"),
          x142_1.get("he_note", ""))
    x142_7 = vmap_find(data, 142, 7)
    check("142:7 (last slot of batch 8's superscription-separate chapter) he_ref '142:8', HE ends תִגְמֹ֣ל עָלָֽי׃, ko ends 의인이 나를 두르리이다",
          x142_7.get("he_ref") == "142:8" and x142_7.get("he", "").endswith("תִגְמֹ֣ל עָלָֽי׃")
          and x142_7.get("ko", "").endswith("의인이 나를 두르리이다")
          and "절 번호 차이" in x142_7.get("he_note", ""),
          x142_7.get("he", "")[-20:])
    ch143_1 = vmap_find(data, 143, 1)
    check("ch143 is 1:1 with WLC (no he_ref; superscription inside WLC 143:1 ahead of the mid-verse KJV marker): HE starts מִזְמ֗וֹר לְדָ֫וִ֥ד יְהוָ֤ה ׀ שְׁמַ֬ע תְּפִלָּתִ֗י, one sof pasuq (12 slots)",
          "he_ref" not in ch143_1 and ch143_1.get("he", "").startswith("מִזְמ֗וֹר לְדָ֫וִ֥ד יְהוָ֤ה ׀ שְׁמַ֬ע תְּפִלָּתִ֗י")
          and ch143_1.get("he", "").count(SOF_PASUQ) == 1 and ch143_1.get("he", "").endswith(SOF_PASUQ)
          and len(data["chapters"][142]["verses"]) == 12,
          ch143_1.get("he", "")[:40])
    x143_6 = vmap_find(data, 143, 6)
    check("143:6 is the one selah verse of batch 8 (1:1, no he_ref): ko ends '(셀라)' (the only parenthesis of 141..150), HE ends לְךָ֣ סֶֽלָה׃, he_note absent",
          "he_ref" not in x143_6 and "he_note" not in x143_6
          and x143_6.get("ko", "").endswith("(셀라)")
          and x143_6.get("he", "").endswith("לְךָ֣ סֶֽלָה׃") and x143_6.get("he", "").count(SOF_PASUQ) == 1,
          x143_6.get("he", "")[-20:])
    ch144_1 = vmap_find(data, 144, 1)
    check("ch144 is 1:1 with WLC (no he_ref; superscription inside WLC 144:1 ahead of the mid-verse KJV marker): HE starts לְדָוִ֨ד ׀ בָּ֘ר֤וּךְ יְהוָ֨ה ׀ צוּרִ֗י (keeps the paseq after לְדָוִ֨ד), one sof pasuq (15 slots)",
          "he_ref" not in ch144_1 and ch144_1.get("he", "").startswith("לְדָוִ֨ד ׀ בָּ֘ר֤וּךְ יְהוָ֨ה ׀ צוּרִ֗י")
          and ch144_1.get("he", "").count(SOF_PASUQ) == 1 and ch144_1.get("he", "").endswith(SOF_PASUQ)
          and len(data["chapters"][143]["verses"]) == 15,
          ch144_1.get("he", "")[:40])
    ch145_1 = vmap_find(data, 145, 1)
    x145_21 = vmap_find(data, 145, 21)
    check("ch145 is 1:1 with WLC (no he_ref; superscription inside WLC 145:1 ahead of the mid-verse KJV marker): HE starts תְּהִלָּ֗ה לְדָ֫וִ֥ד אֲרוֹמִמְךָ֣ אֱלוֹהַ֣י, one sof pasuq (21 slots); 145:21 (last slot) HE ends לְעוֹלָ֥ם וָעֶֽד׃, ko ends 영영히 송축할찌로다",
          "he_ref" not in ch145_1 and ch145_1.get("he", "").startswith("תְּהִלָּ֗ה לְדָ֫וִ֥ד אֲרוֹמִמְךָ֣ אֱלוֹהַ֣י")
          and ch145_1.get("he", "").count(SOF_PASUQ) == 1
          and len(data["chapters"][144]["verses"]) == 21
          and "he_ref" not in x145_21 and x145_21.get("he", "").endswith("לְעוֹלָ֥ם וָעֶֽד׃")
          and x145_21.get("ko", "").endswith("영영히 송축할찌로다"),
          ch145_1.get("he", "")[:40])
    x145_6 = vmap_find(data, 145, 6)
    x147_19 = vmap_find(data, 147, 19)
    x148_2 = vmap_find(data, 148, 2)
    check("145:6 וגדולתיך→וּגְדוּלָּתְךָ֥ · 147:19 דברו→דְּבָרָ֣יו · 148:2 צבאו→צְבָאָֽיו — three 1:1 ketiv/qere verses (no he_ref, he_note 케티브/케레 only)",
          all("he_ref" not in x and "케티브" in x.get("he_note", "") and "절 번호 차이" not in x.get("he_note", "")
              for x in (x145_6, x147_19, x148_2))
          and x145_6.get("ketiv") == "וגדולתיך" and x145_6.get("qere") == "וּגְדוּלָּתְךָ֥"
          and x147_19.get("ketiv") == "דברו" and x147_19.get("qere") == "דְּבָרָ֣יו"
          and x148_2.get("ketiv") == "צבאו" and x148_2.get("qere") == "צְבָאָֽיו"
          and "וּגְדוּלָּתְךָ֥" in x145_6.get("he", "") and "דְּבָרָ֣יו" in x147_19.get("he", "")
          and "צְבָאָֽיו" in x148_2.get("he", ""),
          f"{x145_6.get('qere')} / {x147_19.get('qere')} / {x148_2.get('qere')}")
    for ch_n, word, n_slots in [(146, "הַֽלְלוּ־יָ֡הּ הַלְלִ֥י נַ֝פְשִׁ֗י אֶת־יְהוָֽה׃", 10),
                                (147, "הַ֥לְלוּ יָ֨הּ ׀ כִּי־ט֭וֹב זַמְּרָ֣ה אֱלֹהֵ֑ינוּ", 20),
                                (148, "הַ֥לְלוּ יָ֨הּ ׀ הַֽלְל֣וּ אֶת־יְ֭הוָה מִן־הַשָּׁמַ֑יִם", 14),
                                (149, "הַ֥לְלוּ יָ֨הּ ׀ שִׁ֣ירוּ לַֽ֭יהוָה שִׁ֣יר חָדָ֑שׁ", 9),
                                (150, "הַ֥לְלוּ יָ֨הּ ׀ הַֽלְלוּ־אֵ֥ל בְּקָדְשׁ֑וֹ", 6)]:
        x = vmap_find(data, ch_n, 1)
        check(f"ch{ch_n} has no superscription and no KJV marker: {ch_n}:1 is 1:1 (no he_ref) and HE starts with {word} ({n_slots} slots, no he_ref anywhere in the chapter)",
              "he_ref" not in x and x.get("he", "").startswith(word)
              and len(data["chapters"][ch_n - 1]["verses"]) == n_slots
              and not any("he_ref" in y for y in data["chapters"][ch_n - 1]["verses"]),
              x.get("he", "")[:30])
    x149_8 = vmap_find(data, 149, 8)
    check("149:8 (1:1, no he_ref) keeps the only comma of batch 8 (저희 왕들은 사슬로, 저희 귀인은 철고랑으로 결박하고)",
          "he_ref" not in x149_8 and x149_8.get("ko", "").count(",") == 1
          and "사슬로, 저희 귀인은" in x149_8.get("ko", ""),
          x149_8.get("ko", ""))
    x150_6 = vmap_find(data, 150, 6)
    check("150:6 (last slot of Psalms, 1:1 no he_ref) HE = כֹּ֣ל הַ֭נְּשָׁמָה תְּהַלֵּ֥ל יָ֗הּ הַֽלְלוּ־יָֽהּ׃, ko = 호흡이 있는 자마다 여호와를 찬양할찌어다 할렐루야",
          "he_ref" not in x150_6
          and x150_6.get("he", "") == "כֹּ֣ל הַ֭נְּשָׁמָה תְּהַלֵּ֥ל יָ֗הּ הַֽלְלוּ־יָֽהּ׃"
          and x150_6.get("ko", "") == "호흡이 있는 자마다 여호와를 찬양할찌어다 할렐루야",
          x150_6.get("he", "")[-20:])

    # ketiv/qere summary
    vmap = {(c["chapter"], x["v"]): x for c in data["chapters"] for x in c["verses"]}
    qere_in_data = sorted(ref for ref, x in vmap.items() if "qere" in x)
    expected_qere_refs = sorted(ref for ref in EXPECTED_QERE if ref[0] <= loaded_n)
    check(f"ketiv/qere verses in loaded chapters match expected (Psalms 1..{loaded_n}: {len(expected_qere_refs)} verses / {sum(len(EXPECTED_QERE[r]) for r in expected_qere_refs)} pairs; 10:10, 71:20, 73:2 two pairs each)",
          qere_in_data == expected_qere_refs,
          f"{len(qere_in_data)} vs {len(expected_qere_refs)}")
    check("ketiv/qere pairs total 68 (10:10, 71:20 and 73:2 two pairs each — 65 verses: 47 in 1..100 + 8 in 101..120 + 7 in 121..140 + 3 in 141..150, all one pair each)",
          sum(len(EXPECTED_QERE[r]) for r in expected_qere_refs) == 68
          and len(expected_qere_refs) == 65
          and len(EXPECTED_QERE[(10, 10)]) == 2
          and len(EXPECTED_QERE[(71, 20)]) == 2 and len(EXPECTED_QERE[(73, 2)]) == 2
          and vmap[(10, 10)].get("qere") == "יִדְכֶּ֥ה חֵ֣יל כָּאִֽים",
          str(sum(len(EXPECTED_QERE[r]) for r in expected_qere_refs)))
    for ref in EXPECTED_QERE:
        if ref[0] <= loaded_n:
            x = vmap.get(ref, {})
            ket = " ".join(k for k, _q in EXPECTED_QERE[ref])
            qer = " ".join(q for _k, q in EXPECTED_QERE[ref])
            check(f"{ref[0]}:{ref[1]} is a ketiv/qere verse (ketiv {ket} · qere {qer} · he_note)",
                  x.get("ketiv") == ket and x.get("qere") == qer and "케티브" in x.get("he_note", "")
                  and all(q in x.get("he", "") for q in qer.split()),
                  str(x.get("ketiv")))
    ketiv_only_in_data = sorted(ref for ref, x in vmap.items() if "ketiv" in x and "qere" not in x)
    check("ketiv-only (empty qere) verses in loaded chapters: none",
          ketiv_only_in_data == [], f"{ketiv_only_in_data}")
    qere_only_in_data = sorted(ref for ref, x in vmap.items() if ref in EXPECTED_QERE_ONLY and ref[0] <= loaded_n)
    check("qere-only verses in loaded chapters: none", qere_only_in_data == [], str(qere_only_in_data))

    # punctuation / selah
    paren_verses = sorted(ref for ref, x in vmap.items() if x.get("ko") is not None and ("(" in x["ko"] or ")" in x["ko"]))
    check(f"parentheses: {len(EXPECTED_PAREN_VERSES)} verses, all '(셀라)' (1..20: 9 · 21..40: 8 · 41..60: 19 · 61..80: 16 · 81..100: 14 · 101..120: 0 · 121..140: 3 — 140:3·5·8 · 141..150: 1 — 143:6)",
          paren_verses == sorted(EXPECTED_PAREN_VERSES)
          and sum(x["ko"].count("(") for x in vmap.values() if x.get("ko")) == len(EXPECTED_PAREN_VERSES)
          and sum(x["ko"].count(")") for x in vmap.values() if x.get("ko")) == len(EXPECTED_PAREN_VERSES)
          and all("셀라" in vmap[r]["ko"] for r in paren_verses),
          str(paren_verses))
    comma_verses = sorted(ref for ref, x in vmap.items() if x.get("ko") is not None and "," in x["ko"])
    comma_total = sum(x["ko"].count(",") for x in vmap.values() if x.get("ko"))
    check(f"commas: {len(EXPECTED_COMMA_VERSES)} verses, {EXPECTED_COMMA_TOTAL} commas total — kept verbatim (57:8, 77:7, 77:8, 84:3, 108:2, 116:8 and 116:19 have two)",
          comma_verses == sorted(EXPECTED_COMMA_VERSES) and comma_total == EXPECTED_COMMA_TOTAL,
          f"{comma_verses} / {comma_total}")
    expected_period = sorted(r for r in EXPECTED_PERIOD_VERSES if r[0] <= loaded_n)
    period_verses = sorted(ref for ref, x in vmap.items() if x.get("ko") and "." in x["ko"])
    check(f"period '.': exactly {expected_period} (72:19 — 아멘 아멘. 이새의 아들 다윗의 기도가 필하다, printed KRV 1961 period)",
          period_verses == expected_period
          and vmap.get((72, 19), {}).get("ko", "").count(".") == 1,
          str(period_verses))
    for label, chars, exp in [("square bracket", ["[", "]"], EXPECTED_BRACKET_VERSES),
                              ("ellipsis", ["…", "......", "..."], EXPECTED_ELLIPSIS_VERSES),
                              ("낫표", ["「", "」", "『", "』"], EXPECTED_QUOTE_VERSES)]:
        found = sorted(ref for ref, x in vmap.items() if x.get("ko") and any(c in x["ko"] for c in chars))
        check(f"no {label} in Psalms 1..{loaded_n} Korean text",
              found == sorted(r for r in exp if r[0] <= loaded_n), str(found[:5]))
    selah_ko = sorted(ref for ref, x in vmap.items() if x.get("ko") and "셀라" in x["ko"])
    check(f"셀라 appears in {len(EXPECTED_SELAH_SLOTS)} Korean verses (1..20: 9 · 21..40: 8 · 41..60: 19 · 61..80: 16 · 81..100: 14 · 101..120: 0 · 121..140: 3 — 140:3·5·8 · 141..150: 1 — 143:6)",
          selah_ko == sorted(EXPECTED_SELAH_SLOTS), str(selah_ko))
    selah_he = []
    for ref, x in vmap.items():
        words = [he_letters(w) for w in x["he"].replace(MAQQEF, " ").replace(PASEQ, " ").split()]
        if "סלה" in words:
            selah_he.append(ref)
    expected_selah_he = sorted(EXPECTED_SELAH_SLOTS + [r for r in EXPECTED_SELAH_WLC_EXTRA_SLOTS if r[0] <= loaded_n])
    check(f"Hebrew סֶלָה appears in {len(expected_selah_he)} slots = the {len(EXPECTED_SELAH_SLOTS)} Korean '(셀라)' verses + slot 68:19 (WLC 68:20 — Hebrew ends סֶֽלָה׃, Korean has no '(셀라)'; explicit exception)",
          sorted(selah_he) == expected_selah_he, str(sorted(selah_he)))

    # per-chapter paseq / maqqef counts
    paseq_by_ch = [sum(1 for x in c["verses"] if PASEQ in x["he"]) for c in data["chapters"]]
    maqqef_by_ch = [sum(1 for x in c["verses"] if MAQQEF in x["he"]) for c in data["chapters"]]
    check(f"paseq verses by chapter 1..{loaded_n} match pinned counts",
          paseq_by_ch == EXPECTED_PASEQ_BY_CHAPTER, str(paseq_by_ch))
    check(f"maqqef slots by chapter 1..{loaded_n} match pinned counts",
          maqqef_by_ch == EXPECTED_MAQQEF_BY_CHAPTER, str(maqqef_by_ch))

    # chapter-level summary checks
    check(f"chapters 1..{loaded_n} slot counts = KRV counts (1..20 sum 252 + 21..40 sum 351 + 41..60 sum 277 + 61..80 sum 397 + 81..100 sum 294 + 101..120 sum 567 + 121..140 sum 195 + 141..150 sum 124 = 2,457)",
          [c["verse_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n]
          and [c["ko_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n]
          and [c["he_count"] for c in data["chapters"]] == EXPECTED_KRV_CHAPTER_VERSE_COUNTS[:loaded_n]
          and sum(c["verse_count"] for c in data["chapters"]) == 2457
          and sum(c["verse_count"] for c in data["chapters"][:20]) == 252
          and sum(c["verse_count"] for c in data["chapters"][20:40]) == 351
          and sum(c["verse_count"] for c in data["chapters"][40:60]) == 277
          and sum(c["verse_count"] for c in data["chapters"][60:80]) == 397
          and sum(c["verse_count"] for c in data["chapters"][80:100]) == 294
          and sum(c["verse_count"] for c in data["chapters"][100:120]) == 567
          and sum(c["verse_count"] for c in data["chapters"][120:140]) == 195
          and sum(c["verse_count"] for c in data["chapters"][140:150]) == 124
          and all(c["omitted_ko_verses"] == [] for c in data["chapters"]),
          str([c["verse_count"] for c in data["chapters"]]))
    check("58 superscription-only chapters (1..20: 12 = 171 · 21..40: 9 = 166 · 41..60: 14 = 202 · 61..80: 13 = 198 · 81..100: 6 = 129 · 101..120: 2 = 41 [102 = 28, 108 = 13] · 121..140: 1 = 13 [140 = 13] · 141..150: 1 = 7 [142 = 7]) carry he_ref on every slot: 927 = 171 + 166 + 202 + 198 + 129 + 41 + 13 + 7, plus 4 three-part merged chapters (51·52·54·60 = 47 slots), slot 72:19 (WLC 72:19+72:20), the 13 shifted slots of ch92 (92:1 = WLC 92:1+92:2+92:3+92:4, 92:4..15 = WLC 92:5..16), slot 105:5 (WLC 105:5+105:6) and the 7 ch142 slots → 989 he_ref slots",
          sum(c["verse_count"] for c in data["chapters"] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 927
          and sum(c["verse_count"] for c in data["chapters"][:20] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 171
          and sum(c["verse_count"] for c in data["chapters"][20:40] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 166
          and sum(c["verse_count"] for c in data["chapters"][40:60] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 202
          and sum(c["verse_count"] for c in data["chapters"][60:80] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 198
          and sum(c["verse_count"] for c in data["chapters"][80:100] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 129
          and sum(c["verse_count"] for c in data["chapters"][100:120] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 41
          and sum(c["verse_count"] for c in data["chapters"][120:140] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 13
          and sum(c["verse_count"] for c in data["chapters"][140:150] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS) == 7
          and sum(c["verse_count"] for c in data["chapters"] if c["chapter"] in SUPERSCRIPTION_THREE_PART_CHAPTERS) == 47
          and all("he_ref" in x for c in data["chapters"] if c["chapter"] in SUPERSCRIPTION_SEPARATE_CHAPTERS for x in c["verses"])
          and all("he_ref" in x for c in data["chapters"] if c["chapter"] in SUPERSCRIPTION_THREE_PART_CHAPTERS for x in c["verses"])
          and vmap[(72, 19)].get("he_ref") == "72:19+72:20"
          and all("he_ref" in x for x in data["chapters"][91]["verses"])
          and vmap[(92, 1)].get("he_ref") == "92:1+92:2+92:3+92:4"
          and vmap[(105, 5)].get("he_ref") == "105:5+105:6"
          and sum(1 for c in data["chapters"] for x in c["verses"] if "he_ref" in x) == 989
          and sum(1 for c in data["chapters"] for x in c["verses"] if "he_note" in x) == 1023,
          str(sum(1 for c in data["chapters"] for x in c["verses"] if "he_ref" in x)))
    check("he_note count 1023 = 989 he_ref slots + 34 ketiv/qere-only slots without he_ref (10:5, 10:10, 10:12, 11:1, 17:11, 17:14, 24:6, 26:2, 66:7, 71:12, 71:20, 72:17, 73:2, 73:10, 73:16, 74:6, 74:11, 79:10, 90:8, 100:3, 101:5, 105:18, 105:28, 106:45, 119:79, 119:147, 119:161, 126:4, 129:3, 139:6, 139:16, 145:6, 147:19, 148:2)",
          sum(1 for c in data["chapters"] for x in c["verses"] if "he_note" in x) == 1023
          and sorted(ref for ref, x in vmap.items() if "he_note" in x and "he_ref" not in x)
          == [(10, 5), (10, 10), (10, 12), (11, 1), (17, 11), (17, 14), (24, 6), (26, 2),
              (66, 7), (71, 12), (71, 20), (72, 17), (73, 2), (73, 10), (73, 16),
              (74, 6), (74, 11), (79, 10), (90, 8), (100, 3),
              (101, 5), (105, 18), (105, 28), (106, 45), (119, 79), (119, 147), (119, 161),
              (126, 4), (129, 3), (139, 6), (139, 16),
              (145, 6), (147, 19), (148, 2)],
          str(sorted(ref for ref, x in vmap.items() if "he_note" in x and "he_ref" not in x)))
    check("batch 8 (chapters 1..150 — Psalms complete): 2,457 slots, 2,457 KRV, 2,527 WLC verses mapped (2,528 part refs), is_partial false, total_chapters 150",
          total_slots == 2457 and total_ko == 2457 and total_he == 2457
          and sum(len(wlc_parts_for(c["chapter"], x["v"])) for c in data["chapters"] for x in c["verses"]) == 2528
          and loaded_n == 150 and data["book"]["is_partial"] is False and data["book"]["total_chapters"] == 150
          and data["counts"]["ko_omitted"] == [] and data["counts"]["verse_slots"] == 2457,
          f"{loaded_n} chapters, {total_slots} slots, ko={total_ko}, he={total_he}, is_partial={data['book']['is_partial']}")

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
