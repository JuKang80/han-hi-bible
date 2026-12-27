# 요한삼서 수록·재생성 절차 (1장)

요한삼서 **전 1장(1:1~1:15)** 을 `data/books/3jn.json`에 수록했습니다. 마태복음·마가복음·누가복음·요한복음·사도행전·로마서·고린도전서·고린도후서·갈라디아서·에베소서·빌립보서·골로새서·데살로니가전서·데살로니가후서·디모데전서·디모데후서·디도서·빌레몬서·히브리서·야고보서·베드로전서·베드로후서·요한일서·요한이서와 같은 원천을 쓰며,
원천에서 다시 만들거나 일부 장만 다시 검증할 때 쓰는 절차를 정리합니다.
현재 수록 상태는 `data/books/3jn.json`의 `book.chapters` 값(**1장**, 15절 자리)이 기준입니다.

## 원천과 절 정렬

| 구분 | 원천 | 라이선스 / 표기 |
| --- | --- | --- |
| 한글 | **성경전서 개역한글판 (1961)** · 대한성서공회 (`krv1961.sqlite`, 마태복음~요한이서와 동일 파일·동일 SHA-256) | 저작재산권 소멸(2011-12-31) · 성명표시권 · 동일성유지권(본문 수정 금지) |
| 히브리어 | **Franz Delitzsch Hebrew New Testament (1877; revised by Gustaf Dalman, 1892)** · `HebrewNewTestament/HebDelitzsch` `base.osis` (commit `cc451f8`, SHA-256 `2d74d4…0816`) | Public Domain · **번역본 배지 필수** |

- 요한삼서 전체: 개역한글(1961) **15절** · Delitzsch 원문 **14절** → **15 절 자리** (1:1~1:15, 개역한글(1961) 절 번호 기준).
- 개역한글(1961)에 없고 Delitzsch에만 있는 절은 **없습니다**. 고정 원천 `krv1961.sqlite`의 `3JN` 행이 15개이고, Delitzsch `3John`은 14절입니다.
- **절 매김 차이 — Delitzsch 1:14 ↔ 개역한글 1:14·1:15**: Delitzsch는 요한삼서를 14절로 매기며, 그 14절 안에 개역한글(1961)이 14절과 15절로 나눈 두 문장이 함께 들어 있습니다.
  - 개역한글 1:14 `속히 보기를 바라노니 또한 우리가 면대하여 말하리라` ↔ Delitzsch 1:14 앞부분 `אֲבָל אֲקַוֶּה לִרְאוֹתְךָ בִּמְהֵרָה וּפֶה אֶל־פֶּה נְדַבֵּר`
  - 개역한글 1:15 `평강이 네게 있을지어다 여러 친구가 네게 문안하느니라 너는 각 친구 명하에 문안하라` ↔ Delitzsch 1:14 뒷부분 `שָׁלוֹם לָךְ הָרֵעִים שֹׁאֲלִים לִשְׁלוֹמֶךָ שְׁאַל לִשְׁלוֹם הָרֵעִים לְאִישׁ אִישׁ בִּשְׁמוֹ׃`
  - 개역한글(1961) 절 번호와 1:1로 맞추기 위해, Delitzsch 1:14 원문을 개역한글 1:15가 시작하는 자리 — 7번째 단어 `נְדַבֵּר` 뒤, 8번째 단어 `שָׁלוֹם` 앞의 **한 칸 공백** — 에서 두 칸으로 나누어 실었습니다.
    - `1:14` 히브리어 = Delitzsch 1:14 앞 7단어(원문 그대로) · `1:15` 히브리어 = 나머지 11단어(원문 그대로).
    - 두 칸을 공백 하나로 합치면(`he[1:14] + " " + he[1:15]`) Delitzsch 1:14 원문과 **글자 하나까지 같습니다**(니쿠드·마카프·소프 파수크 추가·삭제·변경 0). 소프 파수크(`׃`)는 원문처럼 1:15 끝에 하나만 있습니다.
    - 이 경계는 "일부 역본은 여기서 15절을 시작한다"는 공개 주석(BibleHub Delitzsch 3 John 1:14의 `[15]` 표기)과도 같은 자리입니다.
- 개역한글(1961) 요한삼서 본문에는 1:12의 쉼표(`,`)가 있으며, 원문 표기 그대로 실었습니다.
  괄호(`( )`), 대괄호(`[ ]`), 말줄임표(`......`)는 없습니다.
  - Delitzsch 본문에도 괄호·대괄호·쉼표·말줄임표가 없습니다(히브리어 글자·니쿠드·마카프·소프 파수크만).
- 원천 띄어쓰기 보존: 1:2 `잘 됨같이`, 1:7 `아무것도`, 1:9 `두어자를` (KLCCL은 `잘됨 같이`·`아무 것도`·`두어 자를` — 저장소 표준 원천 본문은 수정하지 않았습니다).

## 파일

```text
data/books/3jn.json            # 요한삼서 데이터 (chapters 1..1, book.chapters = 1)
data/index.json                # 책 목록 — 3JN 항목만 끝에 추가되고 MAT·MRK·LUK·JHN·ACT·ROM·1CO·2CO·GAL·EPH·PHP·COL·1TH·2TH·1TI·2TI·TIT·PHM·HEB·JAS·1PE·2PE·1JN·2JN 항목과 mat.json·mrk.json·luk.json·jhn.json·act.json·rom.json·1co.json·2co.json·gal.json·eph.json·php.json·col.json·1th.json·2th.json·1ti.json·2ti.json·tit.json·phm.json·heb.json·jas.json·1pe.json·2pe.json·1jn.json·2jn.json은 건드리지 않음
scripts/build_3jn_data.py      # 원천 → 3jn.json 재생성 (+ index.json 3JN 항목 갱신)
scripts/verify_3jn_data.py     # 무결성 감사 (수록된 1..N장 전체)
docs/3jn-sequential.md         # 이 문서
```

## 다시 만들기 · 검증

```bash
# 전권(1~1장) 재생성 — 기존 파일의 장 내용이 다르면 중단하고 덮어쓰지 않음
python3 scripts/build_3jn_data.py \
  --krv /path/to/krv1961.sqlite \
  --hebd /path/to/HebDelitzsch/base.osis \
  --upto 1

# 무결성 감사 (1~1장 전체)
python3 scripts/verify_3jn_data.py \
  --data data/books/3jn.json --index data/index.json \
  --krv /path/to/krv1961.sqlite --hebd /path/to/HebDelitzsch/base.osis
```

- `--upto N`은 1..N장을 항상 같은 원천에서 다시 만들어 이전 장이 바이트 단위로 같은지 확인한 뒤 씁니다.
  `--upto`를 기존 수록 장 수보다 작게 줄 수는 없습니다.
- 빌드 스크립트는 Delitzsch 1:14의 단어 수(18)와 분할 경계(7단어 뒤 `נְדַבֵּר` / `שָׁלוֹם` 앞)를 확인하지 못하면 중단합니다.
- 검증은 `RESULT: PASS — 127/127 checks passed`와 `CHAPTERS: 1/1 — complete`를 확인합니다.
  검증 스크립트는 `he[1:14] + " " + he[1:15] == base.osis 1:14` 왕복 일치와 소프 파수크 1개(1:15 끝)까지 확인합니다.
- `data/books/mat.json`·`data/books/mrk.json`·`data/books/luk.json`·`data/books/jhn.json`·`data/books/act.json`·`data/books/rom.json`·`data/books/1co.json`·`data/books/2co.json`·`data/books/gal.json`·`data/books/eph.json`·`data/books/php.json`·`data/books/col.json`·`data/books/1th.json`·`data/books/2th.json`·`data/books/1ti.json`·`data/books/2ti.json`·`data/books/tit.json`·`data/books/phm.json`·`data/books/heb.json`·`data/books/jas.json`·`data/books/1pe.json`·`data/books/2pe.json`·`data/books/1jn.json`·`data/books/2jn.json`은 읽지도 쓰지도 않으며, `git diff --stat`에 이 스물네 개 파일이 나타나면 잘못된 것입니다.
- `data/index.json`의 `chapters`(1)를 웹뷰가 그대로 장 선택 그리드에 쓰므로, 데이터만 바뀌면 새로고침만으로 반영됩니다.
- `main` 직접 푸시·머지·Pages 배포는 하지 않습니다.

## 수록 현황

| 장 | 개역한글 절 수 | Delitzsch 원문 절 수 | 절 자리 | 비고 |
| ---: | ---: | ---: | ---: | --- |
| 1 | 15 | 14 | 15 | Delitzsch 1:14를 14·15절 두 칸으로 분할(원문 그대로), 1:12 쉼표 `,` 원문 그대로, 1:2·1:7·1:9 띄어쓰기 원천 그대로 |
| **합계** | **15** | **14** | **15** | 15 절 자리 · 개역한글 미수록 0절 |

## 원천 대조 (2026-12-28)

- **Delitzsch**: `base.osis` 3John 1장 전체 14절을 독립 공개 원문(delitz.fr Negev 판, `delitz.fr/negev/` 색인의 `3john.1.html`)과 비교 —
  제로폭 공백 제거·공백 정규화 후 **14/14절 완전 일치**(니쿠드 포함; 원문 그대로 14절, 불일치 0). delitz.fr Negev 판도 14절 매김입니다.
- **개역한글(1961)**: 저장소 표준 원천 `krv1961.sqlite`에서 15절을 저본 그대로 저장했습니다.
  독립 전사본(KLCCL, `klccl.org/bible/3jn/1.html`)과는 12절 완전 일치 · 띄어쓰기만 차이 3절 · 표기 변이 0절이
  있었고, 원천 본문은 수정하지 않았습니다. KLCCL에도 1장 15절이 모두 수록되어 있어 미수록 절 0곳이 일치합니다.
  - 띄어쓰기만 차이 3절: 1:2 (`잘 됨같이`/`잘됨 같이`), 1:7 (`아무것도`/`아무 것도`), 1:9 (`두어자를`/`두어 자를`).

## 웹뷰 쪽 연결

- 사이드바 `책 선택`( `#bookSwitch` )이 `data/index.json`의 `books` 목록을 버튼으로 그립니다. 책을 바꾸면 `data/books/<slug>.json`을 불러와 장 그리드·본문·제목·수록 절 수를 갱신합니다.
- 읽던 위치는 책별로 `localStorage` (`hhb.position.v2`, `{book, books:{mat:{…}, mrk:{…}, luk:{…}, jhn:{…}, act:{…}, rom:{…}, 1co:{…}, 2co:{…}, gal:{…}, eph:{…}, php:{…}, col:{…}, 1th:{…}, 2th:{…}, 1ti:{…}, 2ti:{…}, tit:{…}, phm:{…}, heb:{…}, jas:{…}, 1pe:{…}, 2pe:{…}, 1jn:{…}, 2jn:{…}, 3jn:{…}}}`)에 저장됩니다. 예전 `hhb.position.v1` 값은 마태복음 위치로 자동 이어받습니다.
- 책갈피는 기존처럼 `hhb.bookmarks.v1`을 책 `slug` 별로 나눠 저장합니다.
