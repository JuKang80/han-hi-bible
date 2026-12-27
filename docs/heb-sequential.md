# 히브리서 수록·재생성 절차 (1~13장)

히브리서 **전 13장(1:1~13:25)** 을 `data/books/heb.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서·빌레몬서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/heb.json`의 `book.chapters` 값(**13장**, 303절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음~빌레몬서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 히브리서 전체: Delitzsch **303절** · 개역한글(1961) **303절** (303 절 자리, 양쪽 절 번호 1:1~13:25 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `HEB` 행이 303개로 Delitzsch `Heb` 303절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 14, 18, 19, 16, 14, 20, 28, 13, 28, 39, 40, 29, 25)
- 개역한글(1961) 히브리서 본문에는 7:11·7:19·7:21·10:8·11:38의 괄호(`( )`)와 1:7·11:32의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  대괄호(`[ ]`)와 말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다(히브리어 글자·니쿠드·마카프·소프 파수크만).
- 고정 원천 `krv1961.sqlite`의 히브리서 본문에서 한글·공백 외의 특수 부호는 괄호(`(`·`)`) 5절과 쉼표(`,`) 2절뿐입니다.

## 파일

```text
data/books/heb.json            # 히브리서 데이터 (chapters 1..13, book.chapters = 13)
data/index.json                # 책 목록 — HEB 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT·PHM 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json·phm.json은 건드리지 않음
scripts/build_heb_data.py      # 원천 → heb.json 재생성 (+ index.json HEB 항목 갱신)
scripts/verify_heb_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/heb-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~13장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_heb_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 13

# 무결성 감사 (1~13장 전체)
python3 scripts/verify_heb_data.py \
  --data data/books/heb.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 137/137 checks passed`와 `CHAPTERS: 13/13 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`·`data/books/phm.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 열여덟 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(13)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 14 | 14 | 1:7 `,` 원문 그대로 |
| 2 | 18 | 18 | 2:1 `삼갈찌니` 원문 그대로 |
| 3 | 19 | 19 | - |
| 4 | 16 | 16 | 4:14 `잡을찌어다` 원문 그대로 |
| 5 | 14 | 14 | - |
| 6 | 20 | 20 | - |
| 7 | 28 | 28 | 7:11·7:19·7:21 `( )` 원문 그대로 |
| 8 | 13 | 13 | - |
| 9 | 28 | 28 | - |
| 10 | 39 | 39 | 10:8 `( )` 원문 그대로 |
| 11 | 40 | 40 | 11:32 `,`, 11:38 `( )` 원문 그대로 |
| 12 | 29 | 29 | - |
| 13 | 25 | 25 | 13:21·13:25 `있을찌어다` 원문 그대로 |
| **합계** | **303** | **303** | 303 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` Heb 1~13장 전체 303절을 독립 공개 원문(delitz.fr Negev 판, `delitz.fr/negev/heb.html` 색인의 `heb.1.html`~`heb.13.html`)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **303/303절 완전 일치**(니쿠드 포함; 원문 그대로 303절, 불일치 0).
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 303절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/heb/1.html`~`13.html`)과는 218절 완전 일치 · 띄어쓰기만 차이 59절 · 26절 표기 변이(근대 맞춤법 `찌→지`·`엇→었`·`와→워`·`쌔→새` 등과 일부 어구 차이)가
  있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 13장 303절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.
  - 표기 변이 26절: 1:6, 2:1, 2:13, 3:5, 4:14, 5:5, 6:2, 6:8, 7:6, 7:13, 7:19, 8:3, 8:8, 9:11, 9:23, 9:25, 10:23, 10:37, 11:6, 11:8, 11:31, 12:6, 12:9, 12:28, 13:21, 13:25
    (예: `볼찌어다/볼지어다`, `온집에서/온 집에서`, `가까와/가까워`, `잠깐/잠간`, `정탐군/정탐꾼`, `아들마다/이들마다`, `거든/거늘`).
  - 띄어쓰기만 차이 59절: 1:10, 2:4, 2:5, 2:15, 3:3, 3:9, 3:17, 4:2, 4:4, 4:7, 4:13, 5:6, 5:12, 6:4, 6:13, 6:19, 6:20, 7:2, 7:7, 8:2, 8:10, 8:13, 9:2, 9:4, 9:6, 9:7, 9:8, 9:10, 9:12, 9:28, 10:1, 10:16, 10:18, 10:25, 10:28, 10:31, 10:34, 11:3, 11:9, 11:11, 11:15, 11:23, 11:26, 11:27, 11:28, 11:30, 11:35, 11:36, 12:5, 12:18, 12:19, 12:21, 12:22, 12:25, 12:26, 12:27, 13:3, 13:9, 13:17 (예: `지으신바라/지으신 바라`, `사십년/사십 년`, `첫장막/첫 장막`).

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}, heb:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
