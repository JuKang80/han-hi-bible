# 마태복음 한·히 대조 웹뷰 (마태복음 1~28장)

**시안 1 — 강단 OLED 블랙** 디자인으로 마태복음 1~28장을 절 단위 1:1로 대조해 읽는 정적 웹뷰입니다.
구약은 첫 권 **창세기 1~30장(전 50장 중)** · **WLC 원문(`원문` 배지)** 으로 먼저 수록했습니다(상세: [docs/gen-1-10-sequential.md](gen-1-10-sequential.md) · [docs/gen-11-20-sequential.md](gen-11-20-sequential.md) · [docs/gen-21-30-sequential.md](gen-21-30-sequential.md)).
이 문서는 2026-12-28 기준 구현(HTML·CSS·JS·데이터·빌드/검증 스크립트)의 구조와 검증 기준을 정리합니다.

## 구성 파일

```text
index.html                    # 리더 화면 + 정보 모달 + PPT 모드 오버레이 (루트 진입점)
css/oled.css                  # 강단 OLED 블랙 테마 · 반응형 레이아웃 · PPT 모드 스타일
js/core.js                    # 공용 상수·DOM 도우미 (니쿠드 제거, 요소 생성, 절 본문, 토스트, 절 나누기)
js/app.js                     # 장 이동, 표시 모드, 니쿠드, 글자 크기, 책갈피, 키보드, 데이터 로드
js/ppt.js                     # 교회 TV PPT 모드 (1~4절 자동 맞춤, 암전, 장 이동)
data/index.json               # 책 목록 (창세기 1~30장(전 50장 중, is_partial), 마태복음 28장, 마가복음 16장, 누가복음 24장, 요한복음 21장, 사도행전 28장, 로마서 16장, 고린도전서 16장, 고린도후서 13장, 갈라디아서 6장, 에베소서 6장, 빌립보서 4장, 골로새서 4장, 데살로니가전서 5장, 데살로니가후서 3장, 디모데전서 6장, 디모데후서 4장, 디도서 3장, 빌레몬서 1장, 히브리서 13장, 야고보서 5장, 베드로전서 5장, 베드로후서 3장, 요한일서 5장, 요한이서 1장, 요한삼서 1장, 유다서 1장, 요한계시록 22장 — GEN이 신약 앞)
data/books/gen.json           # 창세기 1~30장 본문 (절별 ko/he, WLC 원문, docs/gen-21-30-sequential.md)
data/books/mat.json           # 마태복음 1~28장 본문 (절별 ko/he)
data/books/mrk.json           # 마가복음 1~16장 본문 (절별 ko/he, docs/mark-sequential.md)
data/books/luk.json           # 누가복음 1~24장 본문 (절별 ko/he, docs/luke-sequential.md)
data/books/jhn.json           # 요한복음 1~21장 본문 (절별 ko/he, docs/john-sequential.md)
data/books/act.json           # 사도행전 1~28장 본문 (절별 ko/he, docs/acts-sequential.md)
data/books/rom.json           # 로마서 1~16장 본문 (절별 ko/he, docs/romans-sequential.md)
data/books/1co.json           # 고린도전서 1~16장 본문 (절별 ko/he, docs/1cor-sequential.md)
data/books/2co.json           # 고린도후서 1~13장 본문 (절별 ko/he, docs/2cor-sequential.md)
data/books/gal.json           # 갈라디아서 1~6장 본문 (절별 ko/he, docs/gal-sequential.md)
data/books/eph.json           # 에베소서 1~6장 본문 (절별 ko/he, docs/eph-sequential.md)
data/books/php.json           # 빌립보서 1~4장 본문 (절별 ko/he, docs/php-sequential.md)
data/books/col.json           # 골로새서 1~4장 본문 (절별 ko/he, docs/col-sequential.md)
data/books/1th.json           # 데살로니가전서 1~5장 본문 (절별 ko/he, docs/1th-sequential.md)
data/books/2th.json           # 데살로니가후서 1~3장 본문 (절별 ko/he, docs/2th-sequential.md)
data/books/1ti.json           # 디모데전서 1~6장 본문 (절별 ko/he, docs/1ti-sequential.md)
data/books/2ti.json           # 디모데후서 1~4장 본문 (절별 ko/he, docs/2ti-sequential.md)
data/books/tit.json           # 디도서 1~3장 본문 (절별 ko/he, docs/tit-sequential.md)
data/books/phm.json           # 빌레몬서 1장 본문 (절별 ko/he, docs/phm-sequential.md)
data/books/heb.json           # 히브리서 1~13장 본문 (절별 ko/he, docs/heb-sequential.md)
data/books/jas.json           # 야고보서 1~5장 본문 (절별 ko/he, docs/jas-sequential.md)
data/books/1pe.json           # 베드로전서 1~5장 본문 (절별 ko/he, docs/1pe-sequential.md)
data/books/2pe.json           # 베드로후서 1~3장 본문 (절별 ko/he, docs/2pe-sequential.md)
data/books/1jn.json           # 요한일서 1~5장 본문 (절별 ko/he, docs/1jn-sequential.md)
data/books/2jn.json           # 요한이서 1장 본문 (절별 ko/he, docs/2jn-sequential.md)
data/books/3jn.json           # 요한삼서 1장 본문 (절별 ko/he, docs/3jn-sequential.md)
data/books/jud.json           # 유다서 1장 본문 (절별 ko/he, docs/jud-sequential.md)
data/books/rev.json           # 요한계시록 1~22장 본문 (절별 ko/he, docs/rev-sequential.md)
scripts/build_gen_data.py      # 창세기 1~N장 재생성 (--upto 30, WLC 원천, index.json GEN 항목)
scripts/verify_gen_data.py     # 창세기 수록 장 전체 무결성 감사 (NT 27권 index 항목 무변경 포함)
scripts/build_matthew_data.py # 원천 SQLite + OSIS → data/books/mat.json 재생성
scripts/verify_matthew_data.py# 마태복음 데이터 무결성 자동 감사 (절 수·원문 일치·금지 판본 0건)
scripts/build_mark_data.py    # 마가복음 1~N장 재생성 (--upto 16, index.json MRK 항목)
scripts/verify_mark_data.py   # 마가복음 수록 장 전체 무결성 감사
scripts/build_luke_data.py    # 누가복음 1~N장 재생성 (--upto 24, index.json LUK 항목)
scripts/verify_luke_data.py   # 누가복음 수록 장 전체 무결성 감사
scripts/build_john_data.py    # 요한복음 1~N장 재생성 (--upto 21, index.json JHN 항목)
scripts/verify_john_data.py   # 요한복음 수록 장 전체 무결성 감사
scripts/build_acts_data.py    # 사도행전 1~N장 재생성 (--upto 28, index.json ACT 항목)
scripts/verify_acts_data.py   # 사도행전 수록 장 전체 무결성 감사
scripts/build_romans_data.py  # 로마서 1~N장 재생성 (--upto 16, index.json ROM 항목)
scripts/verify_romans_data.py # 로마서 수록 장 전체 무결성 감사
scripts/build_1cor_data.py    # 고린도전서 1~N장 재생성 (--upto 16, index.json 1CO 항목)
scripts/verify_1cor_data.py   # 고린도전서 수록 장 전체 무결성 감사
scripts/build_2cor_data.py    # 고린도후서 1~N장 재생성 (--upto 13, index.json 2CO 항목)
scripts/verify_2cor_data.py   # 고린도후서 수록 장 전체 무결성 감사
scripts/build_gal_data.py     # 갈라디아서 1~N장 재생성 (--upto 6, index.json GAL 항목)
scripts/verify_gal_data.py    # 갈라디아서 수록 장 전체 무결성 감사
scripts/build_eph_data.py     # 에베소서 1~N장 재생성 (--upto 6, index.json EPH 항목)
scripts/verify_eph_data.py    # 에베소서 수록 장 전체 무결성 감사
scripts/build_php_data.py     # 빌립보서 1~N장 재생성 (--upto 4, index.json PHP 항목)
scripts/verify_php_data.py    # 빌립보서 수록 장 전체 무결성 감사
scripts/build_col_data.py     # 골로새서 1~N장 재생성 (--upto 4, index.json COL 항목)
scripts/verify_col_data.py    # 골로새서 수록 장 전체 무결성 감사
scripts/build_1th_data.py     # 데살로니가전서 1~N장 재생성 (--upto 5, index.json 1TH 항목)
scripts/verify_1th_data.py    # 데살로니가전서 수록 장 전체 무결성 감사
scripts/build_2th_data.py     # 데살로니가후서 1~N장 재생성 (--upto 3, index.json 2TH 항목)
scripts/verify_2th_data.py    # 데살로니가후서 수록 장 전체 무결성 감사
scripts/build_1ti_data.py     # 디모데전서 1~N장 재생성 (--upto 6, index.json 1TI 항목)
scripts/verify_1ti_data.py    # 디모데전서 수록 장 전체 무결성 감사
scripts/build_2ti_data.py     # 디모데후서 1~N장 재생성 (--upto 4, index.json 2TI 항목)
scripts/verify_2ti_data.py    # 디모데후서 수록 장 전체 무결성 감사
scripts/build_tit_data.py     # 디도서 1~N장 재생성 (--upto 3, index.json TIT 항목)
scripts/verify_tit_data.py    # 디도서 수록 장 전체 무결성 감사
scripts/build_phm_data.py     # 빌레몬서 1~N장 재생성 (--upto 1, index.json PHM 항목)
scripts/verify_phm_data.py    # 빌레몬서 수록 장 전체 무결성 감사
scripts/build_heb_data.py     # 히브리서 1~N장 재생성 (--upto 13, index.json HEB 항목)
scripts/verify_heb_data.py    # 히브리서 수록 장 전체 무결성 감사
scripts/build_jas_data.py     # 야고보서 1~N장 재생성 (--upto 5, index.json JAS 항목)
scripts/verify_jas_data.py    # 야고보서 수록 장 전체 무결성 감사
scripts/build_1pe_data.py     # 베드로전서 1~N장 재생성 (--upto 5, index.json 1PE 항목)
scripts/verify_1pe_data.py    # 베드로전서 수록 장 전체 무결성 감사
scripts/build_2pe_data.py     # 베드로후서 1~N장 재생성 (--upto 3, index.json 2PE 항목)
scripts/verify_2pe_data.py    # 베드로후서 수록 장 전체 무결성 감사
scripts/build_1jn_data.py     # 요한일서 1~N장 재생성 (--upto 5, index.json 1JN 항목)
scripts/verify_1jn_data.py    # 요한일서 수록 장 전체 무결성 감사
scripts/build_2jn_data.py     # 요한이서 1~N장 재생성 (--upto 1, index.json 2JN 항목)
scripts/verify_2jn_data.py    # 요한이서 수록 장 전체 무결성 감사
scripts/build_3jn_data.py     # 요한삼서 1~N장 재생성 (--upto 1, index.json 3JN 항목)
scripts/verify_3jn_data.py    # 요한삼서 수록 장 전체 무결성 감사
scripts/build_jud_data.py      # 유다서 1~N장 재생성 (--upto 1, index.json JUD 항목)
scripts/verify_jud_data.py     # 유다서 수록 장 전체 무결성 감사
scripts/build_rev_data.py      # 요한계시록 1~N장 재생성 (--upto 22, index.json REV 항목)
scripts/verify_rev_data.py     # 요한계시록 수록 장 전체 무결성 감사
docs/matthew-webview.md       # 이 문서
docs/gen-21-30-sequential.md   # 창세기 21~30장 수록 절차 (구약 WLC 원문, 세 번째 묶음)
docs/gen-11-20-sequential.md   # 창세기 11~20장 수록 절차 (구약 WLC 원문, 두 번째 묶음)
docs/gen-1-10-sequential.md   # 창세기 1~10장 수록 절차 (구약 WLC 원문, 첫 묶음)
docs/mark-sequential.md       # 마가복음 장 순서 수록 절차
docs/luke-sequential.md       # 누가복음 장 순서 수록 절차
docs/john-sequential.md       # 요한복음 장 순서 수록 절차
docs/acts-sequential.md       # 사도행전 장 순서 수록 절차
docs/romans-sequential.md     # 로마서 장 순서 수록 절차
docs/1cor-sequential.md       # 고린도전서 장 순서 수록 절차
docs/2cor-sequential.md       # 고린도후서 장 순서 수록 절차
docs/gal-sequential.md        # 갈라디아서 장 순서 수록 절차
docs/eph-sequential.md        # 에베소서 장 순서 수록 절차
docs/php-sequential.md        # 빌립보서 장 순서 수록 절차
docs/col-sequential.md        # 골로새서 장 순서 수록 절차
docs/1th-sequential.md        # 데살로니가전서 장 순서 수록 절차
docs/2th-sequential.md        # 데살로니가후서 장 순서 수록 절차
docs/1ti-sequential.md        # 디모데전서 장 순서 수록 절차
docs/2ti-sequential.md        # 디모데후서 장 순서 수록 절차
docs/tit-sequential.md        # 디도서 장 순서 수록 절차
docs/phm-sequential.md        # 빌레몬서 장 순서 수록 절차
docs/heb-sequential.md        # 히브리서 장 순서 수록 절차
docs/jas-sequential.md        # 야고보서 장 순서 수록 절차
docs/1pe-sequential.md        # 베드로전서 장 순서 수록 절차
docs/2pe-sequential.md        # 베드로후서 장 순서 수록 절차
docs/1jn-sequential.md        # 요한일서 장 순서 수록 절차
docs/2jn-sequential.md        # 요한이서 장 순서 수록 절차
docs/3jn-sequential.md        # 요한삼서 장 순서 수록 절차
docs/jud-sequential.md        # 유다서 장 순서 수록 절차
docs/rev-sequential.md        # 요한계시록 장 순서 수록 절차
```

모든 자산 경로는 상대 경로(`./data/...`, `css/oled.css`, `js/core.js`, `js/app.js`, `js/ppt.js`)라서 GitHub Pages 하위 경로(`/han-hi-bible/`)에서도 그대로 동작합니다.

## 데이터 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 원천 `crizin/bible-db`, source SHA-256 `fd4078…63c1`) | 저작재산권 소멸(2011-12-31) · 성명표시권(대한성서공회 / 개역한글판(1961)) · 동일성유지권(본문 수정 금지) |
| 히브리어(신약) | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** (헬라어 원전을 옮긴 2차 번역본) |
| 히브리어(구약) | **Westminster Leningrad Codex (WLC 4.20)** · `openscriptures/morphhb` `wlc/Gen.xml` (commit `2408955`, SHA-256 `0526e5…6449`) | Public Domain(WLC 원문) · OSHB CC BY 4.0 표기 · **`원문` 배지** (번역본 아님) |

### 구약(창세기 1~30장) 절 정렬

- 전 50장 중 **1~30장**: **874절 자리** — 개역한글(1961) 874절 · WLC 원문 874절 · 개역한글 미수록 0절, 절 번호 1:1 차이 없음(1~10장 267절 + 11~20장 247절 + 21~30장 360절; 장별 31, 25, 24, 26, 32, 22, 24, 22, 29, 32, 32, 20, 18, 24, 21, 16, 27, 33, 38, 18, 34, 24, 20, 67, 34, 35, 46, 22, 35, 43).
- 케티브/케레 아홉 곳(8:17·13:3·14:2·14:8·24:33·25:23·27:3·27:29·30:11)이 있어 본문(`he`)에는 읽는 말(케레)을 싣고, 절 객체에 `ketiv`·`qere`·`he_note`를 남겼습니다.
- 부분 수록 표시: `book.total_chapters = 50`, `book.is_partial = true`, `index.json`의 GEN 항목도 같은 필드. 자세한 원천 대조·표기 규칙은 [docs/gen-21-30-sequential.md](gen-21-30-sequential.md)를 봅니다.

### 절 수와 빠진 절 처리

- 전체 자리: **1,071절** (마태복음 1~28장, 절 번호 1:1 정렬)
- 한글 개역한글(1961): **1,068절** — 원천 데이터에서 `(없음)` 자리표시로 빠진 3개 절이 있습니다.
- 히브리어 Delitzsch: **1,071절**
- 개역한글(1961)에 없는 3개 절: **마태복음 17:21, 18:11, 23:14**

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 25 | 25 | — |
| 2 | 23 | 23 | — |
| 3 | 17 | 17 | — |
| 4 | 25 | 25 | — |
| 5 | 48 | 48 | — |
| 6 | 34 | 34 | — |
| 7 | 29 | 29 | — |
| 8 | 34 | 34 | — |
| 9 | 38 | 38 | — |
| 10 | 42 | 42 | — |
| 11 | 30 | 30 | — |
| 12 | 50 | 50 | — |
| 13 | 58 | 58 | — |
| 14 | 36 | 36 | — |
| 15 | 39 | 39 | — |
| 16 | 28 | 28 | — |
| 17 | 26 | 27 | 17:21 개역한글 미수록 |
| 18 | 34 | 35 | 18:11 개역한글 미수록 |
| 19 | 30 | 30 | — |
| 20 | 34 | 34 | — |
| 21 | 46 | 46 | — |
| 22 | 46 | 46 | — |
| 23 | 38 | 39 | 23:14 개역한글 미수록 |
| 24 | 51 | 51 | — |
| 25 | 46 | 46 | — |
| 26 | 75 | 75 | — |
| 27 | 66 | 66 | — |
| 28 | 20 | 20 | — |
| **합계** | **1,068** | **1,071** | 1,071 절 자리 |

빠진 3개 절은 데이터에서 `ko: null`, `ko_omitted: true`, `ko_note: "개역한글(1961)에 수록되지 않은 절입니다."`로 명시하고, 화면에는 히브리어 본문만 두고 한글 칸에 그 안내 문구를 표시합니다(어느 판본도 임의로 더하거나 지우지 않음). `null`·`undefined` 문자열이 화면에 노출되지 않습니다.

## 재생성과 검증

```bash
python3 scripts/build_matthew_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --out data/books/mat.json --index data/index.json

python3 scripts/verify_matthew_data.py \
  --data data/books/mat.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

빌드 스크립트는 Delitzsch `base.osis` SHA-256과 절 수(1,068/1,071), 빠진 절 목록(17:21, 18:11, 23:14)을 상수로 고정해 확인하고, 한글 본문은 저본 그대로(공백·철자 수정 없이) 저장합니다. `verify_matthew_data.py`는 28개 장 전수를 표로 출력하며 구조, 결측, 히브리어 문자/니쿠드, SQLite·OSIS 원문 일치, 금지 판본 문자열 0건을 검사합니다.

## 화면과 기능

- **디자인**: 순수 블랙 `#000000` · 한글 `#F5F5F7` · 히브리어 `#FFE08A` · 강조 `#E9B96C`
- **책 전환**: 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books`를 버튼으로 표시 — 창세기(30/50장, 전 50장 중 1~30장) ↔ 마태복음(28장) ↔ 마가복음(16장) ↔ 누가복음(24장) ↔ 요한복음(21장) ↔ 사도행전(28장) ↔ 로마서(16장) ↔ 고린도전서(16장) ↔ 고린도후서(13장) ↔ 갈라디아서(6장) ↔ 에베소서(6장) ↔ 빌립보서(4장) ↔ 골로새서(4장) ↔ 데살로니가전서(5장) ↔ 데살로니가후서(3장) ↔ 디모데전서(6장) ↔ 디모데후서(4장) ↔ 디도서(3장) ↔ 빌레몬서(1장) ↔ 히브리서(13장) ↔ 야고보서(5장) ↔ 베드로전서(5장) ↔ 베드로후서(3장) ↔ 요한일서(5장) ↔ 요한이서(1장) ↔ 요한삼서(1장) ↔ 유다서(1장) ↔ 요한계시록(22장). 책별로 읽던 위치를 따로 저장(기본 진입 책은 기존대로 마태복음)
- **상단 고정 바**: 장 선택 버튼(모바일 드로어 / PC 좌측 사이드바), 절 수, **히브리어 판본 배지**(구약 책은 `원문`, 신약 책은 `번역본`), `📺 PPT 모드`. 사이드바·열 머리글·PPT 우상단 라벨도 구약은 `WLC (레닌그라드 사본)`, 신약은 `Delitzsch 1877/1892`로 바뀝니다
- **표시 언어**: `한글+히브리어` / `한글만` / `히브리어만` (`html[data-lang]`로 전환)
- **니쿠드 ON/OFF**: OFF일 때 히브리어 조합 부호(U+0591–U+05BD, U+05BF, U+05C1–05C2, U+05C4–05C5, U+05C7)만 제거. 마카프(`־`, U+05BE)와 소프 파수크(`׃`, U+05C3) 문장부호는 보존
- **글자 크기**: `A−` / `A+` (단계 −3~+5, `--fstep` CSS 변수, `localStorage` 저장)
- **책갈피**: 절 오른쪽 ☆/★ 토글, `localStorage`(`hhb.bookmarks.v1`) 저장, 사이드바 목록에서 이동/삭제, `★ 책갈피만` 필터
- **키보드(PC)**: `←` / `→` 이전·다음 장. 입력 요소·모달·모바일 드로어 포커스 안에서는 가로채지 않음
- **정보 모달**: 출처·라이선스·**구약 WLC 원문 / 신약 Delitzsch 번역본** 설명(현재 책에 맞는 절만 표시), 절 정렬 및 빠진 절 안내, 조작 방법
- **PPT 모드**: `#000` 풀스크린, `1~4절` 자동 맞춤(`fitSlide()` 이진 탐색), 좌우 18vw 터치 존, 2.5초 자동 숨김 컨트롤 바, 키보드 `←`/`→`/`Space`·`B`(암전)·`1~4`(절 수)·`[`/`]`(이전/다음 장)·`Home`/`End`·`Esc`(종료), 컨트롤 바의 `이전 장`/`다음 장` 버튼, 장 경계 자동 이동, **히브리어 판본 표시**(구약 `원문` WLC / 신약 `번역본` Delitzsch, 우상단, 한글만 모드에서는 숨김)
- **히브리어 표기**: 항상 `dir="rtl" lang="he"`, `unicode-bidi: isolate`, `direction: rtl; text-align: right`

## 반응형 레이아웃 (모바일 ↔ PC 동적 전환)

| 구간 | 레이아웃 |
| --- | --- |
| `< 600px` (모바일, 예: 360·390) | 1열 스택 — 절 번호 옆에 한글, 그 아래 히브리어(RTL). 사이드바는 드로어, 5열 장 그리드 |
| `600–899px` (태블릿 세로, 예: 768) | 1열 스택 유지, 여백·본문 크기 확대 |
| `≥ 900px` (PC/가로, 예: 1280·1920) | **2단 좌우 1:1** — 왼쪽 개역한글, 오른쪽 히브리어(구분선). 상단 `절 / 개역한글 / 히브리어` 열 머리글 고정 |
| `≥ 1024px` | 좌측 장 선택(1~28, 5열) · 책갈피 사이드바 상시 표시, 상단 바 1줄 |
| `≥ 1400px` | 본문 글자 크기 추가 확대 (한글 22px · 히브리어 29px 기본) |

- `clamp()`·CSS Grid·미디어 쿼리로 폭에 따라 글자·여백·열이 연속적으로 조정되며 360·390·768·1280·1920px 모두 가로 넘침이 없습니다.
- 스티키 헤더의 실제 높이를 JS로 측정해 `--hdr-h`, `--sub-h`에 넣고 절 `scroll-margin-top`에 반영하므로, 장 이동·책갈피 점프한 절이 헤더에 가리지 않습니다.
- 모바일은 `100dvh`, `env(safe-area-inset-*)`를 사용하고, 입력 요소가 없어(버튼·텍스트만) iOS 자동 확대 대상이 없습니다.
- 인터랙티브 요소는 모바일에서 최소 40~44px 터치 영역과 `:focus-visible` 아웃라인을 가집니다.

## 안전성·접근성 메모

- 동적 텍스트는 모두 `textContent`로만 기록합니다(데이터에 HTML 문자열이 들어도 실행·생성되지 않음).
- `localStorage` 접근은 전부 `try/catch`로 감싸 프라이빗 모드·인앱 웹뷰에서도 동작합니다.
- 아이콘은 인라인 SVG data URI 파비콘이라 별도 요청·404가 없습니다.
- `theme-color #000000`, `color-scheme: dark`, `viewport-fit=cover` 메타를 포함합니다.

## 검증 요약 (2026-12-28)

- 구약 창세기 1~30장 `verify_gen_data.py`: **171/171 통과** (874절 자리, 한글 874, WLC 874, 금지 판본 0건, 케티브/케레 8:17·13:3·14:2·14:8·24:33·25:23·27:3·27:29·30:11, NT 27권 index 항목 무변경)
- 신약 27권 `verify_*_data.py` 회귀: **27/27 통과**, `data/books/*.json` 27개 blob SHA `main`과 동일
- Playwright 스모크(데스크톱 1280×900 + 모바일 390×844): **157/157 통과** — 창세기 1~30장 전환, `원문` WLC 배지·`번역본` Delitzsch 배지, 정보 모달, 8:17·13:3·14:2·14:8·24:33·25:23·27:3·27:29·30:11 케레, 23:19 괄호·24:3·24:38·30:29 쉼표, PPT 모드, 신약 27권 전환 회귀, 콘솔·페이지·요청 오류 0
- 아래 마태복음 검증은 2026-12-27 기준입니다.

- 데이터 감사 `verify_matthew_data.py`: 31/31 통과 (1,071 자리, 한글 1,068, 히브리어 1,071, 금지 판본 0건, 원문 일치)
- Playwright(Chromium headless) E2E: **153/153 통과** — 장 선택(1·5·6·17·28), 표시 언어, 니쿠드, 글자 크기, 책갈피 저장·새로고침 유지·점프·필터·삭제, 키보드 이동 및 포커스 안전, 정보 모달, 빠진 절 표시, PPT 모드(절 수·암전·장 경계·Esc·자동 숨김·3개 해상도 잘림 0건), 5개 폭 가로 넘침 0건, 콘솔 오류·404·실패 요청 0건, 폰트 차단 폴백, XSS 주입 무력화
- 대비(WCAG): 한글 `#F5F5F7`/`#000` 19.29:1, 히브리어 `#FFE08A`/`#000` 16.28:1, 절 번호·강조 `#E9B96C`/`#000` 11.62:1, `번역본` 배지 `#171106`/`#E9B96C` 10.38:1, 보조 라벨 8.12~11.78:1, 모달 본문 14.04:1
