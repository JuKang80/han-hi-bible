# 에베소서 수록·재생성 절차 (1~6장)

에베소서 **전 6장**을 `data/books/eph.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/eph.json`의 `book.chapters` 값(**6장**, 155절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 에베소서 전체: Delitzsch **155절** · 개역한글(1961) **155절** (155 절 자리, 양쪽 절 번호 1:1 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `EPH` 행이 155개로 Delitzsch 155절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 23, 22, 21, 32, 33, 24)
- 개역한글(1961)이 괄호·쉼표·말줄임표로 표시한 구절도 동일성유지권에 따라 **부호까지 원문 그대로** 실었습니다.
  - 괄호 `( )`: **2:5** (2:5 `허물로 죽은 우리를 그리스도와 함께 살리셨고 (너희가 은혜로 구원을 얻은 것이라)`)
  - 대괄호 `[ ]`: 해당 절 없음
  - 말줄임표 `......`: **3:1** (3:1 `이러하므로 그리스도 예수의 일로 너희 이방을 위하여 갇힌 자 된 나 바울은......`)
  - Delitzsch 본문에는 이 부호가 없습니다.
- 1:17(`하나님, 영광의 아버지께서`)과 4:11(`사도로, 선지자로, 복음 전하는 자로, 목사와 교사로`)의 쉼표(`,`)도 저본 그대로입니다. 고정 원천 `krv1961.sqlite`의 에베소서 본문에는 괄호·쉼표·말줄임표 외의 특수 부호가 없습니다.

## 파일

```text
data/books/eph.json            # 에베소서 데이터 (chapters 1..6, book.chapters = 6)
data/index.json                # 책 목록 — EPH 항목만 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json은 건드리지 않음
scripts/build_eph_data.py      # 원천 → eph.json 재생성 (+ index.json EPH 항목 갱신)
scripts/verify_eph_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/eph-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~6장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_eph_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 6

# 무결성 감사 (1~6장 전체)
python3 scripts/verify_eph_data.py \
  --data data/books/eph.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 92/92 checks passed`와 `CHAPTERS: 6/6 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 아홉이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(6)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 23 | 23 | 1:17 쉼표 `,` 원문 그대로 |
| 2 | 22 | 22 | 2:5 괄호 구절 원문 그대로 |
| 3 | 21 | 21 | 3:1 말줄임표 `......` 원문 그대로 |
| 4 | 32 | 32 | 4:11 쉼표 `,` 원문 그대로 |
| 5 | 33 | 33 | — |
| 6 | 24 | 24 | — |
| **합계** | **155** | **155** | 155 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Eph 1~6 전체 155절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **155/155절 완전 일치**(니쿠드 포함; 원문 그대로 155절, 불일치 0).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/eph.N.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 155절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/eph/N.html`)과는 118절 완전 일치 · 23절 띄어쓰기만 차이 · 14절 표기 변이
  (근대 표기 `있을찌어다/있을지어다`(1:2·6:23·6:24), `자랄찌라/자랄지라`(4:15), `받았을찐대/받았을진대`(4:21),
  `복종할찌니라/복종할지니라`(5:24), `할찌니/할지니`(5:28), `될찌니/될지니`(5:31),
  `1:1` `안의/안에`, `2:5` `그리스도와 함께 살리셨고/그리스도 예수 안에서 살리셨고`, `2:13` `가까와졌느니라/가까워졌느니라`,
  `3:1` 말줄임표 `......`/`...`, `3:7` `역사하시는대로/역사하시는 대로`·`일군/일꾼`, `5:28` `제몸/제 몸`, `6:21` `일군/일꾼` 등)가 있었고,
  원천 본문은 수정하지 않았습니다. KLCCL에도 1~6장 155절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
