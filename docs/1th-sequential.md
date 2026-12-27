# 데살로니가전서 수록·재생성 절차 (1~5장)

데살로니가전서 **전 5장**을 `data/books/1th.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/1th.json`의 `book.chapters` 값(**5장**, 89절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 데살로니가전서 전체: Delitzsch **89절** · 개역한글(1961) **89절** (89 절 자리, 양쪽 절 번호 1:1 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `1TH` 행이 89개로 Delitzsch 89절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 10, 20, 13, 18, 28)
- 개역한글(1961)의 쉼표(`,`)도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 쉼표 `,`: **5:3** (`저희가 평안하다, 안전하다 할 그 때에 잉태된 여자에게 해산 고통이 이름과 같이 멸망이 홀연히 저희에게 이르리니 결단코 피하지 못하리라`)
  - 괄호 `( )`: 해당 절 없음
  - 대괄호 `[ ]`: 해당 절 없음
  - 말줄임표 `......`: 해당 절 없음
  - Delitzsch 본문에는 이 부호가 없습니다.
- 고정 원천 `krv1961.sqlite`의 데살로니가전서 본문에는 쉼표 외의 특수 부호가 없습니다.

## 파일

```text
data/books/1th.json            # 데살로니가전서 데이터 (chapters 1..5, book.chapters = 5)
data/index.json                # 책 목록 — 1TH 항목만 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json은 건드리지 않음
scripts/build_1th_data.py      # 원천 → 1th.json 재생성 (+ index.json 1TH 항목 갱신)
scripts/verify_1th_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/1th-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~5장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_1th_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 5

# 무결성 감사 (1~5장 전체)
python3 scripts/verify_1th_data.py \
  --data data/books/1th.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 126/126 checks passed`와 `CHAPTERS: 5/5 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 열두 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(5)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 10 | 10 | — |
| 2 | 20 | 20 | — |
| 3 | 13 | 13 | — |
| 4 | 18 | 18 | — |
| 5 | 28 | 28 | 5:3 쉼표 `,` 원문 그대로 |
| **합계** | **89** | **89** | 89 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` 1Thess 1~5 전체 89절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **89/89절 완전 일치**(니쿠드 포함; 원문 그대로 89절, 불일치 0).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/1th.1.html`~`1th.5.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 89절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/1th/N.html`)과는 74절 완전 일치 · 9절 띄어쓰기만 차이 · 6절 표기 변이
  (근대 표기 `있을찌어다/있을지어다`(1:1·5:28), `믿을찐대/믿을진대`(4:14), `근신할찌라/근신할지라`(5:6),
  `일군/일꾼`(3:2), `퍼진고로 … 할것이/퍼지므로 … 할 것`(1:8))가 있었고,
  원천 본문은 수정하지 않았습니다. KLCCL에도 1~5장 89절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
