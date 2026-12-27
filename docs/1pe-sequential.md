# 베드로전서 수록·재생성 절차 (1~5장)

베드로전서 **전 5장(1:1~5:14)** 을 `data/books/1pe.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서·빌레몬서·히브리서·야고보서와 같은 원천·같은 절 정렬 규칙을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/1pe.json`의 `book.chapters` 값(**5장**, 105절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음~야고보서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 베드로전서 전체: Delitzsch **105절** · 개역한글(1961) **105절** (105 절 자리, 양쪽 절 번호 1:1~5:14 정렬).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `1PE` 행이 105개로 Delitzsch `1Pet` 105절과 절 번호까지 모두 맞습니다.
  (장별 절 수: 25, 25, 22, 19, 14)
- 개역한글(1961) 베드로전서 본문에는 1:1·1:11·3:9의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  괄호(`( )`), 대괄호(`[ ]`), 말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다(히브리어 글자·니쿠드·마카프·소프 파수크만).
- 고정 원천 `krv1961.sqlite`의 베드로전서 본문에서 한글·공백 외의 특수 부호는 쉼표(`,`) 3절뿐입니다.

## 파일

```text
data/books/1pe.json            # 베드로전서 데이터 (chapters 1..5, book.chapters = 5)
data/index.json                # 책 목록 — 1PE 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT·PHM·HEB·JAS 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json·phm.json·heb.json·jas.json은 건드리지 않음
scripts/build_1pe_data.py      # 원천 → 1pe.json 재생성 (+ index.json 1PE 항목 갱신)
scripts/verify_1pe_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/1pe-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~5장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_1pe_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 5

# 무결성 감사 (1~5장 전체)
python3 scripts/verify_1pe_data.py \
  --data data/books/1pe.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 141/141 checks passed`와 `CHAPTERS: 5/5 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`·`data/books/phm.json`·`data/books/heb.json`·`data/books/jas.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 스무 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(5)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 절 수 | 비고 |
| ---: | ---: | ---: | --- |
| 1 | 25 | 25 | 1:1 `,`, 1:2 `많을찌어다`, 1:11 `,`, 1:13 `바랄찌어다`, 1:16 `거룩할찌어다` 원문 그대로 |
| 2 | 25 | 25 | 2:5 `될찌니라` 원문 그대로 |
| 3 | 22 | 22 | 3:9 `,`, 3:17 `뜻일찐대` 원문 그대로 |
| 4 | 19 | 19 | 4:1 `육체의 고난`, 4:7 `가까왔으니`, 4:8 `사랑할찌니`, 4:19 `부탁할찌어다` 원문 그대로 |
| 5 | 14 | 14 | 5:11 `있을찌어다`, 5:14 `있을찌어다` 원문 그대로 |
| **합계** | **105** | **105** | 105 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-27)

- **Delitzsch**: `base.osis` 1Pet 1~5장 전체 105절을 독립 공개 원문(delitz.fr Negev 판, `delitz.fr/negev/1pet.html` 색인의 `1pet.1.html`~`1pet.5.html`)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **105/105절 완전 일치**(니쿠드 포함; 원문 그대로 105절, 불일치 0).
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 105절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/1pe/1.html`~`5.html`)과는 79절 완전 일치 · 띄어쓰기만 차이 15절 · 11절 표기 변이(`찌→지` 근대 맞춤법 등과 일부 어구 차이)가
  있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 5장 105절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.
  - 표기 변이 11절: 1:2, 1:13, 1:16, 2:5, 3:17, 4:1, 4:7, 4:8, 4:19, 5:11, 5:14
    (예: `많을찌어다/많을지어다`, `바랄찌어다/바랄지어다`, `거룩할찌어다/거룩할지어다`, `될찌니라/될지니라`, `뜻일찐대/뜻일진대`, `육체의 고난/육체에 고난`, `가까왔으니/가까웠으니`, `사랑할찌니/사랑할지니`, `부탁할찌어다/부탁할지어다`, `있을찌어다/있을지어다`).
  - 띄어쓰기만 차이 15절: 1:1, 1:6, 1:19, 1:20, 2:9, 2:16, 2:17, 2:21, 3:7, 3:18, 3:20, 4:9, 4:10, 4:11, 4:12.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}, heb:{…}, jas:{…}, 1pe:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
