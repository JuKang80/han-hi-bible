# 갈라디아서 수록·재생성 절차 (1~6장)

갈라디아서 **전 6장**을 `data/books/gal.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/gal.json`의 `book.chapters` 값(**6장**, 149절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 갈라디아서 전체: Delitzsch **149절** · 개역한글(1961) **149절** (149 절 자리, 양쪽 절 번호 1:1 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `GAL` 행이 149개로 Delitzsch 149절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 24, 21, 29, 31, 26, 18)
- 개역한글(1961)이 괄호·쉼표로 표시한 구절도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 괄호 `( )`: **2:6** (2:6 `(본래 어떤이들이든지 내게 상관이 없으며 하나님은 사람의 외모를 취하지 아니하시나니)`)
  - 대괄호 `[ ]`: 해당 절 없음
  - Delitzsch 본문에는 이 부호가 없습니다.
- 2:9(`이방인에게로, 저희는`)와 4:22(`계집 종에게서, 하나는`)의 쉼표(`,`)도 저본 그대로입니다. 고정 원천 `krv1961.sqlite`의 갈라디아서 본문에는 괄호·쉼표 외의 말줄임표 등 특수 부호가 없습니다.

## 파일

```text
data/books/gal.json            # 갈라디아서 데이터 (chapters 1..6, book.chapters = 6)
data/index.json                # 책 목록 — GAL 항목만 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json은 건드리지 않음
scripts/build_gal_data.py      # 원천 → gal.json 재생성 (+ index.json GAL 항목 갱신)
scripts/verify_gal_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/gal-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~6장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_gal_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 6

# 무결성 감사 (1~6장 전체)
python3 scripts/verify_gal_data.py \
  --data data/books/gal.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 92/92 checks passed`와 `CHAPTERS: 6/6 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 여덟이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(6)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 24 | 24 | — |
| 2 | 21 | 21 | 괄호 구절 2:6, 2:9 쉼표 `,` 원문 그대로 |
| 3 | 29 | 29 | — |
| 4 | 31 | 31 | 4:22 쉼표 `,` 원문 그대로 |
| 5 | 26 | 26 | — |
| 6 | 18 | 18 | — |
| **합계** | **149** | **149** | 149 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Gal 1~6 전체 149절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **149/149절 완전 일치**(니쿠드 포함; 원문 그대로 149절, 불일치 0).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/gal.N.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 149절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/gal/N.html`)과는 101절 완전 일치 · 35절 띄어쓰기만 차이 · 13절 표기 변이
  (근대 표기 `있을찌어다/있을지어다`(1:5·1:8·1:9·6:16·6:18), `유할쌔/유할새`(1:18), `알찌어다/알지어다`(3:7),
  `행할찌니/행할지니`(5:25), `말찌니라/말지니라`(5:26), `말찌니/말지니`(6:9), `할찌니라/할지니라`(6:10),
  `1:18` `삼년만에/삼 년 만에`·`십 오일/십오 일`, `2:16` `말미암는줄 아는고로/말미암는 줄 아는 고로`·`믿음으로서/믿음으로써`,
  `4:22` 쉼표 유무·`계집 종/계집종`, `6:10` `기회 있는대로/기회 있는 대로` 등)가 있었고,
  원천 본문은 수정하지 않았습니다. KLCCL에도 1~6장 149절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
