# 고린도전서 수록·재생성 절차 (1~16장)

고린도전서 **전 16장**을 `data/books/1co.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/1co.json`의 `book.chapters` 값(**16장**, 437절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전·로마서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 고린도전서 전체: Delitzsch **437절** · 개역한글(1961) **437절** (437 절 자리, 양쪽 절 번호 1:1 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `1CO` 행이 437개로 Delitzsch 437절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 31, 16, 23, 21, 13, 20, 40, 13, 27, 33, 34, 31, 13, 40, 58, 24)
- 개역한글(1961)이 괄호로 표시한 구절도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 괄호 `( )`: **7:10 · 7:11 · 7:12** (3절 — 7:10 `(명하는 자는 내가 아니요 주시라)`, 7:11이 `(`로 열려 같은 절에서 닫힘, 7:12 `(이는 주의 명령이 아니라)`)
  - 대괄호 `[ ]`: 해당 절 없음
  - Delitzsch 본문에는 이 부호가 없습니다.
- 고정 원천 `krv1961.sqlite`의 **9:15** 본문에는 말줄임표 `...`가 들어 있습니다(`내가 차라리 죽을찌언정... 누구든지 …`). 저본을 수정하지 않고 그대로 실었으며, 독립 전사본(KLCCL)에는 이 말줄임표가 없습니다.

## 파일

```text
data/books/1co.json            # 고린도전서 데이터 (chapters 1..16, book.chapters = 16)
data/index.json                # 책 목록 — 1CO 항목만 추가되고 MAT·MRK·LUK·JHN·ACT·ROM 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json은 건드리지 않음
scripts/build_1cor_data.py     # 원천 → 1co.json 재생성 (+ index.json 1CO 항목 갱신)
scripts/verify_1cor_data.py    # 무결성 감사 (수록된 1..N장 전체)
docs/1cor-sequential.md        # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~16장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_1cor_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 16

# 무결성 감사 (1~16장 전체)
python3 scripts/verify_1cor_data.py \
  --data data/books/1co.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 85/85 checks passed`와 `CHAPTERS: 16/16 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 여섯이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(16)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 31 | 31 | — |
| 2 | 16 | 16 | — |
| 3 | 23 | 23 | — |
| 4 | 21 | 21 | — |
| 5 | 13 | 13 | — |
| 6 | 20 | 20 | — |
| 7 | 40 | 40 | 괄호 구절 7:10, 7:11, 7:12 |
| 8 | 13 | 13 | — |
| 9 | 27 | 27 | 9:15 저본 말줄임표 `...` 원문 그대로 |
| 10 | 33 | 33 | — |
| 11 | 34 | 34 | — |
| 12 | 31 | 31 | — |
| 13 | 13 | 13 | — |
| 14 | 40 | 40 | — |
| 15 | 58 | 58 | — |
| 16 | 24 | 24 | — |
| **합계** | **437** | **437** | 437 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` 1Cor 1~16 전체 437절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **437/437절 완전 일치**(니쿠드 포함).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/1cor.N.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 437절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/1co/N.html`)과는 332절 완전 일치 · 74절 띄어쓰기만 차이 · 31절 표기 변이
  (근대 표기 `할찌라도/할지라도`, `여길찌어다/여길지어다`, `죽을찌언정/죽을지언정`, `일군/일꾼`,
  `8:6` `위하며/위하여`, `8:7` `약하여지고/악하여지고`, `8:8` `풍성함/풍족함`, `9:12` `있음이로라/있음이로다`,
  `12:28` `세째/셋째`, `4:17` `각처 각 교회/각처 교회`, `9:15`의 말줄임표 유무 등)가 있었고,
  원천 본문은 수정하지 않았습니다. KLCCL에도 1~16장 437절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
