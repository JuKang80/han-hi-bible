# 로마서 수록·재생성 절차 (1~16장)

로마서 **전 16장**을 `data/books/rom.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전과 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/rom.json`의 `book.chapters` 값(**16장**, 433절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전과 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 로마서 전체: Delitzsch **433절** · 개역한글(1961) **431절** (433 절 자리, 양쪽 절 번호 1:1 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 2개 절: **로마서 9:2, 16:24**.
  원천 `krv1961.sqlite`에는 이 2절의 행이 없고(절 번호만 건너뜀), 데이터에는 `ko: null`,
  `ko_omitted: true`, `ko_note: "개역한글(1961)에 수록되지 않은 절입니다."`로 들어가 화면에는 히브리어만 표시됩니다.
  - **9:2**: 개역한글(1961)은 9:1과 9:2의 내용을 **9:1 한 절에 합쳐** 인쇄합니다(`내가 그리스도 안에서 참말을 하고 … 내게 큰 근심이 있는 것과 마음에 그치지 않는 고통이 있는 것을 …`).
    그래서 9:2 자리는 빠진 절로 두고, 9:1 본문은 두 구절의 내용이 합쳐진 1961년 원문 그대로를 수정 없이 실었습니다.
    독립 전사본(KLCCL)도 9:2를 `[1절과 같음]`으로 두어 별도로 인쇄된 9:2 본문이 없다는 점이 일치합니다.
  - **16:24**: 헬라어 사본 전통에서 절 번호만 있고 본문이 다른 자리(“우리 주 예수 그리스도의 은혜가 너희 모든 사람에게 있을지어다 아멘” 계열의 이문)라
    개역한글(1961)에 수록되어 있지 않습니다. KLCCL도 16:24를 `(없음)`으로 둡니다.
  - 판본 간 절 구분 차이는 본문을 재배치하지 않고 장:절 번호를 그대로 맞춥니다.
- 개역한글(1961)이 괄호·대괄호로 표시한 구절도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 괄호 `( )`: **2:14~2:15**(2:14가 `(`로 열려 2:15가 `)`로 닫힘) (2절)
  - 대괄호 `[ ]`: **3:8** `[어떤이들이 이렇게 비방하여 우리가 이런 말을 한다고 하니]` (1절)
  - Delitzsch 본문에는 이 부호가 없습니다.

## 파일

```text
data/books/rom.json            # 로마서 데이터 (chapters 1..16, book.chapters = 16)
data/index.json                # 책 목록 — ROM 항목만 추가되고 MAT·MRK·LUK·JHN·ACT 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json은 건드리지 않음
scripts/build_romans_data.py   # 원천 → rom.json 재생성 (+ index.json ROM 항목 갱신)
scripts/verify_romans_data.py  # 무결성 감사 (수록된 1..N장 전체)
docs/romans-sequential.md      # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~16장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_romans_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 16

# 무결성 감사 (1~16장 전체)
python3 scripts/verify_romans_data.py \
  --data data/books/rom.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 79/79 checks passed`와 `CHAPTERS: 16/16 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 다섯이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(16)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 32 | 32 | — |
| 2 | 29 | 29 | 괄호 구절 2:14~2:15 |
| 3 | 31 | 31 | 대괄호 구절 3:8 |
| 4 | 25 | 25 | — |
| 5 | 21 | 21 | — |
| 6 | 23 | 23 | — |
| 7 | 25 | 25 | — |
| 8 | 39 | 39 | — |
| 9 | 32 | 33 | 9:2 개역한글 미수록(9:1에 합쳐 인쇄) |
| 10 | 21 | 21 | — |
| 11 | 36 | 36 | — |
| 12 | 21 | 21 | — |
| 13 | 14 | 14 | — |
| 14 | 23 | 23 | — |
| 15 | 33 | 33 | — |
| 16 | 26 | 27 | 16:24 개역한글 미수록 |
| **합계** | **431** | **433** | 433 절 자리 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Rom 1~16 전체 433절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **433/433절 완전 일치**(니쿠드 포함).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/rom.N.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 431절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/rom/N.html`)과는 315절 완전 일치 · 84절 띄어쓰기만 차이 · 32절 표기 변이
  (근대 표기 `할찌어다/할지어다`, `할찌라도/할지라도`, `가까와/가까워`, `일군/일꾼`, `도적질 하지/도적질하지`,
  `3:8`의 대괄호↔괄호, `5:20`의 `더욱` 유무, `6:13` `너희/너의` 등)가 있었고,
  원천 본문은 수정하지 않았습니다. KLCCL도 9:2를 `[1절과 같음]`, 16:24를 `(없음)`으로 두어 미수록 절 2곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
