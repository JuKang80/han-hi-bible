# 야고보서 수록·재생성 절차 (1~5장)

야고보서 **전 5장(1:1~5:20)** 을 `data/books/jas.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서·빌레몬서·히브리서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/jas.json`의 `book.chapters` 값(**5장**, 108절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음~히브리서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 야고보서 전체: Delitzsch **108절** · 개역한글(1961) **108절** (108 절 자리, 양쪽 절 번호 1:1~5:20 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `JAS` 행이 108개로 Delitzsch `Jas` 108절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 27, 26, 18, 17, 20)
- 개역한글(1961) 야고보서 본문에는 2:16·3:12·4:1·4:9의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  괄호(`( )`), 대괄호(`[ ]`), 말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다(히브리어 글자·니쿠드·마카프·소프 파수크만).
- 고정 원천 `krv1961.sqlite`의 야고보서 본문에서 한글·공백 외의 특수 부호는 쉼표(`,`) 4절뿐입니다.

## 파일

```text
data/books/jas.json            # 야고보서 데이터 (chapters 1..5, book.chapters = 5)
data/index.json                # 책 목록 — JAS 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT·PHM·HEB 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json·phm.json·heb.json은 건드리지 않음
scripts/build_jas_data.py      # 원천 → jas.json 재생성 (+ index.json JAS 항목 갱신)
scripts/verify_jas_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/jas-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~5장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_jas_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 5

# 무결성 감사 (1~5장 전체)
python3 scripts/verify_jas_data.py \
  --data data/books/jas.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 136/136 checks passed`와 `CHAPTERS: 5/5 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`·`data/books/phm.json`·`data/books/heb.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 열아홉 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(5)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 27 | 27 | 1:2 `여러가지`, 1:10 `자랑할찌니`, 1:22 `되지말라` 원문 그대로 |
| 2 | 26 | 26 | 2:16 `,` 원문 그대로 |
| 3 | 18 | 18 | 3:12 `,`, 3:13 `보일찌니라` 원문 그대로 |
| 4 | 17 | 17 | 4:1·4:9 `,`, 4:7 `순복할찌어다`, 4:14 `잠간` 원문 그대로 |
| 5 | 20 | 20 | 5:12 `말찌니` 원문 그대로 |
| **합계** | **108** | **108** | 108 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Jas 1~5장 전체 108절을 독립 공개 원문(delitz.fr Negev 판, `delitz.fr/negev/james.html` 색인의 `james.1.html`~`james.5.html`)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **108/108절 완전 일치**(니쿠드 포함; 원문 그대로 108절, 불일치 0).
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 108절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/jas/1.html`~`5.html`)과는 70절 완전 일치 · 띄어쓰기만 차이 21절 · 17절 표기 변이(`찌→지` 근대 맞춤법 등과 일부 어구 차이)가
  있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 5장 108절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.
  - 표기 변이 17절: 1:10, 1:13, 1:23, 2:5, 3:1, 3:2, 3:13, 4:2, 4:4, 4:7, 4:9, 5:4, 5:5, 5:12, 5:13, 5:14, 5:15
    (예: `자랑할찌니/자랑할지니`, `들을찌어다/들을지어다`, `순복할찌어다/순복할지어다`, `품군/품꾼`, `살지게/살찌게`; 1:23·3:1·4:2·4:4는 일부 어구 차이).
  - 띄어쓰기만 차이 21절: 1:1, 1:2, 1:3, 1:19, 1:21, 1:22, 1:25, 2:2, 2:7, 2:16, 2:20, 2:23, 2:26, 3:6, 4:13, 4:15, 4:17, 5:2, 5:3, 5:9, 5:17.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}, heb:{…}, jas:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
