# 요한계시록 수록·재생성 절차 (1~22장)

요한계시록 **전 22장(1:1~22:21)** 을 `data/books/rev.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서·빌레몬서·히브리서·야고보서·베드로전서·베드로후서·요한일서·요한이서·요한삼서·유다서와 같은 원천을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/rev.json`의 `book.chapters` 값(**22장**, 404절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음~유다서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 요한계시록 전체: 개역한글(1961) **404절** · Delitzsch 원문 **404절** → **404 절 자리** (1:1~22:21, 양쪽 절 번호가 1:1로 같습니다).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `REV` 행이 404개이고, Delitzsch `Rev`도 404절입니다. 절 매김 차이는 없습니다.
- 개역한글(1961) 요한계시록 본문에는 20:5의 괄호(`( )`)와 1:11·8:13·9:20·15:3·17:5·18:4·18:10·21:13의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  대괄호(`[ ]`)와 말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다(히브리어 글자·니쿠드·마카프·소프 파수크만).
- 원천 표기 보존 예: 1:7 `볼찌어다`, 1:11 `빌라델비아`, 2:7 `들을찌어다`, 2:12 `좌우에 날선 검`, 2:17 `줄터인데`, 3:20 `문밖에`, 4:7 `세째`·`네째`, 13:18 `육백 육십 륙이니라`, 17:18 `네가 본바`, 22:21 `있을찌어다` (KLCCL은 `볼지어다`·`빌라멜비아`·`들을지어다`·`죄우에 날선 검`·`줄 터인데`·`문 밖에`·`셋째`·`넷째`·`육백육십육이니라`·`내가 본 바`·`있을지어다` — 저장소 표준 원천 본문은 수정하지 않았습니다).

## 파일

```text
data/books/rev.json            # 요한계시록 데이터 (chapters 1..22, book.chapters = 22)
data/index.json                # 책 목록 — REV 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT·PHM·HEB·JAS·1PE·2PE·1JN·2JN·3JN·JUD 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json·phm.json·heb.json·jas.json·1pe.json·2pe.json·1jn.json·2jn.json·3jn.json·jud.json은 건드리지 않음
scripts/build_rev_data.py      # 원천 → rev.json 재생성 (+ index.json REV 항목 갱신)
scripts/verify_rev_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/rev-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~22장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_rev_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 22

# 무결성 감사 (1~22장 전체)
python3 scripts/verify_rev_data.py \
  --data data/books/rev.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 검증은 `RESULT: PASS — 127/127 checks passed`와 `CHAPTERS: 22/22 — complete`를 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`·`data/books/phm.json`·`data/books/heb.json`·`data/books/jas.json`·`data/books/1pe.json`·`data/books/2pe.json`·`data/books/1jn.json`·`data/books/2jn.json`·`data/books/3jn.json`·`data/books/jud.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 스물여섯 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(22)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 원문 절 수 | 절 자리 | 비고 |
| ---: | ---: | ---: | ---: | --- |
| 1 | 20 | 20 | 20 | 1:11 쉼표 `,` 원문 그대로 |
| 2 | 29 | 29 | 29 | — |
| 3 | 22 | 22 | 22 | — |
| 4 | 11 | 11 | 11 | — |
| 5 | 14 | 14 | 14 | — |
| 6 | 17 | 17 | 17 | — |
| 7 | 17 | 17 | 17 | — |
| 8 | 13 | 13 | 13 | 8:13 쉼표 `,` 원문 그대로 |
| 9 | 21 | 21 | 21 | 9:20 쉼표 `,` 원문 그대로 |
| 10 | 11 | 11 | 11 | — |
| 11 | 19 | 19 | 19 | — |
| 12 | 17 | 17 | 17 | — |
| 13 | 18 | 18 | 18 | 13:18 `육백 육십 륙이니라` 원천 그대로 |
| 14 | 20 | 20 | 20 | — |
| 15 | 8 | 8 | 8 | 15:3 쉼표 `,` 원문 그대로 |
| 16 | 21 | 21 | 21 | — |
| 17 | 18 | 18 | 18 | 17:5 쉼표 `,` 원문 그대로 |
| 18 | 24 | 24 | 24 | 18:4·18:10 쉼표 `,` 원문 그대로 |
| 19 | 21 | 21 | 21 | — |
| 20 | 15 | 15 | 15 | 20:5 괄호 `( )` 원문 그대로 |
| 21 | 27 | 27 | 27 | 21:13 쉼표 `,` 원문 그대로 |
| 22 | 21 | 21 | 21 | 22:21 `있을찌어다` 원천 그대로 |
| **합계** | **404** | **404** | **404** | 404 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-28)

- **Delitzsch**: `base.osis` Rev 1~22장 전체 404절을 독립 공개 원문(delitz.fr Negev 판, `delitz.fr/negev/` 색인의 `rev.html` → `rev.1.html`~`rev.22.html`)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **404/404절 완전 일치**(니쿠드 포함; 원문 그대로 404절, 불일치 0).
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 404절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/rev/1.html`~`22.html`, `klccl.org/bible/` 색인에서 `rev` 22장 링크 확인)과는 **251절 완전 일치 · 띄어쓰기만 차이 106절 · 표기 변이 47절**이
  있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 22장 404절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.
  - 표기 변이 47절은 주로 개역한글 원문 `볼찌어다`·`들을찌어다`·`있을찌어다`(KLCCL `볼지어다`·`들을지어다`·`있을지어다`), `세째`·`네째`(KLCCL `셋째`·`넷째`), `줄터인데`·`던질터이요`·`알찌라` 같은 붙여쓰기와 `육백 육십 륙이니라`/`육백육십육이니라`(13:18) 차이이며,
    그 밖에 1:11 (`빌라델비아`/`빌라멜비아`), 2:12 (`좌우에`/`죄우에`), 7:8 (`스불론`/`스블론`), 11:11 (`저희가 발로`/`저희 발로`), 13:1 (`참람된`/`참람한`), 16:2 (`쏟으매`/`쏟으며`), 16:18 (`또 큰 지진이`/`또 지진이`), 17:18 (`네가 본바`/`내가 본 바`), 18:22 (`결코 다시`/`다시`), 19:5 (`찬송하라 하더라`/`찬송하라`) 차이가 있습니다.
  - 띄어쓰기만 차이 106절은 `볼 터이요`·`십 일`·`문 밖에`·`유리 바닷가`처럼 띄어쓰기만 다른 경우이며, 글자는 같습니다.

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}, heb:{…}, jas:{…}, 1pe:{…}, 2pe:{…}, 1jn:{…}, 2jn:{…}, 3jn:{…}, jud:{…}, rev:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
