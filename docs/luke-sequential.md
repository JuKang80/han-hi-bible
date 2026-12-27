# 누가복음 수록·재생성 절차 (1~24장)

누가복음 **전 24장**을 `data/books/luk.json`에 수록했습니다. 마태복음·마가복음과 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/luk.json`의 `book.chapters` 값(**24장**, 1,151절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음과 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 누가복음 전체: Delitzsch **1,151절** · 개역한글(1961) **1,149절** (1,151 절 자리).
- 개역한글(1961)에 없고 Delitzsch에만 있는 2개 절: **누가복음 17:36, 23:17**.
  원천 `krv1961.sqlite`에는 이 2절의 행이 없고(절 번호만 건너뜀), 데이터에는 `ko: null`,
  `ko_omitted: true`, `ko_note: "개역한글(1961)에 수록되지 않은 절입니다."`로 들어가 화면에는 히브리어만 표시됩니다.
- 개역한글(1961)이 괄호·대괄호로 표시한 구절도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 괄호 `( )`: **8:29, 23:51, 24:10**
  - 대괄호 `[ ]`: **24:51(`[하늘로 올리우]`), 24:52(`[그에게 경배하고]`)**
  - Delitzsch 본문에는 이 부호가 없습니다.

## 파일

```text
data/books/luk.json            # 누가복음 데이터 (chapters 1..24, book.chapters = 24)
data/index.json                # 책 목록 — LUK 항목만 갱신되고 MAT·MRK 항목과 mat.json·mrk.json은 건드리지 않음
scripts/build_luke_data.py     # 원천 → luk.json 재생성 (+ index.json LUK 항목 갱신)
scripts/verify_luke_data.py    # 무결성 감사 (수록된 1..N장 전체)
docs/luke-sequential.md        # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~24장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_luke_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 24

# 무결성 감사 (1~24장 전체)
python3 scripts/verify_luke_data.py \
  --data data/books/luk.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 49/49 checks passed`와 `CHAPTERS: 24/24 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 둘이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(24)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 80 | 80 | — |
| 2 | 52 | 52 | — |
| 3 | 38 | 38 | — |
| 4 | 44 | 44 | — |
| 5 | 39 | 39 | — |
| 6 | 49 | 49 | — |
| 7 | 50 | 50 | — |
| 8 | 56 | 56 | 괄호 구절 8:29 |
| 9 | 62 | 62 | — |
| 10 | 42 | 42 | — |
| 11 | 54 | 54 | — |
| 12 | 59 | 59 | — |
| 13 | 35 | 35 | — |
| 14 | 35 | 35 | — |
| 15 | 32 | 32 | — |
| 16 | 31 | 31 | — |
| 17 | 36 | 37 | 17:36 개역한글 미수록 |
| 18 | 43 | 43 | — |
| 19 | 48 | 48 | — |
| 20 | 47 | 47 | — |
| 21 | 38 | 38 | — |
| 22 | 71 | 71 | — |
| 23 | 55 | 56 | 23:17 개역한글 미수록 · 괄호 구절 23:51 |
| 24 | 53 | 53 | 괄호 구절 24:10 · 대괄호 구절 24:51~52 |
| **합계** | **1,149** | **1,151** | 1,151 절 자리 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Luke 1~24 전체 1,151절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **1,151/1,151절 완전 일치**(니쿠드 포함).
  delitz.fr에는 12판(1901)과 Negev 판이 있는데, 저장소 `base.osis`(1885년 역본 기반)와 일치하는 쪽은 **Negev 판**(`delitz.fr/negev/luke.N.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 1,149절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL)과는 871절 완전 일치 · 190절 띄어쓰기만 차이 · 88절 표기 변이(근대 표기 `쌔/새`, `찌/지`,
  `일군/일꾼`, `품군/품꾼`, `맟도록/맞도록`, 어미·조사 차이 등)가 있었고, 원천 본문은 수정하지 않았습니다.
  KLCCL도 17:36·23:17 두 자리를 정확히 `(없음)`으로 표기해 미수록 절이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
