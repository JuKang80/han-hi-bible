# 빌레몬서 수록·재생성 절차 (1장)

빌레몬서 **전 1장(1:1~1:25)** 을 `data/books/phm.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/phm.json`의 `book.chapters` 값(**1장**, 25절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 빌레몬서 전체: Delitzsch **25절** · 개역한글(1961) **25절** (25 절 자리, 양쪽 절 번호 1:1~1:25 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `PHM` 행이 25개로 Delitzsch `Phlm` 25절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 25)
- 개역한글(1961) 빌레몬서 본문에는 1:20의 느낌표(`!`)와 1:24의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  괄호(`( )`)·대괄호(`[ ]`)·말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다.
- 고정 원천 `krv1961.sqlite`의 빌레몬서 본문에서 한글·공백 외의 특수 부호는 1:20의 `!`와 1:24의 `,` 두 가지입니다.

## 파일

```text
data/books/phm.json            # 빌레몬서 데이터 (chapters 1..1, book.chapters = 1)
data/index.json                # 책 목록 — PHM 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json은 건드리지 않음
scripts/build_phm_data.py      # 원천 → phm.json 재생성 (+ index.json PHM 항목 갱신)
scripts/verify_phm_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/phm-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_phm_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 1

# 무결성 감사 (1장 전체)
python3 scripts/verify_phm_data.py \
  --data data/books/phm.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 120/120 checks passed`와 `CHAPTERS: 1/1 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 열일곱 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(1)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 25 | 25 | 1:20 `!`, 1:24 `,` 원문 그대로 |
| **합계** | **25** | **25** | 25 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Phlm 1장 전체 25절을 독립 공개 원문(delitz.fr)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **25/25절 완전 일치**(니쿠드 포함; 원문 그대로 25절, 불일치 0).
  저장소 `base.osis`와 일치하는 판본은 **Negev 판**(`delitz.fr/negev/philem.1.html`)입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 25절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/phm/1.html`)과는 19절 완전 일치 · 띄어쓰기만 차이 2절(1:2 `군사 된/군사된`, 1:16 `사랑 받는/사랑받는`·`상관된/상관 된`) · 4절 표기 변이
  (1:3 `있을찌어다/있을지어다`, 1:17 `알찐대/알진대`·`하듯하고/하듯 하고`, 1:20 `오 형제여!/오 형제여`, 1:25 `할찌어다/할지어다`)
  가 있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 1장 25절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
